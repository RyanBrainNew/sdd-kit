from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from . import __version__
from .agents import BEGIN_MARKER, END_MARKER
from .launcher import local_core_version


HOOK_NAMES = ("pre-commit", "commit-msg", "pre-push")
HOOK_LOG_RELATIVE = ".sdd/runtime/hooks.log"


def _git(root: Path, *args: str) -> tuple[bool, str]:
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        return False, str(exc)
    output = (completed.stdout or completed.stderr).strip()
    return completed.returncode == 0, output


def _check(
    check_id: str,
    title: str,
    status: str,
    message: str,
    fix: str,
) -> dict[str, str]:
    return {
        "id": check_id,
        "title": title,
        "status": status,
        "message": message,
        "fix": fix,
    }


def _check_core_tracked(root: Path) -> dict[str, str]:
    ok, output = _git(root, "ls-files", "--", "sdd")
    if not ok:
        return _check(
            "core-tracked",
            "核心已入版本",
            "error",
            f"无法读取 Git 跟踪文件：{output or 'git ls-files 失败'}",
            "在 Git 仓库根目录执行 `git add sdd AGENTS.md && git commit`。",
        )
    if not output:
        return _check(
            "core-tracked",
            "核心已入版本",
            "error",
            "sdd/ 没有任何文件被 Git 跟踪；其他 worktree 和 clone 不会包含 SDD 核心。",
            "执行 `git add sdd && git commit`，并确认 sdd/VERSION 与 sdd/manifest.json 已提交。",
        )
    return _check(
        "core-tracked",
        "核心已入版本",
        "ok",
        f"Git 已跟踪 {len(output.splitlines())} 个 sdd/ 文件。",
        "无需修复。",
    )


def _check_managed_block_tracked(root: Path) -> dict[str, str]:
    ok, output = _git(root, "show", "HEAD:AGENTS.md")
    if not ok:
        return _check(
            "managed-block-tracked",
            "托管块已入版本",
            "error",
            "HEAD 中没有可读取的 AGENTS.md。",
            "执行 `python -m sdd sync-agent`，再 `git add AGENTS.md && git commit`。",
        )
    if BEGIN_MARKER not in output or END_MARKER not in output:
        return _check(
            "managed-block-tracked",
            "托管块已入版本",
            "error",
            "HEAD 的 AGENTS.md 不含 SDD:MANAGED 托管块。",
            "执行 `python -m sdd sync-agent`，提交 AGENTS.md 后重新运行 doctor。",
        )
    return _check(
        "managed-block-tracked",
        "托管块已入版本",
        "ok",
        "HEAD 的 AGENTS.md 含 SDD:MANAGED 托管块。",
        "无需修复。",
    )


def _check_hooks(root: Path) -> dict[str, str]:
    ok, value = _git(root, "config", "--get", "core.hooksPath")
    if not ok or not value:
        return _check(
            "hooks",
            "hooks 生效",
            "error",
            "core.hooksPath 未设置，Git 不会执行仓库内 hooks。",
            "执行 `git config core.hooksPath .githooks`，再运行 `python -m sdd init` 补齐 hook 文件。",
        )
    hooks_dir = Path(value).expanduser()
    if not hooks_dir.is_absolute():
        hooks_dir = root / hooks_dir
    missing = [
        name for name in HOOK_NAMES
        if not (hooks_dir / name).is_file()
    ]
    if missing:
        return _check(
            "hooks",
            "hooks 生效",
            "error",
            f"core.hooksPath={value}，但缺少 {', '.join(missing)}。",
            "运行 `python -m sdd init`；若仍缺失，检查 core.hooksPath 是否指向正确的 hooks 目录。",
        )
    return _check(
        "hooks",
        "hooks 生效",
        "ok",
        f"core.hooksPath={value}，pre-commit、commit-msg 与 pre-push 均存在。",
        "无需修复。",
    )


