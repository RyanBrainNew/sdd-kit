"""Multi-repo M-01 support: ``repos.yaml`` schema and checks.

This module deliberately contains no SDD stage or Gate rules.  It only reads
the repository registry and validates the six M-01 rules.  Python's standard
library is enough; ``repos.yaml`` uses a small YAML subset that is parsed here
so projects do not need PyYAML.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Iterable, Optional

try:  # script mode: python sdd/scripts/sdd.py ...
    from sdd_ext import CODE_EXTENSIONS
except ImportError:  # pragma: no cover - package import fallback
    from .sdd_ext import CODE_EXTENSIONS


REPOS_FILENAME = "repos.yaml"
DEFAULT_FEAT_MAP = "docs/specs/FEAT-MAP.md"
DEFAULT_CHANGE_SET_PREFIX = "CS"
DEFAULT_CHANGE_SET_TRAILER = "Change-Set:"
EIGHT_TWO_ENUM_NOTE = "8.2 豁免枚举待原文确认"

RULE_ORDER = (
    "reference-registered",
    "governance-clean",
    "contracts-not-copied",
    "prd-single-source",
    "feat-map-exists",
    "id-prefix",
)

RULE_TITLES = {
    "reference-registered": "引用已登记",
    "governance-clean": "治理仓干净",
    "contracts-not-copied": "契约不复制",
    "prd-single-source": "PRD 单源",
    "feat-map-exists": "FEAT 映射存在",
    "id-prefix": "编号前缀",
    "change-set": "Change-Set",
}

SKIP_SCAN_DIRS = {
    ".git",
    ".sdd",
    ".hg",
    ".svn",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "target",
}


class ReposError(ValueError):
    """Raised when ``repos.yaml`` cannot be read or parsed."""


# ---------------------------------------------------------------------------
# Minimal YAML subset
# ---------------------------------------------------------------------------


def _strip_comment(value: str) -> str:
    quote: Optional[str] = None
    escaped = False
    for index, char in enumerate(value):
        if quote:
            if quote == '"' and escaped:
                escaped = False
            elif quote == '"' and char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in "\"'":
            quote = char
        elif char == "#" and (index == 0 or value[index - 1].isspace()):
            return value[:index].rstrip()
    return value.rstrip()


def _split_key(content: str) -> tuple[str, str]:
    quote: Optional[str] = None
    escaped = False
    for index, char in enumerate(content):
        if quote:
            if quote == '"' and escaped:
                escaped = False
            elif quote == '"' and char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in "\"'":
            quote = char
        elif char == ":":
            return content[:index].strip(), content[index + 1 :].strip()
    raise ReposError(f"缺少冒号：{content}")


def _looks_like_mapping(content: str) -> bool:
    if ":" not in content:
        return False
    try:
        key, _ = _split_key(content)
    except ReposError:
        return False
    return bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", key))


def _split_flow(content: str) -> list[str]:
    items: list[str] = []
    buffer: list[str] = []
    quote: Optional[str] = None
    escaped = False
    depth = 0
    for char in content:
        if quote:
            buffer.append(char)
            if quote == '"' and escaped:
                escaped = False
            elif quote == '"' and char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in "\"'":
            quote = char
            buffer.append(char)
        elif char in "[{":
            depth += 1
            buffer.append(char)
        elif char in "]}":
            depth = max(0, depth - 1)
            buffer.append(char)
        elif char == "," and depth == 0:
            item = "".join(buffer).strip()
            if item:
                items.append(item)
            buffer = []
        else:
            buffer.append(char)
    item = "".join(buffer).strip()
    if item:
        items.append(item)
    return items


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        try:
            return str(json.loads(value))
        except json.JSONDecodeError:
            return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == "'" and value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _parse_scalar(value: str) -> Any:
    raw = value.strip()
    if raw == "" or raw.lower() in {"null", "~"}:
        return None
    if raw.lower() in {"true", "false"}:
        return raw.lower() == "true"
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    if raw.startswith("[") and raw.endswith("]"):
        return [_parse_scalar(item) for item in _split_flow(raw[1:-1])]
    if raw.startswith("{") and raw.endswith("}"):
        result: dict[str, Any] = {}
        for item in _split_flow(raw[1:-1]):
            key, nested = _split_key(item)
            result[str(_parse_scalar(key))] = _parse_scalar(nested)
        return result
    return _unquote(raw)


def _parse_block(
    lines: list[tuple[int, str]], index: int, indent: int
) -> tuple[Any, int]:
    if lines[index][1].startswith("-"):
        return _parse_sequence(lines, index, indent)
    return _parse_mapping(lines, index, indent)


def _parse_mapping(
    lines: list[tuple[int, str]], index: int, indent: int
) -> tuple[dict[str, Any], int]:
    result: dict[str, Any] = {}
    while index < len(lines):
        current_indent, content = lines[index]
        if current_indent < indent:
            break
        if current_indent > indent:
            raise ReposError(f"YAML 缩进不一致：{content}")
        if content.startswith("-"):
            break
        key, rest = _split_key(content)
        key = str(_parse_scalar(key))
        index += 1
        if rest:
            result[key] = _parse_scalar(rest)
            continue
        if index < len(lines) and lines[index][0] > indent:
            result[key], index = _parse_block(
                lines, index, lines[index][0]
            )
        else:
            result[key] = None
    return result, index


def _parse_sequence(
    lines: list[tuple[int, str]], index: int, indent: int
) -> tuple[list[Any], int]:
    result: list[Any] = []
    while index < len(lines):
        current_indent, content = lines[index]
        if current_indent < indent:
            break
        if current_indent != indent or not content.startswith("-"):
            break
        rest = content[1:].lstrip()
        index += 1
        if not rest:
            if index < len(lines) and lines[index][0] > indent:
                item, index = _parse_block(lines, index, lines[index][0])
            else:
                item = None
            result.append(item)
            continue
        if _looks_like_mapping(rest):
            item = {}
            key, value = _split_key(rest)
            key = str(_parse_scalar(key))
            if value:
                item[key] = _parse_scalar(value)
            elif index < len(lines) and lines[index][0] > indent:
                item[key], index = _parse_block(
                    lines, index, lines[index][0]
                )
            else:
                item[key] = None
            if index < len(lines) and lines[index][0] > indent:
                extra, index = _parse_mapping(
                    lines, index, lines[index][0]
                )
                item.update(extra)
            result.append(item)
        else:
            result.append(_parse_scalar(rest))
    return result, index


def parse_yaml(text: str) -> Any:
    """Parse the YAML subset used by ``repos.yaml``."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.startswith("\ufeff"):
        normalized = normalized[1:]
    lines: list[tuple[int, str]] = []
    for raw in normalized.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        content = _strip_comment(raw[indent:])
        if content:
            lines.append((indent, content))
    if not lines:
        return {}
    value, index = _parse_block(lines, 0, lines[0][0])
    if index != len(lines):
        raise ReposError(f"无法解析 YAML：{lines[index][1]}")
    return value


