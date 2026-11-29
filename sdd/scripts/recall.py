"""Knowledge recall for ``sdd/context``.

This module owns the file format, schema validation, generated index and the
rule-only harvest used when a Spec is archived. It deliberately performs no
state transitions and never writes ``state.json`` or ``events.jsonl``.
"""

from __future__ import annotations

import fnmatch
import json
import re
import subprocess
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable


class RecallError(Exception):
    """Raised when recall cannot read or write the context tree."""


RECALL_TYPES = ("convention", "pitfall")
TYPE_DIRS = {"convention": "conventions", "pitfall": "pitfalls"}
TYPE_PREFIX = {"convention": "CONV", "pitfall": "PIT"}
REQUIRED_FIELDS = ("id", "type", "scope", "source", "verified_at", "status")
STATUSES = {"active", "stale", "superseded"}
INDEX_RELATIVE = "sdd/context/index.md"
DEFAULT_BUNDLE_LIMIT = 5
MAX_CANDIDATES = 30

SPEC_SOURCE_RE = re.compile(
    r"^(SPEC-[A-Z][A-Z0-9]*-[0-9]{3})(?:[/#].*)?$"
)
COMMIT_SOURCE_RE = re.compile(r"^(?:commit:)?([0-9a-fA-F]{7,40})$")
PR_SOURCE_RE = re.compile(r"^(?:PR#|#?pull/|https?://\S+/pull/)(?P<num>[0-9]+)$")
RETRO_SOURCE_RE = re.compile(r"^retro\s+(\d{4}-\d{2}-\d{2})$")
HEX_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
PATH_TOKEN_RE = re.compile(r"`([^`\n]+)`")
PATH_PREFIXES = {
    "src",
    "tests",
    "test",
    "sdd",
    "docs",
    "services",
    "service",
    "apps",
    "app",
    "packages",
    "scripts",
    "deploy",
    "web",
    "api",
    "lib",
    "internal",
    "pkg",
    "cmd",
    "config",
    "contracts",
    "migrations",
    "db",
    "site",
}
FILE_SUFFIXES = {
    ".py",
    ".pyi",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".java",
    ".kt",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".cs",
    ".sql",
    ".yaml",
    ".yml",
    ".json",
    ".jsonl",
    ".md",
    ".proto",
    ".xml",
    ".sh",
    ".ps1",
    ".css",
    ".html",
    ".vue",
    ".svelte",
}


def context_root(root: Path) -> Path:
    return root / "sdd" / "context"


def _config(root: Path) -> dict[str, Any]:
    path = root / "sdd" / "config.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def spec_root(root: Path) -> Path:
    return root / str(_config(root).get("spec_root") or "docs/specs")


def find_spec_dir(root: Path, spec_id: str) -> Path | None:
    base = spec_root(root)
    direct = base / spec_id
    if direct.is_dir():
        return direct
    matches = [path for path in base.glob(spec_id) if path.is_dir()]
    return matches[0] if len(matches) == 1 else None


def applicable(root: Path) -> bool:
    base = context_root(root)
    return any((base / dirname).is_dir() for dirname in TYPE_DIRS.values())


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _split_inline(value: str) -> list[str]:
    items: list[str] = []
    current: list[str] = []
    quote = ""
    for char in value:
        if quote:
            current.append(char)
            if char == quote:
                quote = ""
            continue
        if char in {"'", '"'}:
            quote = char
            current.append(char)
            continue
        if char == ",":
            items.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    items.append("".join(current).strip())
    return [item for item in items if item]


def _scalar(raw: str) -> Any:
    value = raw.strip()
    if value in {"", "null", "~", "None"}:
        return None
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [
            item.strip().strip("'\"")
            for item in _split_inline(inner)
            if item.strip()
        ]
    return value.strip("'\"")