def _check_hook_log(root: Path) -> dict[str, str]:
    log_path = root / HOOK_LOG_RELATIVE
    if log_path.is_file():
        try:
            lines = [
                line for line in log_path.read_text(
                    encoding="utf-8", errors="replace"
                ).splitlines()
                if line.strip()
            ]
        except OSError:
            lines = []
        if lines:
            return _check(
                "hooks-log",
                "hook 日志",
                "ok",
                "已有 hook 放行/拦截记录；最后一条："
                + lines[-1][:160],
                "无需修复。",
            )
    ok, value = _git(root, "config", "--get", "core.hooksPath")
    hooks_dir = Path(value).expanduser() if ok and value else root / ".githooks"
    if not hooks_dir.is_absolute():
        hooks_dir = root / hooks_dir
    installed = all(
        (hooks_dir / name).is_file() for name in HOOK_NAMES
    )
    if not installed:
        return _check(
            "hooks-log",
            "hook 日志",
            "ok",
            "hooks 未完整安装，暂不检查 hook 日志。",
            "先修复 hooks 检查项，再执行一次提交或推送验证日志。",
        )
    return _check(
        "hooks-log",
        "hook 日志",
        "warning",
        f"{HOOK_LOG_RELATIVE} 不存在或为空；hooks 已安装但从未产生"
        "放行/拦截记录，可能从未触发，或 hooks 实际没有执行。",
        "执行一次提交或 `git push --dry-run` 后复查；若仍无日志，"
        "运行 `git config core.hooksPath` 确认指向 .githooks。",
    )


def _load_config(root: Path) -> tuple[dict[str, Any] | None, str | None]:
    path = root / "sdd" / "config.json"
    if not path.is_file():
        return None, "sdd/config.json 不存在。"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"无法读取 sdd/config.json：{exc}"
    if not isinstance(payload, dict):
        return None, "sdd/config.json 必须是 JSON 对象。"
    return payload, None


def _check_test_commands(
    config: dict[str, Any] | None, config_error: str | None
) -> dict[str, str]:
    if config_error:
        return _check(
            "test-commands",
            "测试命令",
            "error",
            config_error,
            "运行 `python -m sdd init --test-command \"<test command>\"` 重建配置。",
        )
    commands = (config or {}).get("test_commands")
    if not isinstance(commands, list) or not commands:
        return _check(
            "test-commands",
            "测试命令",
            "error",
            "config.test_commands 为空，G5 验证无法执行。",
            "运行 `python -m sdd init --test-command \"python -m unittest discover -s tests -v\"` 或补充测试后重新探测。",
        )
    return _check(
        "test-commands",
        "测试命令",
        "ok",
        "config.test_commands 已配置：" + " | ".join(str(item) for item in commands),
        "无需修复。",
    )


def _check_project(
    root: Path, config: dict[str, Any] | None, config_error: str | None
) -> dict[str, str]:
    if config_error:
        return _check(
            "project",
            "项目名",
            "warning",
            "无法读取 project，doctor 无法判断是否为目录名兜底。",
            "修复 sdd/config.json 后运行 `python -m sdd init --project <id>`。",
        )
    project = str((config or {}).get("project") or "").strip()
    if not project:
        return _check(
            "project",
            "项目名",
            "warning",
            "project 为空；运行时会回退到目录名。",
            "运行 `python -m sdd init --project <id>` 设置稳定项目 ID。",
        )
    normalized = re.sub(r"[\s_-]+", "", project).lower()
    suspicious = (
        project == root.name
        or normalized in {
            "test",
            "tests",
            "tmp",
            "temp",
            "workspace",
            "workspaces",
            "untitled",
            "newfolder",
            "测试工作区",
            "临时工作区",
            "未命名",
        }
        or "测试工作区" in project
    )
    if suspicious:
        reason = (
            "与目录名相同，可能是 init 的目录名兜底"
            if project == root.name
            else "看起来是临时或兜底值"
        )
        return _check(
            "project",
            "项目名",
            "warning",
            f"project={project} {reason}。",
            "确认项目 ID 是否准确；若否则运行 `python -m sdd init --project <id>`。",
        )
    return _check(
        "project",
        "项目名",
        "ok",
        f"project={project}。",
        "无需修复。",
    )


def _check_version(root: Path) -> dict[str, str]:
    version_path = root / "sdd" / "VERSION"
    manifest_path = root / "sdd" / "manifest.json"
    if not version_path.is_file():
        return _check(
            "version",
            "版本一致",
            "error",
            "sdd/VERSION 不存在。",
            "运行 `python -m sdd upgrade`，或重新执行 `python -m sdd init --force`。",
        )
    if not manifest_path.is_file():
        return _check(
            "version",
            "版本一致",
            "error",
            "sdd/manifest.json 不存在。",
            "运行 `python -m sdd manifest --write` 并提交生成的文件。",
        )
    version = version_path.read_text(encoding="utf-8").strip()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _check(
            "version",
            "版本一致",
            "error",
            f"无法读取 sdd/manifest.json：{exc}",
            "运行 `python -m sdd manifest --write` 重新生成 manifest。",
        )
    recorded = str(manifest.get("version") or "")
    if recorded != version:
        return _check(
            "version",
            "版本一致",
            "error",
            f"sdd/VERSION={version or '-'}，manifest.version={recorded or '-'}。",
            "确认两份版本号后运行 `python -m sdd manifest --write`。",
        )
    return _check(
        "version",
        "版本一致",
        "ok",
        f"sdd/VERSION 与 manifest 均为 {version}。",
        "无需修复。",
    )