# ---------------------------------------------------------------------------
# Loading and schema validation
# ---------------------------------------------------------------------------


def repos_file(root: str | Path) -> Path:
    return Path(root).expanduser().resolve() / REPOS_FILENAME


def load_repos(root: str | Path) -> tuple[Optional[dict[str, Any]], list[str], str]:
    path = repos_file(root)
    if not path.is_file():
        return None, [], "missing"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, [f"repos.yaml 无法读取：{exc}"], "error"
    try:
        data = parse_yaml(text)
    except ReposError as exc:
        return None, [f"repos.yaml: {exc}"], "error"
    if not isinstance(data, dict):
        return None, ["repos.yaml 顶层必须是映射"], "error"
    return data, [], "ok"


def _change_set_config(data: dict[str, Any]) -> tuple[str, str]:
    raw = data.get("change_set")
    if not isinstance(raw, dict):
        return DEFAULT_CHANGE_SET_PREFIX, DEFAULT_CHANGE_SET_TRAILER
    prefix = str(raw.get("prefix") or DEFAULT_CHANGE_SET_PREFIX).strip()
    trailer = str(raw.get("trailer") or DEFAULT_CHANGE_SET_TRAILER).strip()
    return prefix or DEFAULT_CHANGE_SET_PREFIX, trailer or DEFAULT_CHANGE_SET_TRAILER


