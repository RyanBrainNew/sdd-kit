"""Shared implementation for the public ``sdd init`` entry point.

The low-level state machine stays in ``sdd/scripts/sdd.py``. This module only
installs or repairs the repository-local workspace; it never creates SDD state
or audit events.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterator

from . import __version__
from .agents import merge_managed_block, sync_agents, verify_agents
from .core import manifest_payload, verify_core, write_manifest
from .explorer import detect_test_commands
from .skills import AGENT_CHOICE_TEXT, install_skills, parse_agents


KIT_ROOT = Path(__file__).resolve().parents[1]

SKIP_COPY_TOP_LEVEL = {"config.json", "manifest.json", "reports"}
PRESERVED_TOP_LEVEL = {"config.json", "context", "reports"}

INSTALL_DEFAULTS = {
    "sdd_level": "L2",
    "require_approver": True,
    "require_artifact_hash": True,
    "workflow": "l2-standard",
}

GITIGNORE_ENTRIES = (
    ".sdd/runtime/",
    ".sdd-allocations.json",
    ".sdd-allocations.lock",
    "!docs/specs/**/state.json",
    "!docs/specs/**/workflow.json",
)

NO_AGENT_WARNING = (
    "未检测到 agent 目录，未安装 /sdd，可用 --agents 指定入口（可选值："
    + AGENT_CHOICE_TEXT
    + "）"
)


def add_init_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the shared ``sdd init`` arguments to an existing parser."""
    parser.add_argument(
        "--target",
        default=".",
        help="target project root (default: current directory)",
    )
    parser.add_argument(
        "--project",
        help=(
            "project id in sdd/config.json "
            "(default: existing value, otherwise the target directory name)"
        ),
    )
    parser.add_argument(
        "--test-command",
        action="append",
        default=[],
        help="test command for sdd verify; repeatable",
    )
    parser.add_argument(
        "--ci",
        choices=["none", "github", "gitlab", "both"],
        default="none",
        help="CI template to install",
    )
    parser.add_argument(
        "--commit-msg-mode",
        choices=["strict", "loose"],
        default=None,
        help="commit-msg hook mode; default: existing value or strict",
    )
    parser.add_argument(
        "--multi-repo",
        action="store_true",
        help="generate repos.yaml and the FEAT-MAP.md skeleton",
    )
    parser.add_argument(
        "--no-hooks",
        action="store_true",
        help="do not install .githooks",
    )
    parser.add_argument(
        "--no-agent",
        action="store_true",
        help="do not merge the managed block into AGENTS.md",
    )
    parser.add_argument(
        "--no-skill",
        action="store_true",
        help=(
            "do not install agent skills or explicit /sdd entry points "
            "for detected .claude/.agents/.codex/.cursor directories"
        ),
    )
    parser.add_argument(
        "--agents",
        metavar="LIST",
        default=None,
        help=(
            "comma-separated agent entry points to install even when their "
            "directories are absent: " + AGENT_CHOICE_TEXT
        ),
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="refresh the repository-local core; specs and context are kept",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print planned actions without writing",
    )
    parser.add_argument(
        "--source",
        help="sdd-kit checkout or sdd directory to install from",
    )
    parser.add_argument("--json", action="store_true")


def build_parser(prog: str = "sdd init") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Install or repair the repository-local SDD workspace",
    )
    add_init_arguments(parser)
    return parser


def run_init(args: argparse.Namespace) -> dict[str, Any]:
    """Public CLI adapter used by ``sdd/cli.py``."""
    return init_repository(args)