def _check_entry(root: Path) -> dict[str, str]:
    local_module = (root / "sdd" / "__main__.py").is_file()
    global_command = shutil.which("sdd")
    package_root = Path(__file__).resolve().parents[1]
    source = "仓库内核心" if package_root == root else "安装版核心"
    message = (
        f"当前运行 sdd {__version__}（{source}：{package_root}）"
    )
    repository_version = local_core_version(root)
    if local_module:
        message += "；仓库内 sdd/ 可用 `python -m sdd` 自举"
    if repository_version and repository_version != __version__:
        message += (
            f"；仓库 sdd/VERSION={repository_version} 与运行版本不同，"
            "可用 `sdd upgrade` 升级（见 #69），"
            "或加 `sdd --local` 显式运行仓库核心"
        )
    if global_command:
        message += f"；全局入口：{global_command}"
    if local_module:
        return _check(
            "entry",
            "入口可用",
            "ok",
            message + "。",
            "无需修复。",
        )
    if global_command:
        return _check(
            "entry",
            "入口可用",
            "ok",
            message + "。",
            "无需修复。",
        )
    return _check(
        "entry",
        "入口可用",
        "error",
        "当前仓库没有 sdd/__main__.py，PATH 中也找不到 sdd。",
        "运行 `python -m sdd init --force`，或确认 sdd 已安装并位于 PATH。",
    )


def _check_multi_repo(root: Path) -> dict[str, str]:
    if (root / "repos.yaml").is_file():
        return _check(
            "multi-repo",
            "多仓登记",
            "ok",
            "已存在 repos.yaml。",
            "无需修复。",
        )
    signals: list[str] = []
    services = root / "sdd" / "context" / "services"
    if services.is_dir():
        service_dirs = [item for item in services.iterdir() if item.is_dir()]
        if len(service_dirs) >= 2:
            signals.append(f"sdd/context/services 下有 {len(service_dirs)} 个服务")
    specs = root / "docs" / "specs"
    if specs.is_dir():
        for spec in specs.glob("*/spec.md"):
            try:
                text = spec.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if re.search(r"(?im)^\s*\|?\s*repos?\s*[|:：]", text):
                signals.append(f"{spec.name} 声明了 repos 字段")
                break
    repos_dir = root / "repos"
    if repos_dir.is_dir():
        nested = [
            item
            for item in repos_dir.iterdir()
            if item.is_dir() and (item / ".git").is_dir()
        ]
        if len(nested) >= 2:
            signals.append(f"repos/ 下有 {len(nested)} 个嵌套 Git 仓库")
    workspace_repos = [
        item
        for item in root.iterdir()
        if item.is_dir() and (item / ".git").is_dir()
    ]
    if len(workspace_repos) >= 2:
        signals.append(f"目录内有 {len(workspace_repos)} 个嵌套 Git 仓库")
    if not signals:
        return _check(
            "multi-repo",
            "多仓登记",
            "ok",
            "未检测到多仓结构；repos.yaml 不适用。",
            "无需修复。",
        )
    return _check(
        "multi-repo",
        "多仓登记",
        "warning",
        "检测到多仓结构但没有 repos.yaml（"
        + "；".join(signals)
        + "）。M-01 需要登记仓清单。",
        "运行 `python -m sdd init --multi-repo` 生成 repos.yaml 与 "
        "docs/specs/FEAT-MAP.md，再按项目情况修改仓 id 与路径。",
    )