def validate_schema(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("version") != 1:
        errors.append("repos.yaml: version 必须为 1")
    for key in (
        "project",
        "source",
        "prd",
        "governance_repo",
        "repos",
        "feat_map",
        "change_set",
    ):
        if key not in data:
            errors.append(f"repos.yaml: 缺少字段 {key}")
    project = data.get("project")
    if not isinstance(project, str) or not project.strip():
        errors.append("repos.yaml: project 必须是非空字符串")
    source = data.get("source")
    if source not in {"workitem", "repo"}:
        errors.append("repos.yaml: source 只能是 workitem 或 repo")
    prd = data.get("prd")
    if not isinstance(prd, str) or not prd.strip():
        errors.append("repos.yaml: prd 必须是非空路径")
    elif source == "workitem" and Path(prd).name.lower() == "prd.md":
        errors.append("repos.yaml: source=workitem 时 prd 只能是索引，不能是 prd.md")
    elif source == "repo" and Path(prd).name.lower() != "prd.md":
        errors.append("repos.yaml: source=repo 时 prd 必须指向 prd.md")
    feat_map = data.get("feat_map")
    if not isinstance(feat_map, str) or not feat_map.strip():
        errors.append("repos.yaml: feat_map 必须是非空路径")
    change_set = data.get("change_set")
    if not isinstance(change_set, dict):
        errors.append("repos.yaml: change_set 必须是映射")
    else:
        if not str(change_set.get("prefix") or "").strip():
            errors.append("repos.yaml: change_set.prefix 不能为空")
        if not str(change_set.get("trailer") or "").strip():
            errors.append("repos.yaml: change_set.trailer 不能为空")
    repos = data.get("repos")
    if not isinstance(repos, list) or not repos:
        errors.append("repos.yaml: repos 必须是非空列表")
        repos = []
    ids: set[str] = set()
    governance_seen = False
    for position, item in enumerate(repos, 1):
        label = f"repos[{position}]"
        if not isinstance(item, dict):
            errors.append(f"repos.yaml: {label} 必须是映射")
            continue
        repo_id = str(item.get("id") or "").strip()
        if not repo_id:
            errors.append(f"repos.yaml: {label}.id 不能为空")
        elif not re.fullmatch(r"[A-Z][A-Z0-9-]*", repo_id):
            errors.append(f"repos.yaml: {label}.id 必须是大写字母/数字/连字符")
        elif repo_id in ids:
            errors.append(f"repos.yaml: 重复的 repo id：{repo_id}")
        ids.add(repo_id)
        role = str(item.get("role") or "").strip()
        if role not in {"governance", "business"}:
            errors.append(f"repos.yaml: {label}.role 只能是 governance 或 business")
        if role == "governance":
            governance_seen = True
        topology = str(item.get("topology") or "").strip()
        if role == "governance" and not topology:
            errors.append(f"repos.yaml: {label}.topology 不能为空")
        elif topology and topology not in {"single", "monorepo", "multi-repo"}:
            errors.append(
                f"repos.yaml: {label}.topology 只能是 single、monorepo 或 multi-repo"
            )
        path = item.get("path")
        if not isinstance(path, str) or not path.strip():
            errors.append(f"repos.yaml: {label}.path 不能为空")
        if "allow_business_code" in item and not isinstance(
            item.get("allow_business_code"), bool
        ):
            errors.append(f"repos.yaml: {label}.allow_business_code 必须是布尔值")
        owners = item.get("owners")
        if owners is not None and not isinstance(owners, list):
            errors.append(f"repos.yaml: {label}.owners 必须是列表")
        contracts = item.get("contracts")
        if contracts is not None and not isinstance(contracts, list):
            errors.append(f"repos.yaml: {label}.contracts 必须是列表")
        elif isinstance(contracts, list):
            for contract in contracts:
                if not isinstance(contract, str) or not contract.strip():
                    errors.append(
                        f"repos.yaml: {label}.contracts 只能包含非空路径"
                    )
        exempt = item.get("exempt")
        if exempt is not None:
            if not isinstance(exempt, dict):
                errors.append(f"repos.yaml: {label}.exempt 必须是映射或 null")
            else:
                reason = str(exempt.get("reason") or "").strip()
                if not reason:
                    errors.append(
                        f"repos.yaml: {label}.exempt.reason 不能为空"
                        f"（{EIGHT_TWO_ENUM_NOTE}）"
                    )
                for field in ("approved_by", "at", "acknowledgment"):
                    if field in exempt and not isinstance(exempt.get(field), str):
                        errors.append(
                            f"repos.yaml: {label}.exempt.{field} 必须是字符串"
                        )
    governance_id = str(data.get("governance_repo") or "").strip()
    if governance_id and governance_id not in ids:
        errors.append(
            f"repos.yaml: governance_repo={governance_id} 未在 repos 中登记"
        )
    if not governance_seen:
        errors.append("repos.yaml: 至少需要一个 role=governance 的仓")
    return errors


# ---------------------------------------------------------------------------
# Context helpers
# ---------------------------------------------------------------------------


def _repo_entries(
    root: Path, data: dict[str, Any]
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for raw in data.get("repos") or []:
        if not isinstance(raw, dict):
            continue
        path_value = str(raw.get("path") or ".")
        path = Path(path_value)
        if not path.is_absolute():
            path = root / path
        entry = dict(raw)
        entry["id"] = str(raw.get("id") or "").strip()
        entry["_root"] = path.resolve()
        entry["_path"] = path_value
        entries.append(entry)
    return entries


def _registered_ids(entries: Iterable[dict[str, Any]]) -> set[str]:
    return {str(entry.get("id") or "") for entry in entries if entry.get("id")}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _relative(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _spec_roots(
    root: Path, entries: list[dict[str, Any]]
) -> list[Path]:
    candidates = [root / "docs" / "specs"]
    for entry in entries:
        raw = str(entry.get("specs_root") or "docs/specs")
        path = Path(raw)
        if not path.is_absolute():
            path = entry["_root"] / path
        candidates.append(path)
    seen: set[str] = set()
    result: list[Path] = []
    for candidate in candidates:
        key = str(candidate.resolve())
        if key in seen:
            continue
        seen.add(key)
        result.append(candidate)
    return result


def _spec_files(
    root: Path, entries: list[dict[str, Any]]
) -> list[Path]:
    files: list[Path] = []
    seen: set[str] = set()
    for base in _spec_roots(root, entries):
        if not base.is_dir():
            continue
        for item in sorted(base.glob("*/spec.md")):
            key = str(item.resolve())
            if key in seen:
                continue
            seen.add(key)
            files.append(item)
    return files


SPEC_TOKEN = r"SPEC-[A-Z][A-Z0-9-]*-\d{3}"
FEAT_TOKEN = r"FEAT-[A-Z][A-Z0-9-]*-\d{3}"
SPEC_RE = re.compile(rf"\b({SPEC_TOKEN})\b")
FEAT_RE = re.compile(rf"\b({FEAT_TOKEN})\b")


def _metadata_value(text: str, *names: str) -> str:
    for name in names:
        pattern = re.compile(
            rf"(?im)^\s*\|\s*{re.escape(name)}\s*\|\s*(.+?)\s*\|\s*$"
        )
        match = pattern.search(text)
        if match:
            return match.group(1).strip()
        pattern = re.compile(
            rf"(?im)^\s*[-*]?\s*{re.escape(name)}\s*[:：]\s*(.+?)\s*$"
        )
        match = pattern.search(text)
        if match:
            return match.group(1).strip()
    return ""


def _spec_repo_refs(text: str) -> list[str]:
    values: list[str] = []
    patterns = (
        re.compile(r"(?im)^\s*\|\s*repos?\s*\|\s*(.+?)\s*\|\s*$"),
        re.compile(r"(?im)^\s*[-*]?\s*repos?\s*[:：]\s*(.+?)\s*$"),
    )
    for pattern in patterns:
        for match in pattern.finditer(text):
            values.append(match.group(1))
    refs: list[str] = []
    for value in values:
        cleaned = value.strip().strip("`")
        if cleaned.startswith("[") and cleaned.endswith("]"):
            cleaned = cleaned[1:-1]
        for item in re.split(r"[,，、;；\s]+", cleaned):
            ref = item.strip().strip("`").strip()
            if ref and ref not in {"-", "—", "null", "None"} and ref not in refs:
                refs.append(ref)
    return refs


def _spec_id(path: Path) -> str:
    name = path.parent.name
    if re.fullmatch(SPEC_TOKEN, name):
        return name
    text = _read(path)
    declared = _metadata_value(text, "Spec ID", "SpecID", "Spec Id")
    match = SPEC_RE.search(declared)
    return match.group(1) if match else ""


def _feature_rows(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    columns: Optional[dict[str, int]] = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        lower = [cell.lower() for cell in cells]
        if columns is None:
            header: dict[str, int] = {}
            for index, cell in enumerate(lower):
                if cell in {"feat", "feat id", "feature"}:
                    header["feat"] = index
                elif cell in {"repo", "repos", "repository"}:
                    header["repo"] = index
                elif cell in {"spec", "specs", "spec id"}:
                    header["spec"] = index
            if {"feat", "repo", "spec"}.issubset(header):
                columns = header
            continue
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
            continue
        feat = cells[columns["feat"]] if columns["feat"] < len(cells) else ""
        if not re.fullmatch(FEAT_TOKEN, feat):
            continue
        rows.append(
            {
                "feat": feat,
                "repo": cells[columns["repo"]]
                if columns["repo"] < len(cells)
                else "",
                "spec": cells[columns["spec"]]
                if columns["spec"] < len(cells)
                else "",
            }
        )
    return rows


def _split_cell(value: str) -> list[str]:
    return [
        item.strip()
        for item in re.split(
            r"[,，、;；\s]+|<br\s*/?>", value, flags=re.IGNORECASE
        )
        if item.strip()
    ]


def _is_within(path: Path, base: Path) -> bool:
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------


def _rule_reference_registered(
    root: Path, data: dict[str, Any], entries: list[dict[str, Any]]
) -> list[str]:
    ids = _registered_ids(entries)
    errors: list[str] = []
    for spec in _spec_files(root, entries):
        text = _read(spec)
        for ref in _spec_repo_refs(text):
            if ref not in ids:
                errors.append(
                    f"引用已登记：{_relative(spec, root)} 的 repos 字段引用了"
                    f"未登记 id {ref}"
                )
    return errors


def _rule_governance_clean(
    root: Path, data: dict[str, Any], entries: list[dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    for entry in entries:
        if str(entry.get("role") or "") != "governance":
            continue
        if entry.get("allow_business_code") is not False:
            continue
        base = entry["_root"]
        if not base.is_dir():
            errors.append(
                f"治理仓干净：{entry['id']} 的路径不存在：{entry['_path']}"
            )
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(base)
            if relative.parts and relative.parts[0] in {"sdd", "docs"}:
                continue
            if any(part in SKIP_SCAN_DIRS for part in relative.parts[:-1]):
                continue
            if path.suffix.lower() in CODE_EXTENSIONS:
                errors.append(
                    f"治理仓干净：{entry['id']} 在 "
                    f"{relative.as_posix()} 发现源码文件"
                )
    return errors


def _rule_contracts_not_copied(
    root: Path, data: dict[str, Any], entries: list[dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    governance_id = str(data.get("governance_repo") or "")
    governance = next(
        (entry for entry in entries if entry["id"] == governance_id), None
    )
    for entry in entries:
        for raw in entry.get("contracts") or []:
            if not isinstance(raw, str) or not raw.strip():
                continue
            value = raw.strip()
            path = Path(value)
            if not path.is_absolute():
                path = entry["_root"] / path
            if path.is_symlink():
                continue
            if not path.exists():
                if _is_within(path, entry["_root"]):
                    errors.append(
                        f"契约不复制：{entry['id']} 的仓内契约不存在：{value}"
                    )
                continue
            if not _is_within(path, entry["_root"]):
                continue
            if entry["id"] == governance_id:
                continue
            sources: list[Path] = []
            if governance is not None:
                sources.append(
                    governance["_root"] / value
                    if not Path(value).is_absolute()
                    else Path(value)
                )
            sources.append(
                root / value if not Path(value).is_absolute() else Path(value)
            )
            source = next((item for item in sources if item.is_file()), None)
            if source is not None and _sha256(source) == _sha256(path):
                continue
            location = _relative(path, entry["_root"])
            target = _relative(source, root) if source else "治理仓源文件"
            errors.append(
                f"契约不复制：{entry['id']} 的 {location} 是复制副本，"
                f"与 {target} 内容哈希不一致"
            )
    return errors


def _prd_files(base: Path) -> list[Path]:
    if not base.is_dir():
        return []
    files: list[Path] = []
    for relative in ("prd.md", "docs/prd.md"):
        path = base / relative
        if path.is_file():
            files.append(path)
    return files


def _rule_prd_single_source(
    root: Path, data: dict[str, Any], entries: list[dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    source = str(data.get("source") or "")
    governance_id = str(data.get("governance_repo") or "")
    governance = next(
        (entry for entry in entries if entry["id"] == governance_id), None
    )
    if source == "workitem":
        for entry in entries:
            for path in _prd_files(entry["_root"]):
                errors.append(
                    f"PRD 单源：source=workitem 时 {entry['id']} 不得包含"
                    f" PRD 正文 {_relative(path, entry['_root'])}"
                )
        return errors
    if source == "repo":
        if governance is None:
            errors.append("PRD 单源：governance_repo 未登记，无法定位 PRD 权威源")
            return errors
        prd_rel = str(data.get("prd") or "prd.md")
        candidate = governance["_root"] / prd_rel
        if not candidate.is_file() and (governance["_root"] / "prd.md").is_file():
            candidate = governance["_root"] / "prd.md"
        if not candidate.is_file():
            errors.append(
                f"PRD 单源：source=repo 时治理仓 {governance['id']} 缺少"
                f" PRD 正文 {prd_rel}"
            )
        for entry in entries:
            if entry["id"] == governance_id:
                continue
            for path in _prd_files(entry["_root"]):
                errors.append(
                    f"PRD 单源：source=repo 时只有治理仓可有 PRD 正文，"
                    f"{entry['id']} 发现 {_relative(path, entry['_root'])}"
                )
    return errors


def _rule_feat_map_exists(
    root: Path, data: dict[str, Any], entries: list[dict[str, Any]]
) -> list[str]:
    ids = _registered_ids(entries)
    path = root / str(data.get("feat_map") or DEFAULT_FEAT_MAP)
    if not path.is_file():
        errors = [f"FEAT 映射存在：缺少 feat_map 文件 {path.relative_to(root).as_posix()}"]
        return errors
    errors: list[str] = []
    for row in _feature_rows(_read(path)):
        repos = _split_cell(row["repo"])
        specs = _split_cell(row["spec"])
        if not repos or not specs:
            errors.append(
                f"FEAT 映射存在：{row['feat']} 必须同时指向 repo 和 Spec"
            )
            continue
        for repo in repos:
            if repo not in ids:
                errors.append(
                    f"FEAT 映射存在：{row['feat']} 指向未登记 repo {repo}"
                )
        for spec in specs:
            if not SPEC_RE.search(spec):
                errors.append(
                    f"FEAT 映射存在：{row['feat']} 指向的 Spec 编号不合法：{spec}"
                )
    return errors


def _prefix_ok(identifier: str, ids: set[str]) -> bool:
    match = re.fullmatch(r"(?:SPEC|FEAT)-(.+)-(\d{3})", identifier)
    if not match:
        return False
    prefix = match.group(1)
    return any(
        prefix == repo_id
        or prefix.startswith(repo_id + "-")
        or repo_id.startswith(prefix + "-")
        for repo_id in ids
    )


def _cs_prefix_ok(identifier: str, prefix: str, ids: set[str]) -> bool:
    if not identifier.startswith(prefix + "-"):
        return False
    rest = identifier[len(prefix) + 1 :]
    if re.fullmatch(r"\d{4}-\d+", rest):
        return True
    match = re.fullmatch(r"(.+)-(\d{4})-(\d+)", rest)
    return bool(match and match.group(1) in ids)


def _rule_id_prefix(
    root: Path,
    data: dict[str, Any],
    entries: list[dict[str, Any]],
    batch: dict[str, Any],
) -> list[str]:
    ids = _registered_ids(entries)
    errors: list[str] = []
    seen: set[str] = set()
    for spec in _spec_files(root, entries):
        spec_id = _spec_id(spec)
        if spec_id and spec_id not in seen:
            seen.add(spec_id)
            if not _prefix_ok(spec_id, ids):
                errors.append(
                    f"编号前缀：Spec {spec_id} 不以任何已登记 repo id 为前缀"
                )
        text = _read(spec)
        for feat in set(FEAT_RE.findall(text)):
            if feat in seen:
                continue
            seen.add(feat)
            if not _prefix_ok(feat, ids):
                errors.append(
                    f"编号前缀：FEAT {feat} 不以任何已登记 repo id 为前缀"
                )
    feat_path = root / str(data.get("feat_map") or DEFAULT_FEAT_MAP)
    if feat_path.is_file():
        for row in _feature_rows(_read(feat_path)):
            if row["feat"] not in seen:
                seen.add(row["feat"])
                if not _prefix_ok(row["feat"], ids):
                    errors.append(
                        f"编号前缀：FEAT {row['feat']} 不以任何已登记 repo id 为前缀"
                    )
    prefix, _ = _change_set_config(data)
    for identifier in batch.get("trailers") or []:
        if not _cs_prefix_ok(identifier, prefix, ids):
            errors.append(
                f"编号前缀：Change-Set {identifier} 必须以 {prefix}- 开头，"
                "且可选的仓段必须是已登记 repo id"
            )
    return errors


# ---------------------------------------------------------------------------
# git / Change-Set
# ---------------------------------------------------------------------------


def _git(root: Path, *args: str) -> tuple[int, str]:
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return 1, ""
    output = (completed.stdout or "").strip()
    if completed.returncode != 0:
        output = (completed.stderr or output).strip()
    return completed.returncode, output


def _git_root(root: Path) -> Optional[Path]:
    code, output = _git(root, "rev-parse", "--show-toplevel")
    if code != 0 or not output:
        return None
    return Path(output).resolve()


def _merge_base(root: Path) -> str:
    for ref in ("origin/main", "main", "master"):
        code, output = _git(root, "merge-base", "HEAD", ref)
        if code == 0 and output:
            return output.splitlines()[0].strip()
    return ""


def _commit_body(root: Path, sha: str) -> str:
    code, output = _git(root, "show", "-s", "--format=%B", sha)
    return output if code == 0 else ""


def _commit_paths(root: Path, sha: str) -> list[str]:
    code, output = _git(
        root, "show", "--name-only", "--format=", sha
    )
    if code != 0:
        return []
    return [
        line.strip().replace("\\", "/")
        for line in output.splitlines()
        if line.strip()
    ]


def _repo_for_path(
    path: str,
    root: Path,
    entries: list[dict[str, Any]],
) -> Optional[str]:
    normalized = path.replace("\\", "/").lstrip("./")
    matches: list[tuple[int, str]] = []
    for entry in entries:
        base = entry["_root"]
        if not _is_within(base, root):
            continue
        relative = _relative(base, root).replace("\\", "/")
        if relative in {"", "."}:
            matches.append((0, entry["id"]))
        elif normalized == relative or normalized.startswith(relative + "/"):
            matches.append((len(relative), entry["id"]))
    if not matches:
        return None
    matches.sort(key=lambda item: item[0], reverse=True)
    return matches[0][1]


def _trailer_ids(text: str, trailer: str) -> list[str]:
    pattern = re.compile(
        rf"(?im)^{re.escape(trailer)}\s*(\S+)\s*$"
    )
    return [match.group(1).strip() for match in pattern.finditer(text)]


def _validate_trailer(
    identifier: str, prefix: str, ids: set[str]
) -> list[str]:
    if not identifier:
        return ["Change-Set：trailer 不能为空"]
    if not _cs_prefix_ok(identifier, prefix, ids):
        return [
            f"Change-Set：{identifier} 不符合 {prefix}-<yyyy>-<seq>，"
            "且可选仓段必须是已登记 repo id"
        ]
    return []


def _changed_repos(
    paths: Iterable[str],
    root: Path,
    entries: list[dict[str, Any]],
) -> list[str]:
    repos: list[str] = []
    for path in paths:
        repo = _repo_for_path(path, root, entries)
        if repo and repo not in repos:
            repos.append(repo)
    return repos


def _staged_paths(root: Path) -> list[str]:
    code, output = _git(
        root, "diff", "--cached", "--name-only", "--diff-filter=ACMRD"
    )
    if code != 0:
        return []
    return [
        line.strip().replace("\\", "/")
        for line in output.splitlines()
        if line.strip()
    ]


def batch_change_set_info(
    root: str | Path, data: dict[str, Any]
) -> dict[str, Any]:
    base_root = Path(root).expanduser().resolve()
    git_root = _git_root(base_root)
    if git_root is None:
        return {"skipped": True, "errors": [], "trailers": [], "commits": []}
    merge_base = _merge_base(git_root)
    if not merge_base:
        return {"skipped": True, "errors": [], "trailers": [], "commits": []}
    code, output = _git(git_root, "rev-list", f"{merge_base}..HEAD")
    if code != 0:
        return {"skipped": True, "errors": [], "trailers": [], "commits": []}
    shas = [line.strip() for line in output.splitlines() if line.strip()]
    if not shas:
        return {"skipped": True, "errors": [], "trailers": [], "commits": []}
    entries = _repo_entries(git_root, data)
    ids = _registered_ids(entries)
    prefix, trailer = _change_set_config(data)
    errors: list[str] = []
    trailers: list[str] = []
    commits: list[dict[str, Any]] = []
    touched_any: list[str] = []
    for sha in shas:
        body = _commit_body(git_root, sha)
        found = _trailer_ids(body, trailer)
        repos = _changed_repos(_commit_paths(git_root, sha), git_root, entries)
        for repo in repos:
            if repo not in touched_any:
                touched_any.append(repo)
        for identifier in found:
            if identifier not in trailers:
                trailers.append(identifier)
            errors.extend(_validate_trailer(identifier, prefix, ids))
        if len(found) > 1:
            errors.append(
                f"Change-Set：{sha[:7]} 包含多个 trailer：{', '.join(found)}"
            )
        if len(repos) > 1 and not found:
            errors.append(
                f"Change-Set：{sha[:7]} 同时修改了多个已登记仓"
                f"（{', '.join(repos)}），必须带 {trailer} {prefix}-<yyyy>-<seq>"
            )
        commits.append(
            {"sha": sha, "repos": repos, "trailers": found}
        )
    if len(touched_any) > 1 and not trailers:
        errors.append(
            "Change-Set：本批次跨 "
            f"{', '.join(touched_any)}，但没有任何 commit 带 "
            f"{trailer} {prefix}-<yyyy>-<seq>"
        )
    with_trailer = [item for item in commits if item["trailers"]]
    if with_trailer:
        for item in commits:
            if (
                item["trailers"]
                and item["trailers"][0] != with_trailer[0]["trailers"][0]
            ):
                errors.append(
                    f"Change-Set：{item['sha'][:7]} 的 "
                    f"{item['trailers'][0]} 与批次 "
                    f"{with_trailer[0]['trailers'][0]} 不一致"
                )
    return {
        "skipped": False,
        "errors": list(dict.fromkeys(errors)),
        "trailers": trailers,
        "repos": touched_any,
        "commits": commits,
        "merge_base": merge_base,
    }


def commit_message_errors(
    root: str | Path,
    text: str,
    changed_paths: Optional[Iterable[str]] = None,
) -> list[str]:
    base_root = Path(root).expanduser().resolve()
    data, errors, status = load_repos(base_root)
    if status != "ok" or data is None:
        return errors
    git_root = _git_root(base_root) or base_root
    entries = _repo_entries(git_root, data)
    ids = _registered_ids(entries)
    prefix, trailer = _change_set_config(data)
    paths = list(changed_paths) if changed_paths is not None else _staged_paths(git_root)
    repos = _changed_repos(paths, git_root, entries)
    found = _trailer_ids(text, trailer)
    errors = []
    for identifier in found:
        errors.extend(_validate_trailer(identifier, prefix, ids))
    if len(found) > 1:
        errors.append(
            f"Change-Set：commit message 包含多个 trailer：{', '.join(found)}"
        )
    if len(repos) > 1 and not found:
        errors.append(
            "Change-Set：本次提交同时修改了多个已登记仓"
            f"（{', '.join(repos)}），必须带 {trailer} {prefix}-<yyyy>-<seq>"
        )
    if found:
        batch = batch_change_set_info(git_root, data)
        existing = batch.get("trailers") or []
        if existing and found[0] not in existing:
            errors.append(
                f"Change-Set：{found[0]} 与当前批次 "
                f"{', '.join(existing)} 不一致"
            )
    return list(dict.fromkeys(errors))


def report_change_set_errors(root: str | Path) -> list[str]:
    base_root = Path(root).expanduser().resolve()
    data, errors, status = load_repos(base_root)
    if status != "ok" or data is None:
        return errors
    git_root = _git_root(base_root)
    if git_root is None:
        return []
    entries = _repo_entries(git_root, data)
    ids = _registered_ids(entries)
    prefix, trailer = _change_set_config(data)
    merge_base = _merge_base(git_root)
    paths: list[str] = []
    if merge_base:
        code, output = _git(
            git_root, "diff", "--name-only", f"{merge_base}..HEAD"
        )
        if code == 0:
            paths.extend(line.strip() for line in output.splitlines() if line.strip())
    paths.extend(_staged_paths(git_root))
    repos = _changed_repos(paths, git_root, entries)
    batch = batch_change_set_info(git_root, data)
    found = batch.get("trailers") or []
    errors = list(batch.get("errors") or [])
    if len(repos) > 1 and not found:
        errors.append(
            "Change-Set：本次交付跨 "
            f"{', '.join(repos)}，但 commit 中没有 "
            f"{trailer} {prefix}-<yyyy>-<seq>"
        )
    for identifier in found:
        errors.extend(_validate_trailer(identifier, prefix, ids))
    return list(dict.fromkeys(errors))


# ---------------------------------------------------------------------------
# Public payload
# ---------------------------------------------------------------------------


def check_repos(root: str | Path) -> dict[str, Any]:
    base = Path(root).expanduser().resolve()
    data, load_errors, status = load_repos(base)
    if status == "missing":
        results = [
            {
                "rule": rule,
                "title": RULE_TITLES[rule],
                "ok": True,
                "skipped": True,
                "errors": [],
            }
            for rule in RULE_ORDER
        ]
        results.append(
            {
                "rule": "change-set",
                "title": RULE_TITLES["change-set"],
                "ok": True,
                "skipped": True,
                "errors": [],
            }
        )
        return {
            "ok": True,
            "kind": "repos_check",
            "schema_version": 1,
            "path": None,
            "skipped": True,
            "reason": "single-repo project has no repos.yaml; M-01 is not applicable",
            "errors": [],
            "results": results,
            "change_set": {"skipped": True, "trailers": [], "repos": []},
        }
    if data is None:
        return {
            "ok": False,
            "kind": "repos_check",
            "schema_version": 1,
            "path": str(repos_file(base)),
            "skipped": False,
            "errors": load_errors,
            "results": [
                {
                    "rule": "schema",
                    "title": "schema",
                    "ok": False,
                    "errors": load_errors,
                }
            ],
            "change_set": {"skipped": True, "trailers": [], "repos": []},
        }

    entries = _repo_entries(base, data)
    schema_errors = validate_schema(data)
    batch = batch_change_set_info(base, data)
    results: list[dict[str, Any]] = []
    errors = list(schema_errors)
    if schema_errors:
        results.append(
            {
                "rule": "schema",
                "title": "schema",
                "ok": False,
                "errors": schema_errors,
            }
        )
    runners = {
        "reference-registered": lambda: _rule_reference_registered(
            base, data, entries
        ),
        "governance-clean": lambda: _rule_governance_clean(
            base, data, entries
        ),
        "contracts-not-copied": lambda: _rule_contracts_not_copied(
            base, data, entries
        ),
        "prd-single-source": lambda: _rule_prd_single_source(
            base, data, entries
        ),
        "feat-map-exists": lambda: _rule_feat_map_exists(
            base, data, entries
        ),
        "id-prefix": lambda: _rule_id_prefix(base, data, entries, batch),
    }
    for rule in RULE_ORDER:
        try:
            rule_errors = runners[rule]()
        except Exception as exc:  # keep one broken rule from hiding others
            rule_errors = [f"{RULE_TITLES[rule]}：执行失败：{exc}"]
        results.append(
            {
                "rule": rule,
                "title": RULE_TITLES[rule],
                "ok": not rule_errors,
                "skipped": False,
                "errors": rule_errors,
            }
        )
        errors.extend(rule_errors)
    change_errors = list(batch.get("errors") or [])
    results.append(
        {
            "rule": "change-set",
            "title": RULE_TITLES["change-set"],
            "ok": not change_errors,
            "skipped": bool(batch.get("skipped")),
            "errors": change_errors,
        }
    )
    errors.extend(change_errors)
    unique_errors = list(dict.fromkeys(errors))
    return {
        "ok": not unique_errors,
        "kind": "repos_check",
        "schema_version": 1,
        "path": repos_file(base).relative_to(base).as_posix(),
        "skipped": False,
        "errors": unique_errors,
        "results": results,
        "change_set": {
            "skipped": bool(batch.get("skipped")),
            "trailers": batch.get("trailers") or [],
            "repos": batch.get("repos") or [],
            "commits": batch.get("commits") or [],
        },
    }


def default_repos_yaml(
    project: str,
    *,
    source: str = "workitem",
    prd: str = "docs/prd-index.md",
) -> str:
    return f"""version: 1
project: "{project}"
source: {source}
prd: {prd}
governance_repo: ORDER-GOV

repos:
  - id: ORDER-GOV
    role: governance
    topology: multi-repo
    path: .
    owners: ["@owner"]
    allow_business_code: false

  - id: ORDER-API
    role: business
    topology: multi-repo
    path: ../order-api
    specs_root: docs/specs
    contracts: []
    exempt: null

  - id: ORDER-LEGACY
    role: business
    topology: multi-repo
    path: ../order-legacy
    specs_root: docs/specs
    contracts: []
    exempt:
      reason: "8.2 条件：模块独立演进且合入权自治（{EIGHT_TWO_ENUM_NOTE}）"
      approved_by: "@architect"
      at: "2026-12-01"
      acknowledgment: "架构师/技术负责人知悉留痕"

feat_map: {DEFAULT_FEAT_MAP}
change_set:
  prefix: {DEFAULT_CHANGE_SET_PREFIX}
  trailer: "{DEFAULT_CHANGE_SET_TRAILER}"
"""


def default_feat_map() -> str:
    return (
        "# FEAT Map\n\n"
        "> 常驻工件：每个 FEAT 至少指向一个已登记 repo 与一个 Spec；"
        "FEAT 编号使用已登记 repo id 作为前缀。\n\n"
        "| FEAT | Repo | Spec |\n"
        "| --- | --- | --- |\n"
    )