def parse_entry_text(text: str) -> tuple[dict[str, Any], str, list[str]]:
    """Parse the small YAML subset used by context entries."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, normalized, ["缺少 YAML front-matter（首行必须是 ---）"]
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}, normalized, ["front-matter 没有结束标记 ---"]
    data: dict[str, Any] = {}
    errors: list[str] = []
    current: str | None = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1].isspace() and line.lstrip().startswith("- "):
            if current is None:
                errors.append(f"front-matter 列表项缺少字段名：{line.strip()}")
                continue
            if not isinstance(data.get(current), list):
                data[current] = []
            data[current].append(_scalar(line.lstrip()[2:]))
            continue
        if ":" not in line:
            errors.append(f"front-matter 行无法解析：{line.strip()}")
            current = None
            continue
        key, raw = line.split(":", 1)
        key = key.strip()
        if not key:
            errors.append(f"front-matter 字段名为空：{line.strip()}")
            current = None
            continue
        current = key
        if not raw.strip():
            data[key] = []
        else:
            data[key] = _scalar(raw)
    return data, "\n".join(lines[end + 1 :]), errors


def _entry_title(entry: dict[str, Any]) -> str:
    match = re.search(r"(?m)^##\s+(.+?)\s*$", str(entry.get("body") or ""))
    if match:
        return match.group(1).strip()
    return Path(str(entry.get("path") or "")).stem


def _semantic_scope(value: Any) -> list[str]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _glob_is_valid(value: str) -> bool:
    text = value.replace("\\", "/").strip()
    if not text or text.startswith("/") or text.startswith("../"):
        return False
    if re.match(r"^[A-Za-z]:", text):
        return False
    if any(part == ".." for part in text.split("/")):
        return False
    if text.count("[") != text.count("]"):
        return False
    return True


def _parse_date(value: Any) -> datetime | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        try:
            day = date.fromisoformat(text)
        except ValueError:
            return None
        parsed = datetime(day.year, day.month, day.day)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return parsed


def _verified_after_change(verified_value: Any, changed: datetime) -> bool:
    verified = _parse_date(verified_value)
    if verified is None:
        return False
    if re.search(r"[T ]\d{2}:\d{2}", str(verified_value or "")):
        return changed > verified
    return changed.date() > verified.date()


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def _git_repo(root: Path) -> bool:
    try:
        return _git(root, "rev-parse", "--is-inside-work-tree").returncode == 0
    except OSError:
        return False


def source_spec_id(source: str) -> str | None:
    match = SPEC_SOURCE_RE.match(str(source or "").strip())
    return match.group(1) if match else None


def _remote_repo(root: Path) -> str | None:
    if not _git_repo(root):
        return None
    result = _git(root, "remote", "get-url", "origin")
    if result.returncode != 0:
        return None
    match = re.search(r"github\.com[:/]([^/\s]+)/([^/\s.]+)", result.stdout.strip())
    return f"{match.group(1)}/{match.group(2)}" if match else None


def resolve_source(root: Path, source: str) -> tuple[bool, str]:
    value = str(source or "").strip()
    if not value:
        return False, "source 为空"
    spec_id = source_spec_id(value)
    if spec_id:
        if find_spec_dir(root, spec_id) is None:
            return False, f"source 指向的 Spec 不存在：{spec_id}"
        return True, ""
    retro_match = RETRO_SOURCE_RE.match(value)
    if retro_match:
        if _parse_date(retro_match.group(1)) is None:
            return False, f"source 的 retro 日期不合法：{value}"
        return True, ""
    if value.startswith("commit:"):
        value = value.split(":", 1)[1].strip()
    if COMMIT_SOURCE_RE.match(value) or HEX_RE.match(value):
        if not _git_repo(root):
            return False, f"source 指向的 commit {value} 无法解析：当前目录不是 Git 仓库"
        result = _git(root, "cat-file", "-e", f"{value}^{{commit}}")
        if result.returncode != 0:
            return False, f"source 指向的 commit 不可达：{value}"
        return True, ""
    pr_match = PR_SOURCE_RE.match(value)
    if pr_match:
        number = pr_match.group("num")
        repo = _remote_repo(root)
        command = ["gh", "pr", "view", number, "--json", "number"]
        if repo:
            command.extend(["-R", repo])
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, f"source 指向的 PR #{number} 无法解析：{exc}"
        if result.returncode != 0:
            return False, f"source 指向的 PR #{number} 不可达"
        return True, ""
    return False, (
        f"source 无法解析：{value}"
        "（支持 SPEC-xxx、commit:<sha>、PR#<n>、retro YYYY-MM-DD）"
    )


def _mtime(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime, tz=datetime.now().astimezone().tzinfo)


def source_changed_at(root: Path, spec_id: str) -> datetime | None:
    directory = find_spec_dir(root, spec_id)
    if directory is None:
        return None
    spec_file = directory / "spec.md"
    if not spec_file.is_file():
        return None
    changed: list[datetime] = []
    relative = spec_file.relative_to(root).as_posix()
    if _git_repo(root):
        result = _git(root, "log", "-1", "--format=%cI", "--", relative)
        if result.returncode == 0 and result.stdout.strip():
            parsed = _parse_date(result.stdout.strip())
            if parsed:
                changed.append(parsed)
        status = _git(root, "status", "--porcelain", "--", relative)
        if status.returncode == 0 and status.stdout.strip():
            changed.append(datetime.now().astimezone())
    if not changed:
        changed.append(_mtime(spec_file))
    return max(changed)


def _entry_errors(root: Path, entry: dict[str, Any], dir_type: str) -> list[str]:
    label = str(entry.get("id") or entry.get("path") or "entry")
    errors: list[str] = []
    missing = [
        field
        for field in REQUIRED_FIELDS
        if entry.get(field) in (None, "", [])
    ]
    if missing:
        errors.append(
            f"{label} 缺少 front-matter 字段：" + ", ".join(missing)
        )
    entry_id = str(entry.get("id") or "").strip()
    entry_type = str(entry.get("type") or "").strip()
    if entry_type and entry_type not in RECALL_TYPES:
        errors.append(
            f"{label} 的 type 必须是 convention 或 pitfall"
        )
    elif entry_type and entry_type != dir_type:
        errors.append(
            f"{label} 的 type={entry_type} 与目录 {dir_type} 不一致"
        )
    prefix = TYPE_PREFIX.get(entry_type)
    if entry_id and prefix and not re.fullmatch(rf"{prefix}-\d{{4}}", entry_id):
        errors.append(f"{label} 的 id 必须符合 {prefix}-NNNN")
    scopes = _semantic_scope(entry.get("scope"))
    if entry.get("scope") not in (None, "", []) and not scopes:
        errors.append(f"{label} 的 scope 必须是非空 glob 列表")
    for scope in scopes:
        if not _glob_is_valid(scope):
            errors.append(f"{label} 的 scope 非法 glob：{scope}")
    status = str(entry.get("status") or "").strip()
    if status and status not in STATUSES:
        errors.append(
            f"{label} 的 status 必须是 active/stale/superseded"
        )
    verified = entry.get("verified_at")
    if verified not in (None, "") and _parse_date(verified) is None:
        errors.append(f"{label} 的 verified_at 不是 ISO 日期：{verified}")
    source = str(entry.get("source") or "").strip()
    if source:
        ok, message = resolve_source(root, source)
        if not ok:
            errors.append(f"{label} {message}")
    return errors


def _iter_paths(root: Path, include_examples: bool) -> Iterable[tuple[str, Path]]:
    base = context_root(root)
    for entry_type, dirname in TYPE_DIRS.items():
        directory = base / dirname
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            if _is_example_name(path.name) and not include_examples:
                continue
            yield entry_type, path


def _is_example_name(name: str) -> bool:
    lowered = name.lower()
    return ".example." in lowered or "-example." in lowered


def load_entries(
    root: Path,
    include_examples: bool = False,
) -> tuple[list[dict[str, Any]], list[str], list[dict[str, Any]]]:
    entries: list[dict[str, Any]] = []
    examples: list[dict[str, Any]] = []
    errors: list[str] = []
    for dir_type, path in _iter_paths(root, include_examples=True):
        data, body, parse_errors = parse_entry_text(_read(path))
        entry = {
            **data,
            "scope": _semantic_scope(data.get("scope")),
            "path": path.relative_to(root).as_posix(),
            "body": body,
            "dir_type": dir_type,
        }
        entry["title"] = _entry_title(entry)
        is_example = _is_example_name(path.name)
        if is_example:
            if include_examples:
                examples.append(entry)
            continue
        entries.append(entry)
        if parse_errors:
            errors.extend(f"{entry['path']} {message}" for message in parse_errors)
        errors.extend(_entry_errors(root, entry, dir_type))
    return entries, list(dict.fromkeys(errors)), examples


def _cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def render_index(
    entries: list[dict[str, Any]],
    examples: list[dict[str, Any]],
) -> str:
    lines = [
        "# Context 知识索引",
        "",
        "> 本文件由 `python -m sdd recall check --write-index` 生成，禁止手写。",
        "> 条目按类型和 ID 排序；`*.example.md` / `*-example.md` 只作样例，不参与校验和注入。",
        "",
        "## 条目",
        "",
    ]
    if entries:
        lines.append("| ID | Type | Scope | Source | Verified | Status | Path |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for entry in sorted(
            entries,
            key=lambda item: (
                RECALL_TYPES.index(str(item.get("type")))
                if str(item.get("type")) in RECALL_TYPES
                else 99,
                str(item.get("id") or ""),
                str(item.get("path") or ""),
            ),
        ):
            lines.append(
                "| {id} | {type} | {scope} | {source} | {verified} | {status} | {path} |".format(
                    id=_cell(entry.get("id")),
                    type=_cell(entry.get("type")),
                    scope=_cell(", ".join(_semantic_scope(entry.get("scope")))),
                    source=_cell(entry.get("source")),
                    verified=_cell(entry.get("verified_at")),
                    status=_cell(entry.get("status")),
                    path=_cell(entry.get("path")),
                )
            )
    else:
        lines.append("_（暂无条目）_")
    if examples:
        lines.extend(
            [
                "",
                "## 样例",
                "",
                "| ID | Type | Source | Path |",
                "| --- | --- | --- | --- |",
            ]
        )
        for entry in sorted(examples, key=lambda item: str(item.get("path") or "")):
            lines.append(
                "| {id} | {type} | {source} | {path} |".format(
                    id=_cell(entry.get("id") or Path(str(entry.get("path"))).stem),
                    type=_cell(entry.get("type") or entry.get("dir_type")),
                    source=_cell(entry.get("source")),
                    path=_cell(entry.get("path")),
                )
            )
    return "\n".join(lines) + "\n"


def _index_payload(
    root: Path,
    entries: list[dict[str, Any]],
    examples: list[dict[str, Any]],
    write_index: bool,
) -> tuple[bool, bool, str]:
    path = root / INDEX_RELATIVE
    expected = render_index(entries, examples)
    actual = _read(path) if path.is_file() else ""
    match = actual.replace("\r\n", "\n") == expected
    written = False
    if write_index and not match:
        _write(path, expected)
        written = True
        match = True
    return match, written, str(path.relative_to(root).as_posix())


def check_recall(root: Path, write_index: bool = False) -> dict[str, Any]:
    if not applicable(root):
        return {
            "ok": True,
            "kind": "recall_check",
            "skipped": True,
            "entries": 0,
            "errors": [],
            "stale": [],
            "index": {"path": INDEX_RELATIVE, "match": True, "written": False},
        }
    entries, errors, examples = load_entries(root, include_examples=True)
    stale: list[dict[str, Any]] = []
    for entry in entries:
        spec_id = source_spec_id(str(entry.get("source") or ""))
        if not spec_id:
            continue
        verified = _parse_date(entry.get("verified_at"))
        changed = source_changed_at(root, spec_id)
        reason = ""
        if str(entry.get("status") or "") == "stale":
            reason = "status 已标记为 stale"
        elif verified and changed and _verified_after_change(
            entry.get("verified_at"), changed
        ):
            reason = "source 在 verified_at 之后有变更"
        if reason:
            stale.append(
                {
                    "id": entry.get("id"),
                    "path": entry.get("path"),
                    "source": entry.get("source"),
                    "verified_at": entry.get("verified_at"),
                    "source_changed_at": changed.isoformat()
                    if changed
                    else "",
                    "reason": reason,
                }
            )
    for item in stale:
        errors.append(
            f"{item['id']} 需要复核：{item['reason']}"
            f"（source={item['source']}, verified_at={item['verified_at']}）"
        )
    match, written, index_path = _index_payload(
        root, entries, examples, write_index
    )
    if not match:
        errors.append(
            f"{index_path} 与生成结果不一致；"
            "运行 `python -m sdd recall check --write-index` 重新生成"
        )
    payload: dict[str, Any] = {
        "ok": not errors,
        "kind": "recall_check",
        "entries": len(entries),
        "counts": {
            "convention": sum(
                1 for item in entries if item.get("type") == "convention"
            ),
            "pitfall": sum(
                1 for item in entries if item.get("type") == "pitfall"
            ),
        },
        "stale": stale,
        "errors": list(dict.fromkeys(errors)),
        "index": {
            "path": index_path,
            "match": match,
            "written": written,
        },
    }
    return payload


def list_recall(root: Path, write_index: bool = False) -> dict[str, Any]:
    entries, errors, examples = load_entries(root, include_examples=True)
    match, written, index_path = _index_payload(
        root, entries, examples, write_index
    )
    return {
        "ok": not errors,
        "kind": "recall_list",
        "entries": [
            {
                "id": entry.get("id"),
                "type": entry.get("type"),
                "title": entry.get("title"),
                "scope": entry.get("scope"),
                "source": entry.get("source"),
                "verified_at": entry.get("verified_at"),
                "status": entry.get("status"),
                "path": entry.get("path"),
            }
            for entry in entries
        ],
        "counts": {
            "convention": sum(
                1 for item in entries if item.get("type") == "convention"
            ),
            "pitfall": sum(
                1 for item in entries if item.get("type") == "pitfall"
            ),
        },
        "errors": errors,
        "index": {
            "path": index_path,
            "match": match,
            "written": written,
        },
    }


def scope_matches(pattern: str, path: str) -> bool:
    raw = pattern.replace("\\", "/").strip()
    candidate = path.replace("\\", "/").strip().lstrip("./")
    if not raw or not candidate:
        return False
    if fnmatch.fnmatchcase(candidate, raw):
        return True
    if raw.endswith("/**"):
        base = raw[:-3].rstrip("/")
        return candidate == base or candidate.startswith(base + "/")
    return False


def recall_context(
    root: Path,
    allowed_paths: Iterable[str],
    limit: int = DEFAULT_BUNDLE_LIMIT,
) -> list[dict[str, Any]]:
    if not applicable(root):
        return []
    paths = [str(item) for item in allowed_paths if str(item).strip()]
    if not paths:
        return []
    entries, _errors, _examples = load_entries(root)
    matched: list[dict[str, Any]] = []
    for entry in entries:
        if str(entry.get("status") or "") != "active":
            continue
        scopes = _semantic_scope(entry.get("scope"))
        if not any(
            scope_matches(scope, path)
            for scope in scopes
            for path in paths
        ):
            continue
        body = str(entry.get("body") or "").strip()
        matched.append(
            {
                "id": entry.get("id"),
                "type": entry.get("type"),
                "title": entry.get("title"),
                "scope": scopes,
                "source": entry.get("source"),
                "verified_at": entry.get("verified_at"),
                "status": entry.get("status"),
                "path": entry.get("path"),
                "body": body[:2000],
                "truncated": len(body) > 2000,
            }
        )
    matched.sort(
        key=lambda item: (
            RECALL_TYPES.index(str(item.get("type")))
            if str(item.get("type")) in RECALL_TYPES
            else 99,
            -(
                _parse_date(item.get("verified_at")).timestamp()
                if _parse_date(item.get("verified_at"))
                else 0
            ),
            str(item.get("id")),
        )
    )
    return matched[: max(0, limit)]


def bundle_limit(root: Path) -> int:
    raw = _config(root).get("recall_bundle_limit", DEFAULT_BUNDLE_LIMIT)
    try:
        value = int(raw)
    except (TypeError, ValueError):
        value = DEFAULT_BUNDLE_LIMIT
    return max(1, min(value, 20))


def _looks_like_path(value: str) -> bool:
    text = re.sub(r":\d+(?::\d+)?$", "", value.strip().replace("\\", "/"))
    if not text or "://" in text or any(char.isspace() for char in text):
        return False
    if text.startswith(("docs/specs/", ".sdd/", "http")):
        return False
    cleaned = text.split("#", 1)[0].strip()
    if not cleaned or not _glob_is_valid(cleaned):
        return False
    suffix = Path(cleaned.rstrip("/")).suffix.lower()
    if "/" not in cleaned:
        return suffix in FILE_SUFFIXES
    first = cleaned.split("/", 1)[0]
    return first in PATH_PREFIXES or suffix in FILE_SUFFIXES


def _infer_scope(directory: Path, extra: Iterable[str] = ()) -> list[str]:
    paths: list[str] = []
    for token in extra:
        value = re.split(r"[:,，\s]+", str(token).strip())[0].replace("\\", "/")
        value = re.sub(r":\d+(?::\d+)?$", "", value)
        if _looks_like_path(value):
            paths.append(value)
    for text in (
        _read(directory / "design.md"),
        _read(directory / "tasks.md"),
    ):
        for token in PATH_TOKEN_RE.findall(text):
            value = token.strip().replace("\\", "/")
            value = re.sub(r":\d+(?::\d+)?$", "", value)
            if _looks_like_path(value):
                paths.append(value)
    unique = [
        item
        for item in dict.fromkeys(paths)
        if _glob_is_valid(item) and not item.startswith("..")
    ]
    if unique:
        return unique[:8]
    spec_name = directory.name
    return [f"docs/specs/{spec_name}/**", "tests/**"]


def _sections(text: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    current = ""
    for line in text.replace("\r\n", "\n").splitlines():
        match = re.match(r"^#{2,6}\s+(.+?)\s*$", line)
        if match:
            current = match.group(1).strip()
            result.setdefault(current, [])
            continue
        if current:
            result[current].append(line)
    return result


def _bullets(lines: Iterable[str]) -> list[str]:
    items: list[str] = []
    for line in lines:
        match = re.match(r"^\s*[-*]\s+(.+?)\s*$", line)
        if match:
            value = match.group(1).strip()
            if value and not value.startswith(("[ ]", "[x]", "（", "(")):
                items.append(value)
    return items


def _short(value: str, limit: int = 60) -> str:
    text = re.sub(r"\s+", " ", value).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _candidate(
    entry_type: str,
    source: str,
    title: str,
    body: str,
    scope: list[str],
) -> dict[str, Any]:
    return {
        "type": entry_type,
        "source": source,
        "title": title,
        "body": body.strip() + "\n",
        "scope": scope,
    }


def _spec_constraint_candidates(
    root: Path, directory: Path, spec_id: str, scope: list[str]
) -> list[dict[str, Any]]:
    text = _read(directory / "spec.md")
    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    for heading, lines in _sections(text).items():
        if not any(key in heading for key in ("约束", "非功能", "Constraint", "Non-functional")):
            continue
        for bullet in _bullets(lines):
            if len(bullet) < 12 or len(bullet) > 400:
                continue
            if not re.search(
                r"必须|禁止|只能|不得|统一|所有|至少|不能|should|must|never",
                bullet,
                re.IGNORECASE,
            ):
                continue
            title = _short(bullet)
            if title in seen:
                continue
            seen.add(title)
            body = "\n".join(
                [
                    f"## {title}",
                    "",
                    bullet,
                    "",
                    f"**证据**：`{directory.relative_to(root).as_posix()}/spec.md`",
                    "**失效条件**：相关约束从 Spec 移除或系统边界变化时需复核。",
                ]
            )
            candidates.append(
                _candidate(
                    "convention",
                    f"{spec_id}#constraints",
                    title,
                    body,
                    scope,
                )
            )
            if len(candidates) >= 8:
                return candidates
    return candidates


def _change_set_records(directory: Path) -> list[dict[str, Any]]:
    text = _read(directory / "change-set.md")
    records: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for line in text.splitlines():
        heading = re.match(r"^##\s+(CHG-\d{3})\b\s*(.*)$", line.strip())
        if heading:
            current = {"id": heading.group(1), "title": heading.group(2).strip()}
            records.append(current)
            continue
        if current is None:
            continue
        match = re.match(r"^\s*-\s*([A-Za-z0-9-]+)\s*:\s*(.*)$", line)
        if match:
            current[match.group(1).strip().lower()] = match.group(2).strip()
    return records


def _change_set_candidates(
    root: Path,
    directory: Path,
    spec_id: str,
    scope: list[str],
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for record in _change_set_records(directory):
        reason = str(record.get("reason") or "").strip()
        if not reason:
            continue
        code_paths = [
            item.strip().strip("`")
            for item in re.split(r"[,，、;；\s]+", str(record.get("code-paths") or ""))
            if item.strip() and item.strip() not in {"-", "—"}
        ]
        item_scope = _infer_scope(directory, code_paths)
        title = _short(reason)
        if re.search(r"修复|问题|缺陷|遗漏|错误|失败|bug|fix", reason, re.IGNORECASE):
            body = "\n".join(
                [
                    f"## {title}",
                    "",
                    f"- 触发条件：{record['id']} 登记的条件发生变化。",
                    f"- 症状：{reason}",
                    "- 正确做法：先登记 change-set、复核影响范围，再修改代码。",
                    "",
                    f"**证据**：`{directory.relative_to(root).as_posix()}/change-set.md` 的 {record['id']}",
                ]
            )
            entry_type = "pitfall"
        else:
            body = "\n".join(
                [
                    f"## {title}",
                    "",
                    reason,
                    "",
                    f"**证据**：`{directory.relative_to(root).as_posix()}/change-set.md` 的 {record['id']}",
                    "**失效条件**：相关接口或模块边界变化时需复核。",
                ]
            )
            entry_type = "convention"
        candidates.append(
            _candidate(
                entry_type,
                f"{spec_id}#{record['id']}",
                title,
                body,
                item_scope or scope,
            )
        )
    return candidates


def _gate_candidates(
    root: Path,
    directory: Path,
    spec_id: str,
    scope: list[str],
) -> list[dict[str, Any]]:
    text = _read(directory / "gates.md")
    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not re.fullmatch(r"G[0-5]", cells[0]):
            continue
        gate, state, _mode, result, evidence, at = cells[:6]
        if result.upper() not in {"FAIL", "FAILED", "BLOCK", "BLOCKED"}:
            continue
        key = f"{gate}|{at}|{evidence}"
        if key in seen:
            continue
        seen.add(key)
        title = f"{gate} 在 {state} 阶段失败"
        body = "\n".join(
            [
                f"## {title}",
                "",
                f"- 触发条件：在 {state} 阶段执行 {gate}，结果为 {result}。",
                f"- 症状：{evidence or 'Gate 未通过，无法继续归档。'}",
                "- 正确做法：先修复对应检查并重新执行 Gate，再提交归档。",
                "",
                f"**证据**：`{directory.relative_to(root).as_posix()}/gates.md`（{at}）",
            ]
        )
        candidates.append(
            _candidate("pitfall", f"{spec_id}#{gate}", title, body, scope)
        )
    return candidates


def _rework_candidates(
    root: Path,
    directory: Path,
    spec_id: str,
    scope: list[str],
) -> list[dict[str, Any]]:
    try:
        state = json.loads(_read(directory / "state.json") or "{}")
    except json.JSONDecodeError:
        return []
    records: list[dict[str, Any]] = []
    if isinstance(state.get("reworks"), list):
        records.extend(item for item in state["reworks"] if isinstance(item, dict))
    for item in state.get("history", []) if isinstance(state.get("history"), list) else []:
        rework = item.get("rewind") if isinstance(item, dict) else None
        if isinstance(rework, dict):
            records.append(rework)
    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    for record in records:
        reason = str(record.get("reason") or "").strip()
        if not reason or reason in seen:
            continue
        seen.add(reason)
        source_stage = str(record.get("from") or "?")
        target_stage = str(record.get("to") or "?")
        gates = ", ".join(str(item) for item in record.get("invalidated_gates", []))
        title = _short(f"返工：{reason}")
        body = "\n".join(
            [
                f"## {title}",
                "",
                f"- 触发条件：{source_stage} → {target_stage} 回退。",
                f"- 症状：{reason}；返工使 {gates or '相关 Gate'} 失效。",
                f"- 正确做法：在 {target_stage} 阶段完成前复核该问题，"
                "修复后重新通过失效 Gate。",
                "",
                f"**证据**：`{directory.relative_to(root).as_posix()}/state.json` 的 reworks 记录",
            ]
        )
        candidates.append(
            _candidate(
                "pitfall",
                f"{spec_id}#rewind",
                title,
                body,
                scope,
            )
        )
    events_path = directory / "events.jsonl"
    for line in _read(events_path).splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        rework = event.get("rewind")
        if not isinstance(rework, dict):
            if str(event.get("event") or "") != "rewind":
                continue
            rework = event
        reason = str(rework.get("reason") or event.get("evidence") or "").strip()
        if not reason or reason in seen:
            continue
        seen.add(reason)
        source_stage = str(rework.get("from") or event.get("from_state") or "?")
        target_stage = str(rework.get("to") or event.get("to_state") or "?")
        title = _short(f"返工：{reason}")
        body = "\n".join(
            [
                f"## {title}",
                "",
                f"- 触发条件：{source_stage} → {target_stage} 回退。",
                f"- 症状：{reason}；返工记录出现在审计流中。",
                f"- 正确做法：在 {target_stage} 阶段完成前复核该问题，"
                "修复后重新通过失效 Gate。",
                "",
                f"**证据**：`{directory.relative_to(root).as_posix()}/events.jsonl` 的 rewind 事件",
            ]
        )
        candidates.append(
            _candidate(
                "pitfall",
                f"{spec_id}#rewind",
                title,
                body,
                scope,
            )
        )
    return candidates


def _review_comment_candidates(
    root: Path,
    directory: Path,
    spec_id: str,
    scope: list[str],
) -> list[dict[str, Any]]:
    text = _read(directory / "verification.md")
    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    pattern = re.compile(
        r"(?im)^\s*(?:[-*]\s*)?(?:Findings|审查发现|问题)\s*[:：]\s*(.+)$"
    )
    for match in pattern.finditer(text):
        value = match.group(1).strip()
        if not value or re.fullmatch(
            r"(?i)\s*(none|no|无|没有|0)\s*[。.]?\s*", value
        ):
            continue
        if value in seen:
            continue
        seen.add(value)
        title = _short(f"独立审查发现：{value}")
        body = "\n".join(
            [
                f"## {title}",
                "",
                "- 触发条件：独立审查在 verification.md 记录了该问题。",
                f"- 症状：{value}",
                "- 正确做法：按审查意见修复并补回归证据后再进入 PR_READY。",
                "",
                f"**证据**：`{directory.relative_to(root).as_posix()}/verification.md`",
            ]
        )
        candidates.append(
            _candidate(
                "pitfall",
                f"{spec_id}#review",
                title,
                body,
                scope,
            )
        )
    return candidates


def _review_candidates(
    root: Path,
    directory: Path,
    spec_id: str,
    scope: list[str],
) -> list[dict[str, Any]]:
    path = directory / "review-findings.json"
    if not path.is_file():
        return []
    try:
        payload = json.loads(_read(path) or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(payload, list):
        return []
    candidates: list[dict[str, Any]] = []
    for finding in payload:
        if not isinstance(finding, dict):
            continue
        severity = str(finding.get("severity") or "").lower()
        blocking = bool(finding.get("blocking"))
        if not blocking and severity not in {"high", "critical"}:
            continue
        finding_id = str(finding.get("id") or "REVIEW")
        impact = str(finding.get("impact") or finding.get("evidence") or "").strip()
        title = _short(f"Review {finding_id}：{impact}")
        body = "\n".join(
            [
                f"## {title}",
                "",
                f"- 触发条件：{finding.get('location') or '审查发现相关路径'}。",
                f"- 症状：{impact or '审查发现问题。'}",
                f"- 正确做法：{finding.get('recommendation') or '按审查建议修复并回归。'}",
                "",
                f"**证据**：`{directory.relative_to(root).as_posix()}/review-findings.json` 的 {finding_id}",
            ]
        )
        finding_scope = _infer_scope(
            directory,
            [str(finding.get("location") or "")],
        )
        candidates.append(
            _candidate(
                "pitfall",
                f"{spec_id}#{finding_id}",
                title,
                body,
                finding_scope or scope,
            )
        )
    return candidates


def _signature(item: dict[str, Any]) -> str:
    return "|".join(
        [
            str(item.get("type") or ""),
            str(item.get("source") or ""),
            re.sub(r"\s+", " ", str(item.get("title") or "")).strip().lower(),
        ]
    )


def _next_id(entry_type: str, used: set[str]) -> str:
    prefix = TYPE_PREFIX[entry_type]
    number = 1
    while f"{prefix}-{number:04d}" in used:
        number += 1
    value = f"{prefix}-{number:04d}"
    used.add(value)
    return value


def _render_entry(item: dict[str, Any]) -> str:
    scope = json.dumps(_semantic_scope(item.get("scope")), ensure_ascii=False)
    return "\n".join(
        [
            "---",
            f"id: {item['id']}",
            f"type: {item['type']}",
            f"scope: {scope}",
            f"source: {item['source']}",
            f"verified_at: {item['verified_at']}",
            "status: active",
            "supersedes: null",
            "---",
            "",
            str(item["body"]).strip(),
            "",
        ]
    )


def harvest(
    root: Path,
    spec_id: str,
    write: bool = False,
) -> dict[str, Any]:
    directory = find_spec_dir(root, spec_id)
    if directory is None:
        raise RecallError(f"找不到 Spec：{spec_id}")
    scope = _infer_scope(directory)
    candidates: list[dict[str, Any]] = []
    candidates.extend(_rework_candidates(root, directory, spec_id, scope))
    candidates.extend(_gate_candidates(root, directory, spec_id, scope))
    candidates.extend(_review_candidates(root, directory, spec_id, scope))
    candidates.extend(_review_comment_candidates(root, directory, spec_id, scope))
    candidates.extend(_change_set_candidates(root, directory, spec_id, scope))
    candidates.extend(_spec_constraint_candidates(root, directory, spec_id, scope))
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in candidates:
        signature = _signature(item)
        if signature in seen:
            continue
        seen.add(signature)
        deduped.append(item)
    candidates = deduped[:MAX_CANDIDATES]

    existing, _errors, _examples = load_entries(root)
    by_signature = {_signature(item): item for item in existing}
    used = {str(item.get("id") or "") for item in existing}
    today = date.today().isoformat()
    for item in candidates:
        item["verified_at"] = today
        item["status"] = "active"
        match = by_signature.get(_signature(item))
        if match:
            item["id"] = str(match.get("id"))
            item["exists"] = True
        else:
            item["id"] = _next_id(str(item["type"]), used)
            item["exists"] = False
        item["path"] = (
            f"sdd/context/{TYPE_DIRS[str(item['type'])]}/{item['id']}.md"
        )

    written: list[str] = []
    skipped: list[str] = []
    conflicts: list[dict[str, str]] = []
    if write:
        for item in candidates:
            path = root / item["path"]
            if item["exists"]:
                skipped.append(str(item["id"]))
                continue
            if path.exists():
                conflicts.append(
                    {
                        "id": str(item["id"]),
                        "path": item["path"],
                        "message": "目标文件已存在，未覆盖",
                    }
                )
                continue
            _write(path, _render_entry(item))
            written.append(item["path"])
        entries, _load_errors, examples = load_entries(root, include_examples=True)
        _index_payload(root, entries, examples, True)

    return {
        "ok": not conflicts,
        "kind": "recall_harvest",
        "spec": spec_id,
        "mode": "write" if write else "preview",
        "counts": {
            "convention": sum(
                1 for item in candidates if item["type"] == "convention"
            ),
            "pitfall": sum(
                1 for item in candidates if item["type"] == "pitfall"
            ),
        },
        "candidates": candidates,
        "written": written,
        "skipped": skipped,
        "conflicts": conflicts,
        "instruction": (
            "默认只输出候选；确认后加 --write 落盘。"
            if not write
            else "已按 id 幂等落盘；已存在条目不会覆盖。"
        ),
    }


def recall_errors(root: Path) -> list[str]:
    return list(check_recall(root).get("errors", []))