def _gh_pr_view(pr_url: str) -> tuple[dict[str, Any] | None, str]:
    try:
        completed = subprocess.run(
            ["gh", "pr", "view", pr_url, "--json", "state,mergedAt"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except FileNotFoundError:
        return None, "gh 不可用（未安装或不在 PATH）"
    except subprocess.TimeoutExpired:
        return None, "gh 调用超时"
    except OSError as exc:
        return None, f"gh 不可用（{exc}）"
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        first_line = detail.splitlines()[0][:200] if detail else ""
        return None, "gh 调用失败" + (f"：{first_line}" if first_line else "")
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError:
        return None, "gh 返回无法解析的 JSON"
    if not isinstance(payload, dict):
        return None, "gh 返回的 JSON 不是对象"
    return payload, ""


def _merge_confirmation_commands(spec_id: str) -> str:
    return (
        f"`python -m sdd merge --spec {spec_id} --request`（对话口令版：把返回的 "
        "instruction 原样交给人类，收到 `确认 <code>` 后再执行 "
        f"`python -m sdd merge --spec {spec_id} --confirm <code> "
        '--evidence "PR merged"`）'
        f"，或由人工执行 `python -m sdd merge --spec {spec_id} --human "
        '--evidence "PR merged"`。'
    )


def _check_stale_specs(
    root: Path, config: dict[str, Any] | None
) -> dict[str, str]:
    raw_root = str((config or {}).get("spec_root") or "docs/specs")
    base = Path(raw_root)
    if not base.is_absolute():
        base = root / base

    merged: list[tuple[str, str, str]] = []
    warnings: list[str] = []
    if base.is_dir():
        for state_path in sorted(base.glob("*/state.json")):
            try:
                payload = json.loads(
                    state_path.read_text(encoding="utf-8")
                )
            except (OSError, json.JSONDecodeError) as exc:
                warnings.append(
                    f"{state_path.parent.name} 的 state.json 无法读取：{exc}"
                )
                continue
            if not isinstance(payload, dict):
                continue
            if str(payload.get("state") or "") != "PR_READY":
                continue
            spec_id = str(payload.get("spec_id") or state_path.parent.name)
            pr_url = str(payload.get("pr_url") or "").strip()
            if not pr_url:
                warnings.append(
                    f"{spec_id} 处于 PR_READY，但没有 pr_url，"
                    "无法验证 PR 是否已合并；补 pr_url 或确认交付："
                    + _merge_confirmation_commands(spec_id)
                )
                continue
            pr, error = _gh_pr_view(pr_url)
            if pr is None:
                warnings.append(
                    f"{spec_id} 处于 PR_READY（PR：{pr_url}），"
                    f"无法验证 PR 状态：{error}。"
                    "安装并登录 gh 后重跑 `python -m sdd doctor`；"
                    "离线时可先人工确认 PR 状态。"
                )
                continue
            pr_state = str(pr.get("state") or "").upper()
            merged_at = str(pr.get("mergedAt") or "").strip()
            if pr_state == "MERGED" or merged_at:
                merged.append((spec_id, pr_url, merged_at or "-"))

    parts: list[str] = []
    if merged:
        details = "；".join(
            f"{spec_id}（PR：{pr_url}，mergedAt={merged_at}）"
            for spec_id, pr_url, merged_at in merged
        )
        parts.append(
            "以下 Spec 的 PR 已合并，但 state.json 仍是 PR_READY："
            + details
            + "。补签（对话口令版）："
            + "；".join(
                _merge_confirmation_commands(spec_id)
                for spec_id, _, _ in merged
            )
        )
    parts.extend(warnings)

    if merged:
        return _check(
            "stale-specs",
            "PR 已合并回写",
            "error",
            "；".join(parts),
            "对每个已合并的 Spec 运行 "
            + " 或 ".join(
                f"`python -m sdd merge --spec {spec_id} --request`"
                for spec_id, _, _ in merged
            )
            + "，完成对话确认后提交 state.json；"
            "也可由人工运行对应 `--human --evidence \"PR merged\"` 命令。",
        )
    if warnings:
        return _check(
            "stale-specs",
            "PR 已合并回写",
            "warning",
            "；".join(parts),
            "确认 PR 状态后补签；gh 不可用时可人工核对 PR 并运行 "
            "`python -m sdd merge --spec <spec> --request` 或对应的 `--human` 命令。",
        )
    return _check(
        "stale-specs",
        "PR 已合并回写",
        "ok",
        "没有 PR 已合并但未回写的 Spec。",
        "无需修复。",
    )


def run_doctor(root: str | Path) -> dict[str, Any]:
    base = Path(root).expanduser().resolve()
    config, config_error = _load_config(base)
    checks = [
        _check_core_tracked(base),
        _check_managed_block_tracked(base),
        _check_hooks(base),
        _check_hook_log(base),
        _check_test_commands(config, config_error),
        _check_project(base, config, config_error),
        _check_version(base),
        _check_entry(base),
        _check_stale_specs(base, config),
        _check_multi_repo(base),
    ]
    errors = sum(1 for item in checks if item["status"] == "error")
    warnings = sum(1 for item in checks if item["status"] == "warning")
    return {
        "ok": errors == 0,
        "kind": "doctor",
        "root": str(base),
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "summary": f"{len(checks)} checks, {errors} error(s), {warnings} warning(s)",
    }
