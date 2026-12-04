#!/usr/bin/env python3
"""Resolve the installed SDD CLI without letting a repository shadow it.

``python -m sdd`` puts the current working directory first on ``sys.path``.
That is useful for the sdd-kit self-bootstrap path, but it also means a target
repository's older ``sdd/`` package can silently hide the installed kit.

Installed entry points execute this file directly instead of using ``-m``.
Running a file by path does not add the working directory to ``sys.path``; the
launcher also removes any working-directory entries explicitly and imports the
CLI from the kit that owns this file.

This module owns entry resolution only. The workflow state machine remains in
``sdd/scripts/sdd.py``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


LOCAL_FLAG = "--local"
KIT_FLAG = "--kit"
GLOBAL_VALUE_OPTIONS = ("--root", "--session-key")


def package_root() -> Path:
    """Return the kit root that owns this launcher."""

    return Path(__file__).resolve().parents[1]


def read_version(path: Path) -> str | None:
    """Read a VERSION file, returning ``None`` when it is absent or invalid."""

    try:
        value = path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None
    return value or None


def local_core_version(root: str | Path) -> str | None:
    """Return ``<root>/sdd/VERSION`` when the repository has a local core."""

    return read_version(Path(root).expanduser() / "sdd" / "VERSION")


def format_version_warning(
    installed_version: str,
    repository_version: str,
    root: str | Path,
) -> str:
    """Build the single-line stderr warning for version drift."""

    return (
        f"[sdd] warning: running installed sdd {installed_version}, but "
        f"repository sdd/VERSION is {repository_version} at "
        f"{Path(root).expanduser()}; ignoring the repository core. "
        "Upgrade with `sdd init --force` (see #69)."
    )


def split_launcher_flags(argv: list[str]) -> tuple[list[str], bool, bool]:
    """Remove launcher-only flags from the front of ``argv``.

    Launcher flags must appear before the subcommand so argument values such
    as ``--evidence "--local"`` are never mistaken for switches.
    """

    rest: list[str] = []
    use_local = False
    use_kit = False
    index = 0
    while index < len(argv):
        argument = argv[index]
        if argument == LOCAL_FLAG:
            use_local = True
            index += 1
            continue
        if argument == KIT_FLAG:
            use_kit = True
            index += 1
            continue
        if argument in GLOBAL_VALUE_OPTIONS:
            rest.append(argument)
            if index + 1 < len(argv):
                rest.append(argv[index + 1])
                index += 2
            else:
                index += 1
            continue
        if any(
            argument.startswith(option + "=")
            for option in GLOBAL_VALUE_OPTIONS
        ):
            rest.append(argument)
            index += 1
            continue
        rest.extend(argv[index:])
        break
    return rest, use_local, use_kit


def _option_value(argv: list[str], option: str) -> str | None:
    for index, argument in enumerate(argv):
        if argument == option and index + 1 < len(argv):
            return argv[index + 1]
        if argument.startswith(option + "="):
            return argument.split("=", 1)[1]
    return None


def target_root(argv: list[str], cwd: str | Path | None = None) -> Path:
    """Find the repository whose core version should be compared."""

    base = Path(cwd).expanduser().resolve() if cwd else Path.cwd().resolve()
    value = _option_value(argv, "--target") or _option_value(argv, "--root")
    if not value:
        return base
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base / path
    return path.resolve()


def _same_path(value: str, expected: Path) -> bool:
    try:
        return Path(value).expanduser().resolve() == expected
    except OSError:
        return False


def prepare_import_path(kit_root: Path, cwd: Path) -> None:
    """Remove CWD shadows from ``sys.path`` and put the kit root first."""

    cleaned: list[str] = []
    for entry in sys.path:
        if entry == "":
            if cwd == kit_root:
                cleaned.append(entry)
            continue
        if _same_path(entry, cwd) and cwd != kit_root:
            continue
        if _same_path(entry, kit_root):
            continue
        cleaned.append(entry)
    cleaned.insert(0, str(kit_root))
    sys.path[:] = cleaned


def run_repository_core(argv: list[str], root: Path) -> int:
    """Explicitly run ``python -m sdd`` from the repository core."""

    if not (root / "sdd" / "__main__.py").is_file():
        print(
            f"[sdd] no repository core found: "
            f"{root / 'sdd' / '__main__.py'}",
            file=sys.stderr,
        )
        return 2
    env = os.environ.copy()
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        str(root) + (os.pathsep + existing if existing else "")
    )
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "sdd", *argv],
            cwd=str(root),
            env=env,
        )
    except OSError as exc:
        print(f"[sdd] cannot start repository core: {exc}", file=sys.stderr)
        return 2
    return completed.returncode


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    args, use_local, use_kit = split_launcher_flags(raw)
    if use_local and use_kit:
        print(
            f"[sdd] {LOCAL_FLAG} and {KIT_FLAG} cannot be used together",
            file=sys.stderr,
        )
        return 2

    cwd = Path.cwd().resolve()
    root = target_root(args, cwd)
    if use_local:
        return run_repository_core(args, root)

    kit_root = package_root()
    prepare_import_path(kit_root, cwd)
    installed = read_version(kit_root / "sdd" / "VERSION")
    repository = local_core_version(root)
    if installed and repository and installed != repository:
        print(
            format_version_warning(installed, repository, root),
            file=sys.stderr,
        )

    try:
        from sdd.cli import main as cli_main
    except ImportError as exc:
        print(
            f"[sdd] cannot load installed core from {kit_root}: {exc}",
            file=sys.stderr,
        )
        return 2
    return cli_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
