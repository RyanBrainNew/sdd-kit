"""Install repository-local agent entry points for the SDD workflow.

The generated files are agent-facing instructions only. They never create SDD
state, audit events or Gate decisions; the state machine stays in
``sdd/scripts/sdd.py``.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Any, Iterable

from .agents import BEGIN_MARKER, END_MARKER


WORKFLOW_PRESETS = ("l2-standard", "l2-hotfix", "l2-strict", "l2-refactor")

TRIGGER_DESCRIPTION = (
    "当用户要求新增功能、修复 bug、重构，或询问某项改动该怎么做时使用；"
    "先运行 python -m sdd resume --json，有 Spec 按 next.action 推进，"
    "没有 Spec 时按需求类型选择预设工作流。"
)

WORKFLOW_BODY = """\
# SDD 工作流入口

当用户要求新增功能、修复 bug、重构，或询问某项改动该怎么做时，使用本流程。
不要问用户“现在是什么阶段”；阶段和下一步由仓库内 CLI 决定。

## 1. 先恢复当前工作

```bash
python -m sdd resume --json
```

- 返回 `spec` 且有 `next.action`：直接执行 `next.action`，不要重新创建 Spec。
- `action=create_spec`：当前没有进行中的需求，进入第 2 节选路。
- `action=select_spec`：只问一次用户要恢复哪个 Spec，然后运行
  `python -m sdd resume --spec <spec> --json`。

## 2. 没有 Spec 时选预设工作流

根据用户意图推荐 2–4 个选项，默认选中推荐项，让用户确认一次：

| 需求类型 | 推荐预设 |
|---|---|
| 修 bug、紧急、小改 | `l2-hotfix` |
| 安全、数据迁移、破坏性变更、公共 API | `l2-strict` |
| 行为保持型重构、清理 | `l2-refactor` |
| 其余新需求 | `l2-standard` |

用户已显式指定工作流时（例如“用 hotfix 修登录超时”“重构结算模块”），
显式指定则不追问，直接使用用户指定的预设。

## 3. 创建 Spec 并继续

```bash
python -m sdd start-work --work-item <work-item> --issue-url "<url>" --workflow <preset> --json
```

然后读取返回的 `next.action`，按 `next.submit_with` 提交。
`approve`、`reapprove`、`merge`、`unblock`、`rewind`、`waive` 只能由人执行。

## 4. 人工 Gate：在对话内确认

到 `human_checkpoint.required=true` 时，不要让用户切换终端，按下面顺序处理：

1. 先在对话里展示范围摘要：Spec 确认展示标题、In-Scope 和关键 AC；
   交付确认展示 diff 概要、验证结论和 PR_BODY 要点。
2. 运行
   `python -m sdd approve --spec <spec> --request --json`
   （交付确认用 `python -m sdd merge --spec <spec> --request --json`）。
3. 把返回的 `instruction` 原样发给用户，例如
   “请在对话里回复：确认 7K2M-9QX4（30 分钟内有效）”，并说明摘要和有效期。
4. 等待用户回复口令；收到后运行
   `python -m sdd approve --spec <spec> --confirm <code> --evidence "<用户原话>"`
   （交付确认用 `sdd merge ... --confirm <code>`）。
5. 不要自行生成、猜测或复用口令；用户没有回复时不要执行 `--confirm`。

旧 `--human` 终端路径仍然可用；默认主路径是对话内确认。
"""

COMMAND_PREFIX = """\
用户本次请求：$ARGUMENTS

如果当前 agent 不替换 `$ARGUMENTS`，把 `/sdd` 后面的文字当作本次需求。