def init_repository(args: argparse.Namespace) -> dict[str, Any]:
    """Install or repair a repository without touching SDD state or events."""
    target = Path(args.target).expanduser().resolve()
    payload: dict[str, Any] = {
        "ok": True,
        "kind": "init",
        "mode": None,
        "target": str(target),
        "project": None,
        "actions": [],
        "warnings": [],
        "notices": [],
        "preserved": [],
        "checks": [],
        "errors": [],
        "dry_run": bool(args.dry_run),
        "next": {
            "action": "start-work",
            "command": (
                "python -m sdd start-work --work-item <id> --json"
            ),
        },
    }

    error = _validate_target(target)
    if error:
        return _fail(payload, error)

    explicit_agents: list[str] | None = None
    raw_agents = getattr(args, "agents", None)
    if raw_agents is not None:
        try:
            explicit_agents = parse_agents(raw_agents)
        except ValueError as exc:
            return _fail(
                payload,
                str(exc),
                command=f'sdd init --agents "{AGENT_CHOICE_TEXT}"',
            )

    try:
        source, kit_root = _resolve_source(args.source)
    except ValueError as exc:
        return _fail(payload, str(exc))

    if args.source or _looks_like_kit_root(kit_root):
        if target == kit_root or kit_root in target.parents:
            return _fail(
                payload,
                (
                    "target is inside the sdd-kit source repository; "
                    "run sdd init from the project directory or pass a "
                    "project path"
                ),
                command=f'python -m sdd init --target "<repo>"',
            )

    try:
        _validate_source(source)
    except ValueError as exc:
        return _fail(payload, str(exc))

    config_path = target / "sdd" / "config.json"
    if config_path.is_file():
        mode = "repair"
    else:
        mode = "install"
        if (target / "sdd").exists() and not args.force:
            return _fail(
                payload,
                (
                    f"{target / 'sdd'} exists but sdd/config.json is missing; "
                    "this looks like a half-initialized workspace. "
                    "Re-run with --force to repair it"
                ),
                command=(
                    f'python -m sdd init --target "{target}" --force'
                ),
            )
    payload["mode"] = mode

    try:
        source_config = _load_config(source / "config.json")
        existing_config = _load_config(config_path)
    except ValueError as exc:
        return _fail(payload, str(exc))

    project = args.project
    if not project and mode == "repair":
        project = str(existing_config.get("project") or "") or None
    project = project or target.name
    if not project:
        return _fail(
            payload,
            "could not derive a project id from the target directory; "
            "pass --project <id>",
        )
    payload["project"] = project

    apply = not args.dry_run
    same_source = _same_path(source, target / "sdd")
    if same_source and mode == "install":
        return _fail(
            payload,
            (
                "source and target are the same; run sdd init from the "
                "sdd-kit checkout, or pass --source <kit>"
            ),
            command=f'python -m sdd init --target "{target}" --source "<kit>"',
        )
    if same_source:
        payload["warnings"].append(
            "source and target are the same; core files were not refreshed "
            "(pass --source <kit> to refresh)"
        )

    if mode == "repair":
        for relative in ("sdd/config.json", "sdd/context", "sdd/reports"):
            if (target / relative).exists():
                payload["preserved"].append(relative)

    copy_files = _select_core_files(source, target, mode, args.force, same_source)
    if copy_files:
        verb = "install-core" if mode == "install" else (
            "refresh-core" if args.force else "repair-core"
        )
        payload["actions"].append(
            {"action": verb, "path": "sdd", "files": len(copy_files)}
        )
        if apply:
            _apply_core_files(copy_files)

    desired_config = _desired_config(
        mode,
        source_config,
        existing_config,
        project,
        args.test_command,
        explicit_project=bool(args.project),
        commit_msg_mode=getattr(args, "commit_msg_mode", None),
    )
    detected_commands: list[str] = []
    if not args.test_command and not desired_config.get("test_commands"):
        detected_commands = _detect_test_commands(target)
        if detected_commands:
            desired_config["test_commands"] = detected_commands
            payload["notices"].append(
                "探测到 "
                + " | ".join(detected_commands)
                + "，可用 --test-command 覆盖"
            )
    if desired_config != existing_config or not config_path.is_file():
        payload["actions"].append(
            {"action": "write-config", "path": "sdd/config.json"}
        )
        if apply:
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(
                json.dumps(desired_config, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
    config = desired_config if apply or desired_config else existing_config
    if not config.get("test_commands"):
        globs = config.get("test_globs") or []
        scope = ", ".join(str(item) for item in globs) or "(config.test_globs 未配置)"
        payload["warnings"].append(
            "未探测到测试命令：当前目录没有可识别的测试文件。"
            f"扫描范围（config.test_globs）：{scope}。"
            "可以先补充测试再重试，或运行 "
            'sdd init --test-command "python -m unittest discover -s tests -v" '
            "手动指定测试命令。"
        )
    elif not args.test_command and not detected_commands:
        payload["warnings"].append(
            "test commands: "
            + " | ".join(str(item) for item in config["test_commands"])
            + " (override with --test-command)"
        )

    if not args.no_agent:
        changed, agents_error = _sync_managed_block(
            source, target, mode, args.force, apply
        )
        if agents_error:
            payload["errors"].append(agents_error)
        elif changed:
            payload["actions"].append(
                {"action": "sync-agent", "path": "AGENTS.md"}
            )
    else:
        payload["warnings"].append(
            "AGENTS.md was not updated (--no-agent); verify-agent is skipped"
        )

    if not getattr(args, "no_skill", False):
        skills = install_skills(target, apply, agents=explicit_agents)
        payload["actions"].extend(skills["actions"])
        payload["preserved"].extend(skills["preserved"])
        payload["warnings"].extend(skills["warnings"])
        payload["errors"].extend(skills["errors"])
        if explicit_agents is None and not skills["agents"]:
            payload["warnings"].append(NO_AGENT_WARNING)
    else:
        payload["warnings"].append(
            "agent skill/command 未安装 (--no-skill)"
        )

    additions, gitignore_text = _gitignore_plan(target)
    if additions:
        payload["actions"].append(
            {"action": "update-gitignore", "path": ".gitignore"}
        )
        if apply:
            (target / ".gitignore").write_text(
                gitignore_text, encoding="utf-8"
            )

    missing_layout = _layout_plan(target)
    for relative in missing_layout:
        payload["actions"].append(
            {"action": "create-layout", "path": relative}
        )
        if apply:
            (target / relative).mkdir(parents=True, exist_ok=True)

    engine = _run_engine_init(target, args, apply)
    payload["actions"].extend(engine["actions"])
    payload["warnings"].extend(engine["warnings"])
    payload["preserved"].extend(engine["preserved"])
    payload["errors"].extend(engine["errors"])

    manifest_changed, manifest_error = _sync_manifest(target, apply)
    if manifest_error:
        payload["errors"].append(manifest_error)
    elif manifest_changed:
        payload["actions"].append(
            {"action": "write-manifest", "path": "sdd/manifest.json"}
        )

    specs_dir = target / "docs" / "specs"
    if apply and (
        not specs_dir.is_dir()
        or not any(
            item.is_dir() and (item / "state.json").is_file()
            for item in specs_dir.iterdir()
        )
    ):
        payload["bootstrap_notice"] = (
            "仓库还没有 Spec；首笔 bootstrap 提交允许不带 Spec-Id，"
            "创建首个 Spec 后恢复 strict 校验。"
        )

    _run_checks(target, args, apply, payload)

    payload["ok"] = not payload["errors"]
    payload["warnings"] = _dedupe(payload["warnings"])
    payload["notices"] = _dedupe(payload["notices"])
    payload["preserved"] = _dedupe(payload["preserved"])
    if args.dry_run:
        payload["warnings"].append("dry-run: no files were changed")
    if not payload["ok"]:
        payload["next"] = None
    return payload


def render_payload(payload: dict[str, Any]) -> None:
    """Render a human-readable init result for the compatibility shim."""
    if payload.get("ok"):
        print(
            f"[sdd] init {payload.get('mode')}: {payload.get('target')} "
            f"(project {payload.get('project')})"
        )
        for action in payload.get("actions", []):
            suffix = ""
            if action.get("files"):
                suffix = f" ({action['files']} files)"
            print(f"[sdd] {action.get('action')}: {action.get('path')}{suffix}")
        for item in payload.get("notices", []):
            print(f"[sdd] {item}")
        if payload.get("bootstrap_notice"):
            print(f"[sdd] {payload['bootstrap_notice']}")
        for item in payload.get("preserved", []):
            print(f"[sdd] kept existing {item}")
        for item in payload.get("warnings", []):
            print(f"[sdd] warning: {item}")
        for check in payload.get("checks", []):
            if check.get("skipped"):
                print(f"[sdd] {check.get('name')}: skipped")
            elif check.get("ok"):
                print(f"[sdd] {check.get('name')}: passed")
            else:
                print(f"[sdd] {check.get('name')}: failed")
        next_action = payload.get("next") or {}
        if next_action.get("command"):
            print(f"[sdd] next: {next_action['command']}")
        return
    for error in payload.get("errors", []):
        print(f"[sdd] {error}", file=sys.stderr)


def add_upgrade_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the arguments shared by ``sdd upgrade`` entry points."""
    parser.add_argument(
        "--target",
        default=".",
        help="target project root (default: current directory)",
    )
    parser.add_argument(
        "--agents",
        metavar="LIST",
        default=None,
        help=(
            "comma-separated agent entry points to refresh; default: detect "
            "existing directories and host environment signals: "
            + AGENT_CHOICE_TEXT
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="list planned changes without writing",
    )
    parser.add_argument(
        "--source",
        help="sdd-kit checkout or sdd directory to upgrade from",
    )
    parser.add_argument("--json", action="store_true")
    parser.set_defaults(
        no_agent=False,
        no_skill=False,
        no_hooks=False,
        ci="none",
        multi_repo=False,
        prd_mode=None,
    )


def build_upgrade_parser(prog: str = "sdd upgrade") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Upgrade an existing repository-local SDD workspace",
    )
    add_upgrade_arguments(parser)
    return parser


def run_upgrade(args: argparse.Namespace) -> dict[str, Any]:
    """Public CLI adapter used by ``sdd/cli.py``."""
    return upgrade_repository(args)


def upgrade_repository(args: argparse.Namespace) -> dict[str, Any]:
    """Upgrade an already initialized SDD workspace to the current core."""
    target = Path(args.target).expanduser().resolve()
    payload: dict[str, Any] = {
        "ok": True,
        "kind": "upgrade",
        "mode": "upgrade",
        "target": str(target),
        "project": None,
        "from_version": None,
        "to_version": __version__,
        "latest": False,
        "actions": [],
        "warnings": [],
        "notices": [],
        "preserved": [],
        "checks": [],
        "errors": [],
        "dry_run": bool(getattr(args, "dry_run", False)),
        "next": {
            "action": "start-work",
            "command": "python -m sdd start-work --work-item <id> --json",
        },
    }

    error = _validate_target(target)
    if error:
        return _fail(payload, error)

    version_path = target / "sdd" / "VERSION"
    config_path = target / "sdd" / "config.json"
    if not version_path.is_file() or not config_path.is_file():
        return _fail(
            payload,
            (
                "target is not an initialized SDD workspace (missing "
                "sdd/VERSION or sdd/config.json); use `sdd init` instead"
            ),
            command=f'python -m sdd init --target "{target}"',
        )

    try:
        current_version = version_path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        return _fail(payload, f"cannot read sdd/VERSION: {exc}")
    current_tuple = _version_tuple(current_version)
    if current_tuple is None:
        return _fail(
            payload,
            f"无法解析仓库 sdd/VERSION={current_version or '-'}；请先修复版本号",
        )

    try:
        source, kit_root = _resolve_source(args.source)
    except ValueError as exc:
        return _fail(payload, str(exc))
    if args.source or _looks_like_kit_root(kit_root):
        if target == kit_root or kit_root in target.parents:
            return _fail(
                payload,
                (
                    "target is inside the sdd-kit source repository; run "
                    "sdd upgrade from the project directory or pass a "
                    "project path"
                ),
                command=f'python -m sdd upgrade --target "<repo>"',
            )
    try:
        _validate_source(source)
    except ValueError as exc:
        return _fail(payload, str(exc))

    target_version = _read_version(source / "VERSION") or __version__
    target_tuple = _version_tuple(target_version)
    if target_tuple is None:
        return _fail(payload, f"无法解析当前 CLI 版本：{target_version or '-'}")
    payload["from_version"] = current_version
    payload["to_version"] = target_version

    try:
        existing_config = _load_config(config_path)
    except ValueError as exc:
        return _fail(payload, str(exc))
    payload["project"] = str(
        existing_config.get("project") or target.name
    )

    if current_tuple > target_tuple:
        return _fail(
            payload,
            (
                f"目标仓库 sdd/VERSION={current_version} 高于当前 CLI "
                f"{target_version}；拒绝降级。请先升级 sdd 命令行，或使用"
                "与目标仓库相同或更新的版本执行升级。"
            ),
        )
    if current_tuple == target_tuple:
        payload["latest"] = True
        payload["notices"].append(
            f"SDD 已是最新版本 {current_version}；没有需要改动的文件。"
        )
        return payload

    explicit_agents: list[str] | None = None
    raw_agents = getattr(args, "agents", None)
    if raw_agents is not None:
        try:
            explicit_agents = parse_agents(raw_agents)
        except ValueError as exc:
            return _fail(
                payload,
                str(exc),
                command=f'sdd upgrade --agents "{AGENT_CHOICE_TEXT}"',
            )

    apply = not payload["dry_run"]

    core_changes = _upgrade_core_changes(source, target)
    for source_path, destination in core_changes:
        relative = destination.relative_to(target).as_posix()
        payload["actions"].append(
            {
                "action": "update-core"
                if destination.exists()
                else "install-core",
                "path": relative,
            }
        )
    if core_changes and apply:
        _apply_core_files(core_changes)

    try:
        source_config = _load_config(source / "config.json")
    except ValueError as exc:
        return _fail(payload, str(exc))
    desired_config = _upgrade_config(
        existing_config, source_config, target.name
    )
    payload["project"] = str(
        desired_config.get("project") or target.name
    )
    if desired_config != existing_config:
        payload["actions"].append(
            {"action": "write-config", "path": "sdd/config.json"}
        )
        if apply:
            config_path.write_text(
                json.dumps(desired_config, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

    agents_changed = _upgrade_agents_plan(source, target, apply)
    if agents_changed:
        payload["actions"].append(
            {"action": "sync-agent", "path": "AGENTS.md"}
        )

    if apply:
        engine = _run_engine_init(target, args, apply, force=True)
        payload["actions"].extend(engine["actions"])
        payload["warnings"].extend(engine["warnings"])
        payload["preserved"].extend(engine["preserved"])
        payload["errors"].extend(engine["errors"])
    else:
        payload["actions"].extend(_upgrade_engine_plan(source, target))

    additions, gitignore_text = _gitignore_plan(target)
    if additions:
        payload["actions"].append(
            {"action": "update-gitignore", "path": ".gitignore"}
        )
        if apply:
            (target / ".gitignore").write_text(
                gitignore_text, encoding="utf-8"
            )

    for relative in _layout_plan(target):
        payload["actions"].append(
            {"action": "create-layout", "path": relative}
        )
        if apply:
            (target / relative).mkdir(parents=True, exist_ok=True)

    if not getattr(args, "no_skill", False):
        skills = install_skills(
            target, apply, agents=explicit_agents
        )
        payload["actions"].extend(skills["actions"])
        payload["preserved"].extend(skills["preserved"])
        payload["warnings"].extend(skills["warnings"])
        payload["errors"].extend(skills["errors"])
        if explicit_agents is None and not skills["agents"]:
            payload["warnings"].append(NO_AGENT_WARNING)

    manifest_changed, manifest_error = _sync_manifest(target, apply)
    if manifest_error:
        payload["errors"].append(manifest_error)
    elif manifest_changed:
        payload["actions"].append(
            {"action": "write-manifest", "path": "sdd/manifest.json"}
        )

    _run_checks(target, args, apply, payload)

    payload["ok"] = not payload["errors"]
    payload["warnings"] = _dedupe(payload["warnings"])
    payload["notices"] = _dedupe(payload["notices"])
    payload["preserved"] = _dedupe(payload["preserved"])
    if payload["dry_run"]:
        payload["warnings"].append("dry-run: no files were changed")
    if not payload["ok"]:
        payload["next"] = None
    return payload


def _read_version(path: Path) -> str | None:
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value or None


def _version_tuple(value: str) -> tuple[int, int, int] | None:
    match = re.fullmatch(
        r"v?(\d+)\.(\d+)\.(\d+)(?:[-+][0-9A-Za-z.-]+)?",
        str(value).strip(),
    )
    if not match:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def _upgrade_core_changes(
    source: Path,
    target: Path,
) -> list[tuple[Path, Path]]:
    changes: list[tuple[Path, Path]] = []
    for source_path, relative in _iter_core_files(source):
        top_level = relative.parts[0] if relative.parts else ""
        if (
            top_level in PRESERVED_TOP_LEVEL
            and (target / "sdd" / top_level).exists()
        ):
            continue
        destination = target / "sdd" / relative
        if (
            destination.is_file()
            and destination.read_bytes() == source_path.read_bytes()
        ):
            continue
        changes.append((source_path, destination))
    return changes


def _upgrade_config(
    existing: dict[str, Any],
    defaults: dict[str, Any],
    target_name: str,
) -> dict[str, Any]:
    merged = _merge_missing_defaults(existing, defaults)
    if not str(merged.get("project") or "").strip():
        merged["project"] = target_name
    return merged


def _merge_missing_defaults(
    existing: dict[str, Any],
    defaults: dict[str, Any],
) -> dict[str, Any]:
    merged = dict(existing)
    for key, value in defaults.items():
        if key == "project":
            continue
        if key not in merged:
            merged[key] = value
        elif isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _merge_missing_defaults(merged[key], value)
    return merged


def _upgrade_agents_plan(
    source: Path,
    target: Path,
    apply: bool,
) -> bool:
    block = (source / "agent-block.md").read_text(encoding="utf-8")
    agents_path = target / "AGENTS.md"
    existing = (
        agents_path.read_text(encoding="utf-8")
        if agents_path.is_file()
        else ""
    )
    expected = merge_managed_block(existing, block)
    if expected == existing:
        return False
    if apply:
        agents_path.write_text(expected, encoding="utf-8", newline="\n")
    return True


def _fail(
    payload: dict[str, Any],
    message: str,
    command: str | None = None,
) -> dict[str, Any]:
    payload["ok"] = False
    payload["errors"].append(message)
    if command:
        payload["next"] = {"action": "fix", "command": command}
    return payload


def _validate_target(target: Path) -> str | None:
    if not target.exists():
        return f"target is not a directory: {target}"
    if not target.is_dir():
        return f"target is not a directory: {target}"
    if target.parent == target:
        return f"refusing to initialize a drive root: {target}"
    if not os.access(target, os.W_OK):
        return f"target is not writable: {target}"
    return None


def _resolve_source(raw: str | None) -> tuple[Path, Path]:
    if raw:
        base = Path(raw).expanduser().resolve()
        if (base / "sdd" / "scripts" / "sdd.py").is_file():
            return (base / "sdd").resolve(), base.resolve()
        if (base / "scripts" / "sdd.py").is_file():
            return base, base.parent
        raise ValueError(
            f"not an sdd-kit source: {base} (expected sdd/scripts/sdd.py)"
        )
    source = Path(__file__).resolve().parent
    return source, source.parent


def _looks_like_kit_root(path: Path) -> bool:
    return (
        (path / "bootstrap.py").is_file()
        and (path / "sdd" / "scripts" / "sdd.py").is_file()
    )


def _validate_source(source: Path) -> None:
    required = (
        "scripts/sdd.py",
        "agent-block.md",
        "agent-contract.md",
        "VERSION",
        "config.json",
        "templates",
        "workflows",
        "prompts",
        "hooks",
        "ci",
        "context",
    )
    missing = [name for name in required if not (source / name).exists()]
    if missing:
        raise ValueError(
            f"incomplete SDD core at {source}: missing {', '.join(missing)}"
        )


def _load_config(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def _same_path(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return False


def _iter_core_files(source: Path) -> Iterator[tuple[Path, Path]]:
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        if "__pycache__" in relative.parts or path.suffix == ".pyc":
            continue
        if relative.parts and relative.parts[0] in SKIP_COPY_TOP_LEVEL:
            continue
        yield path, relative


def _select_core_files(
    source: Path,
    target: Path,
    mode: str,
    force: bool,
    same_source: bool,
) -> list[tuple[Path, Path]]:
    if same_source:
        return []
    selected: list[tuple[Path, Path]] = []
    for source_path, relative in _iter_core_files(source):
        top_level = relative.parts[0] if relative.parts else ""
        if (
            top_level in PRESERVED_TOP_LEVEL
            and (target / "sdd" / top_level).exists()
        ):
            continue
        destination = target / "sdd" / relative
        if mode == "repair" and not force and destination.exists():
            continue
        selected.append((source_path, destination))
    return selected


def _apply_core_files(files: list[tuple[Path, Path]]) -> None:
    for source_path, destination in files:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, destination)


def _desired_config(
    mode: str,
    source_config: dict[str, Any],
    existing_config: dict[str, Any],
    project: str,
    test_commands: list[str],
    explicit_project: bool,
    commit_msg_mode: str | None = None,
) -> dict[str, Any]:
    if mode == "install":
        config = dict(source_config)
        config.pop("project", None)
        config["project"] = project
        config.update(INSTALL_DEFAULTS)
        config["test_commands"] = list(test_commands) if test_commands else []
        if commit_msg_mode:
            config["commit_msg_mode"] = commit_msg_mode
        return config
    config = dict(existing_config)
    if explicit_project or not config.get("project"):
        config["project"] = project
    if test_commands:
        config["test_commands"] = list(test_commands)
    if commit_msg_mode:
        config["commit_msg_mode"] = commit_msg_mode
    return config


def _detect_test_commands(target: Path) -> list[str]:
    """Compatibility wrapper around explorer.detect_test_commands."""
    return detect_test_commands(target)


def _sync_managed_block(
    source: Path,
    target: Path,
    mode: str,
    force: bool,
    apply: bool,
) -> tuple[bool, str | None]:
    try:
        if apply:
            result = sync_agents(target)
            return bool(result.get("changed")), None
        block_path = target / "sdd" / "agent-block.md"
        if mode == "install" or force or not block_path.is_file():
            block_path = source / "agent-block.md"
        block = block_path.read_text(encoding="utf-8")
        agents_path = target / "AGENTS.md"
        existing = (
            agents_path.read_text(encoding="utf-8")
            if agents_path.is_file()
            else ""
        )
        expected = merge_managed_block(existing, block)
        return expected != existing, None
    except OSError as exc:
        return False, f"cannot update AGENTS.md: {exc}"


def _gitignore_plan(target: Path) -> tuple[list[str], str]:
    path = target / ".gitignore"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    lines = {line.strip() for line in text.splitlines()}
    additions = [line for line in GITIGNORE_ENTRIES if line not in lines]
    if not additions:
        return [], text
    suffix = "" if not text or text.endswith("\n") else "\n"
    return additions, text + suffix + "\n".join(additions) + "\n"


def _layout_plan(target: Path) -> list[str]:
    relative_paths = (
        "docs",
        "sdd/context/services",
        "sdd/context/contracts",
        "sdd/context/adr",
    )
    return [item for item in relative_paths if not (target / item).exists()]


def _engine_plan(target: Path, args: argparse.Namespace) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    if not (target / "docs" / "specs").exists():
        actions.append({"action": "create-layout", "path": "docs/specs"})
    if not (target / "docs" / "prd-index.md").exists():
        actions.append({"action": "create-prd-index", "path": "docs/prd-index.md"})
    if not args.no_hooks:
        for name in ("pre-commit", "commit-msg", "pre-push"):
            relative = f".githooks/{name}"
            if not (target / relative).exists():
                actions.append({"action": "install-hook", "path": relative})
    if getattr(args, "multi_repo", False):
        if not (target / "repos.yaml").exists():
            actions.append({"action": "create-repos-yaml", "path": "repos.yaml"})
        if not (target / "docs" / "specs" / "FEAT-MAP.md").exists():
            actions.append(
                {
                    "action": "create-feat-map",
                    "path": "docs/specs/FEAT-MAP.md",
                }
            )
    if args.ci in {"github", "both"}:
        relative = ".github/workflows/sdd.yml"
        if not (target / relative).exists():
            actions.append({"action": "install-ci", "path": relative})
    if args.ci in {"gitlab", "both"}:
        relative = ".gitlab-ci.yml"
        if not (target / relative).exists():
            actions.append({"action": "install-ci", "path": relative})
    return actions


def _upgrade_engine_plan(
    source: Path,
    target: Path,
) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    for relative in ("docs/specs", "sdd/reports"):
        if not (target / relative).exists():
            actions.append({"action": "create-layout", "path": relative})
    if not (target / "docs" / "prd-index.md").exists():
        actions.append(
            {"action": "create-prd-index", "path": "docs/prd-index.md"}
        )
    for name in ("pre-commit", "commit-msg", "pre-push"):
        source_path = source / "hooks" / name
        destination = target / ".githooks" / name
        relative = destination.relative_to(target).as_posix()
        if not destination.is_file() or (
            destination.read_bytes() != source_path.read_bytes()
        ):
            actions.append({"action": "install-hook", "path": relative})
    if (target / ".git").exists():
        current = subprocess.run(
            ["git", "config", "--get", "core.hooksPath"],
            cwd=target,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if (
            current.returncode != 0
            or current.stdout.strip() != ".githooks"
        ):
            actions.append(
                {"action": "set-git-hooks", "path": ".githooks"}
            )
    return actions


def _run_engine_init(
    target: Path,
    args: argparse.Namespace,
    apply: bool,
    force: bool = False,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "actions": [],
        "warnings": [],
        "preserved": [],
        "errors": [],
    }
    if not apply:
        result["actions"] = _engine_plan(target, args)
        return result

    script = target / "sdd" / "scripts" / "sdd.py"
    command = [
        sys.executable,
        str(script),
        "--root",
        str(target),
        "init",
        "--ci",
        args.ci,
        "--json",
    ]
    if not args.no_hooks:
        command.append("--hooks")
    if getattr(args, "multi_repo", False):
        command.append("--multi-repo")
    if force:
        command.append("--force")
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    completed = subprocess.run(
        command,
        cwd=target,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if (
        completed.returncode != 0
        and "--json" in command
        and "unrecognized arguments" in (
            completed.stdout + completed.stderr
        )
    ):
        command.remove("--json")
        completed = subprocess.run(
            command,
            cwd=target,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        result["warnings"].append(
            "target SDD core predates `sdd init --json`; used text mode"
        )

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        result["errors"].append(
            f"low-level sdd init failed (exit {completed.returncode})"
            + (f": {detail}" if detail else "")
        )
        return result

    parsed = _parse_engine_json(completed.stdout)
    if parsed is None:
        changed = any(
            marker in completed.stdout
            for marker in ("wrote ", "created ", "prd_mode ->", "core.hooksPath")
        )
        if changed:
            result["actions"].append(
                {"action": "init-engine", "path": "sdd/scripts/sdd.py"}
            )
        return result

    result["actions"].extend(parsed.get("actions", []))
    result["warnings"].extend(parsed.get("warnings", []))
    result["preserved"].extend(parsed.get("preserved", []))
    return result


def _parse_engine_json(text: str) -> dict[str, Any] | None:
    stripped = text.strip()
    if not stripped:
        return None
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end <= start:
            return None
        try:
            payload = json.loads(stripped[start : end + 1])
        except json.JSONDecodeError:
            return None
    return payload if isinstance(payload, dict) else None


def _sync_manifest(target: Path, apply: bool) -> tuple[bool, str | None]:
    path = target / "sdd" / "manifest.json"
    previous = path.read_text(encoding="utf-8") if path.is_file() else ""
    try:
        expected = manifest_payload(target)
    except (OSError, FileNotFoundError) as exc:
        if apply:
            return False, f"cannot build sdd/manifest.json: {exc}"
        return True, None
    rendered = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
    changed = rendered != previous
    if changed and apply:
        try:
            write_manifest(target)
        except OSError as exc:
            return False, f"cannot write sdd/manifest.json: {exc}"
    return changed, None


def _run_checks(
    target: Path,
    args: argparse.Namespace,
    apply: bool,
    payload: dict[str, Any],
) -> None:
    if not apply:
        payload["checks"] = [
            {"name": "verify-core", "ok": None, "skipped": True},
            {"name": "verify-agent", "ok": None, "skipped": True},
        ]
        return
    core_errors = verify_core(target)
    payload["checks"].append(
        {
            "name": "verify-core",
            "ok": not core_errors,
            "errors": core_errors,
        }
    )
    for error in core_errors:
        payload["errors"].append(f"verify-core: {error}")
    if args.no_agent:
        payload["checks"].append(
            {"name": "verify-agent", "ok": None, "skipped": True}
        )
        return
    agent_errors = verify_agents(target)
    payload["checks"].append(
        {
            "name": "verify-agent",
            "ok": not agent_errors,
            "errors": agent_errors,
        }
    )
    for error in agent_errors:
        payload["errors"].append(f"verify-agent: {error}")


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result