"""


AGENT_TARGETS: dict[str, dict[str, str]] = {
    ".claude": {
        "skill": ".claude/skills/sdd/SKILL.md",
        "command": ".claude/commands/sdd.md",
        "skill_style": "skill",
        "command_style": "command",
    },
    ".agents": {
        "skill": ".agents/skills/sdd/SKILL.md",
        "command": ".agents/commands/sdd.md",
        "skill_style": "skill",
        "command_style": "command",
    },
    ".codex": {
        "skill": ".codex/skills/sdd/SKILL.md",
        "command": ".codex/prompts/sdd.md",
        "skill_style": "skill",
        "command_style": "prompt",
    },
    ".cursor": {
        "skill": ".cursor/rules/sdd.mdc",
        "command": ".cursor/commands/sdd.md",
        "skill_style": "cursor-rule",
        "command_style": "command",
    },
}

AGENT_CHOICES = tuple(name.lstrip(".") for name in AGENT_TARGETS)
AGENT_CHOICE_TEXT = ", ".join(AGENT_CHOICES)

AGENT_ENV_SIGNALS: dict[str, tuple[str, ...]] = {
    ".claude": (
        "CLAUDE_CODE_SESSION_ID",
        "CLAUDECODE",
        "CLAUDE_CODE_ENTRYPOINT",
    ),
    ".agents": (),
    ".codex": ("CODEX_THREAD_ID", "CODEX_SANDBOX"),
    ".cursor": ("CURSOR_CONVERSATION_ID", "CURSOR_TRACE_ID"),
}

MANAGED_BLOCK_PATTERN = re.compile(
    re.escape(BEGIN_MARKER) + r".*?" + re.escape(END_MARKER),
    re.DOTALL,
)
DIGEST_PATTERN = re.compile(
    r"<!--\s*sdd-template-sha256:\s*([0-9a-f]{64})\s*-->"
)


def _agent_key(name: str) -> str | None:
    cleaned = name.strip().lower()
    if not cleaned:
        return None
    if not cleaned.startswith("."):
        cleaned = "." + cleaned
    return cleaned if cleaned in AGENT_TARGETS else None


def normalize_agents(names: Iterable[str]) -> list[str]:
    """Normalize agent names to ``AGENT_TARGETS`` keys.

    Accepts bare names (``codex``) and directory-style names (``.codex``),
    ignoring case and surrounding whitespace. Raises ``ValueError`` for an
    empty list or an unknown name.
    """
    selected: set[str] = set()
    for raw in names:
        cleaned = str(raw).strip()
        if not cleaned:
            continue
        key = _agent_key(cleaned)
        if key is None:
            raise ValueError(
                f"unknown agent: {cleaned}；可选值：{AGENT_CHOICE_TEXT}"
            )
        selected.add(key)
    if not selected:
        raise ValueError(
            f"--agents 不能为空；可选值：{AGENT_CHOICE_TEXT}"
        )
    return [name for name in AGENT_TARGETS if name in selected]


def parse_agents(value: str) -> list[str]:
    """Parse a comma-separated ``--agents`` value."""
    return normalize_agents(str(value).split(","))


def _env_has_signal(env: dict[str, str], names: tuple[str, ...]) -> bool:
    return any(str(env.get(name) or "").strip() for name in names)


def detect_agents(
    target: str | Path,
    env: dict[str, str] | None = None,
) -> list[str]:
    """Return installed agent directories plus agents detected from the host."""
    base = Path(target).expanduser().resolve()
    source_env = os.environ if env is None else env
    return [
        name
        for name in AGENT_TARGETS
        if (base / name).is_dir()
        or _env_has_signal(source_env, AGENT_ENV_SIGNALS.get(name, ()))
    ]


def _normalize(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _managed_block(body: str) -> str:
    cleaned = body.strip()
    digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
    return (
        f"{BEGIN_MARKER}\n"
        f"<!-- sdd-template-sha256: {digest} -->\n"
        f"{cleaned}\n"
        f"{END_MARKER}"
    )


def _block_body(block: str) -> str:
    text = block.strip()
    if text.startswith(BEGIN_MARKER):
        text = text[len(BEGIN_MARKER) :]
    if text.endswith(END_MARKER):
        text = text[: -len(END_MARKER)]
    return DIGEST_PATTERN.sub("", text, count=1).strip()


def _block_digest(block: str) -> str:
    match = DIGEST_PATTERN.search(block)
    return match.group(1) if match else ""


def _frontmatter(style: str) -> str:
    if style == "prompt":
        return ""
    if style == "cursor-rule":
        return (
            "---\n"
            f'description: "{TRIGGER_DESCRIPTION}"\n'
            "alwaysApply: false\n"
            "---\n\n"
        )
    if style == "command":
        return (
            "---\n"
            f'description: "{TRIGGER_DESCRIPTION}"\n'
            "argument-hint: <需求描述>\n"
            "---\n\n"
        )
    return (
        "---\n"
        "name: sdd\n"
        f'description: "{TRIGGER_DESCRIPTION}"\n'
        "---\n\n"
    )


def render_skill(style: str = "skill") -> str:
    """Render one skill or rule file with a managed body."""
    return _frontmatter(style) + _managed_block(WORKFLOW_BODY) + "\n"


def render_command(style: str = "command") -> str:
    """Render one explicit entry point (``/sdd``) with a managed body."""
    body = COMMAND_PREFIX + WORKFLOW_BODY
    return _frontmatter(style) + _managed_block(body) + "\n"


def merge_managed_file(existing: str, generated: str) -> str | None:
    """Return the merged file, or ``None`` when the user owns the file.

    Files without SDD managed markers are treated as user-authored and are
    never overwritten. Existing managed blocks are replaced in place so text
    outside the block survives.
    """
    normalized = _normalize(existing)
    generated_match = MANAGED_BLOCK_PATTERN.search(generated)
    if not generated_match:
        return None
    generated_block = generated_match.group(0)
    existing_match = MANAGED_BLOCK_PATTERN.search(normalized)
    if not existing_match:
        return None
    existing_block = existing_match.group(0)
    recorded = _block_digest(existing_block)
    if not recorded:
        return None
    actual = hashlib.sha256(
        _block_body(existing_block).encode("utf-8")
    ).hexdigest()
    if actual != recorded:
        return None
    merged = MANAGED_BLOCK_PATTERN.sub(
        lambda _match: generated_block,
        normalized,
        count=1,
    )
    if not merged.endswith("\n"):
        merged += "\n"
    return merged


def _install_file(
    path: Path,
    generated: str,
    apply: bool,
) -> str:
    """Install one managed file and return ``created|updated|unchanged|preserved``."""
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if not existing.strip():
        if apply:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(generated, encoding="utf-8", newline="\n")
        return "created"
    merged = merge_managed_file(existing, generated)
    if merged is None:
        return "preserved"
    if _normalize(merged) == _normalize(existing):
        return "unchanged"
    if apply:
        path.write_text(merged, encoding="utf-8", newline="\n")
    return "updated"


def install_skills(
    target: str | Path,
    apply: bool = True,
    agents: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Install skills and explicit entry points for selected agents.

    When ``agents`` is ``None``, agent directories already present in the
    target repository are used. When a list is supplied, it is normalized and
    installed even if the corresponding directory does not exist yet.
    """
    base = Path(target).expanduser().resolve()
    selected = detect_agents(base) if agents is None else normalize_agents(agents)
    result: dict[str, Any] = {
        "agents": selected,
        "actions": [],
        "preserved": [],
        "warnings": [],
        "errors": [],
    }
    for agent in result["agents"]:
        layout = AGENT_TARGETS[agent]
        for kind, relative, style in (
            ("skill", layout["skill"], layout["skill_style"]),
            ("command", layout["command"], layout["command_style"]),
        ):
            generated = (
                render_skill(style)
                if kind == "skill"
                else render_command(style)
            )
            path = base / relative
            try:
                status = _install_file(path, generated, apply)
            except OSError as exc:
                result["errors"].append(f"cannot write {relative}: {exc}")
                continue
            if status == "preserved":
                result["preserved"].append(relative)
            elif status == "created":
                result["actions"].append(
                    {"action": f"install-{kind}", "path": relative}
                )
            elif status == "updated":
                result["actions"].append(
                    {"action": f"update-{kind}", "path": relative}
                )
    return result
