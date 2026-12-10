from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .agents import sync_agents, verify_agents
from .bootstrap import (
    add_init_arguments,
    add_upgrade_arguments,
    run_init,
    run_upgrade,
)
from .core import (
    SddCommandError,
    Workspace,
    verify_core,
    write_manifest,
)
from .dashboard import run_dashboard
from .doctor import run_doctor
from .explorer import render_markdown, run_explorer, write_report
from .scripts import sdd as engine
from .scripts import repos as multi_repo
from .view import render_view


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _print_human(payload: dict[str, Any]) -> None:
    if payload.get("kind") == "init":
        if payload.get("ok"):
            print(
                f"[sdd] init {payload.get('mode')}: {payload.get('target')} "
                f"(project {payload.get('project')})"
            )
            for action in payload.get("actions", []):
                suffix = ""
                if action.get("files"):
                    suffix = f" ({action['files']} files)"
                print(
                    f"[sdd] {action.get('action')}: "
                    f"{action.get('path')}{suffix}"
                )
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
        for error in payload.get("errors", []):
            print(f"[sdd] {error}", file=sys.stderr)
        return
    if payload.get("kind") == "upgrade":
        if payload.get("ok"):
            if payload.get("latest"):
                print(
                    f"[sdd] upgrade {payload.get('target')}: "
                    f"already at {payload.get('to_version')}"
                )
            else:
                print(
                    f"[sdd] upgraded {payload.get('target')}: "
                    f"{payload.get('from_version')} -> "
                    f"{payload.get('to_version')}"
                )
            for action in payload.get("actions", []):
                print(
                    f"[sdd] {action.get('action')}: "
                    f"{action.get('path')}"
                )
            for item in payload.get("notices", []):
                print(f"[sdd] {item}")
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
        for error in payload.get("errors", []):
            print(f"[sdd] {error}", file=sys.stderr)
        return
    if payload.get("kind") == "doctor":
        for item in payload.get("checks", []):
            status = item.get("status", "error")
            print(
                f"[sdd] {status.upper():7} {item.get('title')}: "
                f"{item.get('message')}"
            )
            if status != "ok":
                print(f"        fix: {item.get('fix')}")
        print(f"[sdd] {payload.get('summary', '')}")
        return
    if payload.get("kind") == "check":
        stage = payload.get("stage") or "auto"
        results = payload.get("specs")
        if results is None:
            if payload.get("ok"):
                print(f"[sdd] check passed (stage={stage})")
            else:
                print(f"[sdd] check failed (stage={stage})")
                for error in payload.get("errors", []):
                    print(f"- {error}")
        else:
            if payload.get("skipped") and not results:
                print("[sdd] no specs found; skip artifact check")
            for item in results:
                item_stage = item.get("stage", stage)
                if item.get("ok"):
                    print(
                        f"[sdd] {item.get('spec')} check passed "
                        f"(stage={item_stage})"
                    )
                else:
                    print(
                        f"[sdd] {item.get('spec')} check failed "
                        f"(stage={item_stage})"
                    )
                    for error in item.get("errors", []):
                        print(f"- {error}")
                for warning in item.get("warnings", []):
                    print(f"[sdd] warning: {warning}")
            if payload.get("ok"):
                print(f"[sdd] check passed (stage={stage})")
            else:
                print(f"[sdd] check failed (stage={stage})")
        repos = payload.get("repos") or {}
        if repos and not repos.get("skipped"):
            if repos.get("ok"):
                print("[sdd] repos check passed")
            else:
                print("[sdd] repos check failed")
                for error in repos.get("errors", []):
                    print(f"- {error}")
        return
    if payload.get("kind") == "recall_check":
        if payload.get("skipped"):
            print(
                "[sdd] recall check skipped: "
                "sdd/context/conventions|pitfalls 不存在"
            )
        elif payload.get("ok"):
            print(
                f"[sdd] recall check passed: {payload.get('entries', 0)} entr(ies)"
            )
        else:
            print("[sdd] recall check failed", file=sys.stderr)
            for error in payload.get("errors", []):
                print(f"- {error}", file=sys.stderr)
        for item in payload.get("stale", []):
            print(
                f"  stale {item.get('id')}: {item.get('source')} "
                f"(verified {item.get('verified_at')}, "
                f"changed {item.get('source_changed_at')})"
            )
        return
    if payload.get("kind") == "recall_harvest":
        counts = payload.get("counts", {})
        print(
            f"[sdd] recall harvest {payload.get('spec')} "
            f"({payload.get('mode')}): "
            f"{counts.get('convention', 0)} convention, "
            f"{counts.get('pitfall', 0)} pitfall"
        )
        for item in payload.get("candidates", []):
            marker = "exists" if item.get("exists") else "new"
            print(
                f"- {item.get('id')}  {item.get('type')}  [{marker}]  "
                f"{item.get('title')}"
            )
        if payload.get("written"):
            print("[sdd] wrote: " + ", ".join(payload["written"]))
        if payload.get("skipped"):
            print("[sdd] kept existing: " + ", ".join(payload["skipped"]))
        for conflict in payload.get("conflicts", []):
            print(
                f"[sdd] conflict: {conflict.get('path')} "
                f"({conflict.get('message')})"
            )
        if payload.get("mode") == "preview":
            print("[sdd] preview only; add --write to persist candidates")
        return
    if payload.get("kind") == "recall_list":
        counts = payload.get("counts", {})
        print(
            f"[sdd] recall list: {counts.get('convention', 0)} convention, "
            f"{counts.get('pitfall', 0)} pitfall"
        )
        for item in payload.get("entries", []):
            print(
                f"- {item.get('id')}  {item.get('type')}  "
                f"[{item.get('status')}]  {item.get('source')}  "
                f"{', '.join(item.get('scope') or [])}"
            )
        if payload.get("index", {}).get("written"):
            print(f"[sdd] wrote {payload['index'].get('path')}")
        for error in payload.get("errors", []):
            print(f"- {error}")
        return
    if payload.get("kind") == "repos_check":
        if payload.get("skipped"):
            print(
                "[sdd] repos check skipped: "
                "single-repo project has no repos.yaml"
            )
            return
        for item in payload.get("results", []):
            status = (
                "SKIP"
                if item.get("skipped")
                else ("PASS" if item.get("ok") else "FAIL")
            )
            print(f"[sdd] {status} {item.get('title', item.get('rule'))}")
            for error in item.get("errors", []):
                print(f"- {error}")
        print(
            "[sdd] repos check "
            + ("passed" if payload.get("ok") else "failed")
        )
        return
    if payload.get("repos") is not None and payload.get("ok") is False:
        repos_payload = payload.get("repos") or {}
        if repos_payload.get("ok") is False:
            for error in repos_payload.get("errors", []):
                print(f"[sdd] repos: {error}", file=sys.stderr)
    if payload.get("ok") is False:
        for error in payload.get("errors", []):
            if isinstance(error, dict):
                print(
                    f"[sdd] {error.get('path', '$')}: {error.get('message', '')}",
                    file=sys.stderr,
                )
            else:
                print(f"[sdd] {error}", file=sys.stderr)
        return
    if payload.get("gate") in {"approve_spec", "confirm_delivery"}:
        spec = payload.get("spec") or "-"
        if payload.get("code"):
            print(f"[sdd] {spec} {payload['gate']} 一次性口令")
            if payload.get("artifact"):
                print(f"  工件：{payload['artifact']}")
            if payload.get("digest"):
                print(f"  摘要：{payload['digest']}")
            if payload.get("expires_at"):
                print(f"  有效期至：{payload['expires_at']}")
            if payload.get("instruction"):
                print(payload["instruction"])
            return
        if payload.get("state") in {"SPEC_READY", "MERGED"}:
            print(f"[sdd] {spec} {payload['gate']} confirmed -> {payload['state']}")
            return
    if payload.get("skipped"):
        print("[sdd] no specs found; skip artifact check")
        return
    if payload.get("kind") == "board":
        specs = payload.get("specs", [])
        if not specs:
            print("[sdd] no specs found")
            return
        if payload.get("current_spec"):
            print(f"[sdd] current session: {payload['current_spec']}")
        for item in specs:
            counts = item.get("task_counts", {})
            next_action = item.get("next", {})
            marker = "*" if item.get("current") else " "
            print(
                f"{marker} {item.get('spec')}  [{item.get('state')}]  "
                f"flow={(item.get('workflow') or {}).get('name', '-')}  "
                f"next={next_action.get('action')}  "
                f"tasks={counts.get('done', 0)}/{counts.get('total', 0)} done"
            )
            for task in item.get("tasks", []):
                print(
                    f"  {task.get('id')}  [{task.get('status')}]  "
                    f"{task.get('description', '')}"
                )
            if not item.get("tasks"):
                print("  (no tasks yet)")
        return
    if payload.get("kind") == "events":
        for event in payload.get("events", []):
            print(
                f"{event.get('seq')}  {event.get('at')}  "
                f"{event.get('event')}  "
                f"{event.get('from_state')} -> {event.get('to_state')}  "
                f"{event.get('evidence', '')}"
            )
        return
    if payload.get("kind") == "view":
        print(f"[sdd] view written: {payload.get('out')}")
        print(f"[sdd] bytes: {payload.get('bytes')}")
        return
    if payload.get("kind") == "dashboard":
        print(payload.get("terminal", ""))
        return
    if payload.get("kind") == "inbox":
        items = payload.get("items", [])
        if not items:
            print("[sdd] no human actions waiting")
            return
        for item in items:
            print(
                f"{item.get('spec')}  [{item.get('state')}]  "
                f"{item.get('action')}  priority={item.get('priority')}  "
                f"{item.get('reason')}"
            )
            if item.get("command"):
                print(f"  {item['command']}")
        return
    if payload.get("kind") == "metrics":
        for item in payload.get("specs", []):
            lead = item.get("lead_time_hours")
            print(
                f"{item.get('spec')}  [{item.get('state')}]  "
                f"lead_time={lead if lead is not None else 'running'}h  "
                f"reworks={item.get('reworks', 0)}  "
                f"human={item.get('human_interventions', 0)}  "
                f"gate_failures={item.get('gate_failures', 0)}"
            )
        aggregate = payload.get("aggregate", {})
        print(
            f"[sdd] specs={aggregate.get('specs', 0)}  "
            f"median_lead_time={aggregate.get('median_lead_time_hours')}h  "
            f"median_reworks={aggregate.get('median_reworks', 0)}"
        )
        quality = payload.get("quality", {})
        print(
            f"[sdd] waiver_rate={quality.get('waiver_rate', 0)}  "
            f"gate_first_pass_rate={quality.get('gate_first_pass_rate')}  "
            f"escaped_defects={quality.get('escaped_defects', 0)}  "
            f"reopen_rate={quality.get('reopen_rate', 0)}  "
            f"audit_valid={payload.get('audit', {}).get('valid')}"
        )
        return
    if payload.get("kind") == "rewind":
        print(
            f"[sdd] {payload.get('spec')} rewind "
            f"{payload.get('from')} -> {payload.get('to')}"
        )
        print(
            f"[sdd] archived={len(payload.get('archived', []))}  "
            f"invalidated={','.join(payload.get('invalidated_gates', []))}"
        )
        if payload.get("reopened_tasks"):
            print(f"[sdd] reopened={','.join(payload['reopened_tasks'])}")
        return
    if payload.get("kind") == "waiver":
        print(
            f"[sdd] {payload.get('spec')} waiver "
            f"{payload.get('check')} on {payload.get('gate')} "
            f"until {payload.get('expires_at')}"
        )
        return
    if payload.get("kind") == "manifest":
        print(
            f"[sdd] wrote sdd/manifest.json "
            f"(version {payload.get('version')}, {len(payload.get('files', {}))} files)"
        )
        return
    if payload.get("kind") == "index":
        print(f"[sdd] {payload.get('spec')} index synced: {payload.get('message')}")
        return
    if payload.get("kind") == "change":
        print(
            f"[sdd] {payload.get('spec')} change "
            f"{payload.get('change_id')} status={payload.get('status')}"
        )
        return
    if payload.get("kind") == "impact":
        print(f"[sdd] {payload.get('spec')} impact")
        print(
            "  FEAT=" + (", ".join(payload.get("feat_ids") or []) or "-")
            + "  FR=" + (", ".join(payload.get("fr_ids") or []) or "-")
            + "  AC=" + str(len(payload.get("ac_ids") or []))
        )
        print(
            "  approval_required="
            + str(payload.get("approval_required")).lower()
        )
        if payload.get("missing"):
            print("  missing=" + "; ".join(payload["missing"]))
        return
    if payload.get("kind") == "reapprove":
        print(
            f"[sdd] {payload.get('spec')} reapproved; "
            f"changes={', '.join(payload.get('approved_change_ids') or []) or '-'}"
        )
        return
    if payload.get("kind") == "trace":
        entry = payload.get("entry") or {}
        print(
            f"[sdd] trace {entry.get('type')}={entry.get('value')} "
            f"ok={str(payload.get('ok')).lower()}"
        )
        for item in payload.get("chain", []):
            print(f"  {item.get('link')}: {item.get('value')}")
        for item in payload.get("missing", []):
            print(f"  missing {item.get('link')}: {item.get('detail')}")
        return
    if payload.get("kind") == "verify":
        output = str(payload.get("stdout") or "").strip()
        if output:
            print(output)
        return
    if payload.get("kind") == "sync_agent":
        if payload.get("changed"):
            print("[sdd] updated the SDD managed block in AGENTS.md")
        else:
            print("[sdd] AGENTS.md managed block already up to date")
        return
    if payload.get("kind") == "workflow_validate":
        if payload.get("ok"):
            print(
                f"[sdd] {payload.get('name')}@{payload.get('version')} "
                f"digest={payload.get('digest')}"
            )
        return
    if payload.get("kind") in {"verify_core", "verify_agent"}:
        if payload.get("ok"):
            print(f"[sdd] {payload['kind']} passed")
        else:
            for error in payload.get("errors", []):
                print(f"[sdd] {error}", file=sys.stderr)
        return
    if payload.get("kind") == "workflow_validate":
        if payload.get("ok"):
            print(
                f"[sdd] workflow {payload.get('name')}@"
                f"{payload.get('version')} is valid"
            )
        else:
            for error in payload.get("errors", []):
                print(f"[sdd] {error}", file=sys.stderr)
        return
    if payload.get("kind") == "waiver":
        waiver = payload.get("waiver", {})
        print(
            f"[sdd] {payload.get('spec')} waiver {waiver.get('id')} "
            f"created for {waiver.get('check_id')} until "
            f"{waiver.get('expires_at')}"
        )
        return
    spec = payload.get("spec") or payload.get("spec_id") or "-"
    state = payload.get("state") or payload.get("next", {}).get("state") or "-"
    action = payload.get("next", {}).get("action") or payload.get("action") or "-"
    print(f"Spec:   {spec}")
    print(f"State:  {state}")
    print(f"Next:   {action}")
    if payload.get("step_id"):
        print(f"Step:   {payload['step_id']}")
    if payload.get("kind"):
        print(f"Kind:   {payload['kind']}")
    if payload.get("decision_required"):
        print(f"Question: {payload.get('question', '')}")
    if payload.get("next", {}).get("task"):
        print(f"Task:   {payload['next']['task']}")
    checkpoint = payload.get("human_checkpoint", {})
    if checkpoint.get("required"):
        print(f"Human:  {checkpoint.get('type')} -> {checkpoint.get('command')}")


def _workspace(args: argparse.Namespace) -> Workspace:
    root = args.root or Path.cwd()
    return Workspace(root, session_key=args.session_key)


ENVELOPE_COMMANDS = {"approve", "submit-task", "complete", "resume", "start"}


def _apply_envelope(
    args: argparse.Namespace,
    workspace: Workspace | None,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Keep the machine-readable envelope stable across commands and failures."""
    if getattr(args, "command", None) not in ENVELOPE_COMMANDS:
        return payload
    next_action = payload.get("next")
    if not isinstance(next_action, dict):
        next_action = {}
    spec = payload.get("spec") or payload.get("spec_id") or getattr(args, "spec", None)
    if not spec and workspace is not None:
        try:
            spec = workspace._resolve_current_spec()
        except (SddCommandError, ValueError, OSError):
            spec = None
    if not next_action and spec and workspace is not None:
        try:
            next_action = workspace._agent_next(str(spec))
        except (SddCommandError, ValueError, OSError):
            next_action = {}
    state = payload.get("state") or next_action.get("state")
    if not state and spec and workspace is not None:
        try:
            state = workspace.status(str(spec)).get("state", {}).get("state")
        except (SddCommandError, ValueError, OSError):
            state = None
    result = dict(payload)
    result["ok"] = bool(payload.get("ok", True))
    result["spec"] = str(spec) if spec else None
    result["state"] = str(state) if state else None
    result["errors"] = list(payload.get("errors") or [])
    result["next"] = next_action
    return result


def _emit(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    if getattr(args, "json", False):
        _print_json(
            {
                key: value
                for key, value in payload.items()
                if key != "terminal"
            }
        )
    else:
        _print_human(payload)
        command = payload.get("git_add_command")
        if command:
            print("[sdd] 以下 SDD 证据尚未暂存，请执行：")
            print(f"[sdd]   {command}")


def _read_content(args: argparse.Namespace) -> str:
    if args.file and args.content:
        raise ValueError("use either --file or --content, not both")
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    if args.content is not None:
        return args.content
    raise ValueError("submit requires --file or --content")


def _require_human(args: argparse.Namespace) -> None:
    if not getattr(args, "human", False):
        raise ValueError("this command is human-only; add --human to confirm")


def _workflow_error_path(message: str) -> str:
    match = re.search(
        r"的 (\$[^\s]+|[A-Za-z0-9_]+(?:\[[0-9]+\])?(?:\.[A-Za-z0-9_]+)*) ",
        message,
    )
    return match.group(1) if match else "$"


def _workflow_validate(file_name: str) -> dict[str, Any]:
    path = Path(file_name)
    if not path.is_file():
        return {
            "ok": False,
            "kind": "workflow_validate",
            "errors": [
                {"path": str(path), "message": f"文件不存在：{file_name}"}
            ],
        }
    try:
        preset = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "ok": False,
            "kind": "workflow_validate",
            "errors": [
                {"path": str(path), "message": f"JSON 解析失败：{exc}"}
            ],
        }
    source = path.name
    errors = engine.validate_workflow_preset(preset, source)
    if isinstance(preset, dict) and str(preset.get("name") or "") != path.stem:
        errors.append(
            f"{source} 的 name 必须与文件名一致（期望 {path.stem}）"
        )
    payload: dict[str, Any] = {
        "ok": not errors,
        "kind": "workflow_validate",
        "name": preset.get("name") if isinstance(preset, dict) else None,
        "version": preset.get("version") if isinstance(preset, dict) else None,
        "schema": preset.get("schema") if isinstance(preset, dict) else None,
    }
    if isinstance(preset, dict):
        payload["digest"] = engine.workflow_digest(preset)
    if errors:
        payload["errors"] = [
            {
                "path": _workflow_error_path(message),
                "message": message,
            }
            for message in errors
        ]
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sdd",
        description="CLI-first SDD workflow. MCP is optional.",
    )
    parser.add_argument("--root", help="repository root; default: current directory")
    parser.add_argument(
        "--session-key",
        help="stable session identifier; otherwise detect from host environment",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="install or repair the SDD workspace")
    add_init_arguments(p)
    p.set_defaults(func=run_init)

    p = sub.add_parser(
        "upgrade", help="upgrade an existing SDD workspace to this version"
    )
    add_upgrade_arguments(p)
    p.set_defaults(func=run_upgrade)

    p = sub.add_parser("resume", help="resume the current session-bound work")
    p.add_argument("--spec", help="explicitly select a Spec")
    p.add_argument("--max-chars", type=int, default=12000)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.session(a.spec, a.max_chars))

    p = sub.add_parser("start-work", help="start or resume one work item")
    p.add_argument("--work-item", required=True)
    p.add_argument("--issue-url")
    p.add_argument("--title")
    p.add_argument("--description")
    p.add_argument("--domain", default="REQ")
    p.add_argument(
        "--workflow",
        default=None,
        help=(
            "workflow preset: l2-standard|l2-hotfix|l2-strict|l2-refactor; "
            "default: sdd/config.json workflow"
        ),
    )
    p.add_argument("--risk", default="low", choices=["low", "medium", "high"])
    p.add_argument("--risk-label", action="append", default=[])
    p.add_argument(
        "--product-type",
        default="传统产品",
        choices=["传统产品", "AI辅助·L2", "AI增强·L3", "AI原生·L4"],
    )
    p.add_argument(
        "--full",
        action="store_true",
        help="return the full work order, including context files",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.start_work(
            a.work_item,
            issue_url=a.issue_url,
            title=a.title,
            description=a.description,
            domain=a.domain,
            risk=a.risk,
            risk_labels=a.risk_label,
            product_type=a.product_type,
            workflow=a.workflow,
            full=a.full,
        )
    )

    p = sub.add_parser("submit", help="submit the current stage artifact")
    p.add_argument(
        "--artifact",
        required=True,
        choices=[
            "spec.md",
            "design.md",
            "tasks.md",
            "verification.md",
            "context.md",
            "unknowns.md",
        ],
    )
    p.add_argument("--file")
    p.add_argument("--content")
    p.add_argument("--spec")
    p.add_argument("--no-run-commands", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.submit_artifact(
            a.spec or w._resolve_current_spec(),
            a.artifact,
            _read_content(a),
            run_commands=not a.no_run_commands,
        )
    )

    p = sub.add_parser("submit-task", help="start and complete one implementation task")
    p.add_argument("--task", required=True)
    p.add_argument("--evidence", required=True)
    p.add_argument("--commit")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.submit_task(
            a.spec or w._resolve_current_spec(),
            a.task,
            a.evidence,
            a.commit,
        )
    )

    p = sub.add_parser("start", help="mark one implementation task In Progress")
    p.add_argument("--task", required=True)
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.start(
            a.spec or w._resolve_current_spec(),
            a.task,
        )
    )

    p = sub.add_parser("current", help="show the session pointer")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.current())

    p = sub.add_parser("status", help="show current state")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.status(a.spec or w._resolve_current_spec()))

    p = sub.add_parser("next", help="show the exact next action")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w._agent_next(a.spec or w._resolve_current_spec()))

    p = sub.add_parser("board", help="show specs and task statuses")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.board())

    p = sub.add_parser("inbox", help="show work waiting for a human")
    p.add_argument("--stale-days", type=int)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.inbox(a.stale_days))

    p = sub.add_parser("metrics", help="show lead time, rework and gate metrics")
    p.add_argument("--since", help="ISO date/datetime; default: all history")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.metrics(a.since))

    p = sub.add_parser("events", help="show the append-only audit events")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.events(a.spec))

    p = sub.add_parser("view", help="render a read-only single-file HTML view")
    p.add_argument("--spec", required=True)
    p.add_argument("--out", help="output HTML path; default .sdd/runtime/view/<spec>.html")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: render_view(w.root, a.spec, a.out))

    p = sub.add_parser("dashboard", help="show the read-only cross-Spec dashboard")
    p.add_argument("--json", action="store_true")
    p.add_argument("--html", action="store_true")
    p.add_argument("--out", help="HTML path under .sdd/runtime/")
    p.add_argument("--open", dest="open_browser", action="store_true")
    p.add_argument("--since", help="ISO date/datetime passed to metrics")
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--no-detail", action="store_true")
    p.set_defaults(
        func=lambda a, w: run_dashboard(
            w.root,
            since=a.since,
            json_output=a.json,
            html_output=a.html,
            out=a.out,
            open_browser=a.open_browser,
            no_color=a.no_color,
            no_detail=a.no_detail,
        )
    )

    p = sub.add_parser(
        "explorer",
        aliases=["explore"],
        help="read-only scan one or more repositories",
    )
    explorer_source = p.add_mutually_exclusive_group()
    explorer_source.add_argument(
        "--repo",
        action="append",
        default=[],
        metavar="PATH",
        help="repository path; repeat for multiple repositories",
    )
    explorer_source.add_argument(
        "--workspace",
        metavar="FILE",
        help="JSON workspace manifest with explicit repository ids",
    )
    p.add_argument("--depth", type=int, help="maximum path depth; 1 is root files")
    p.add_argument(
        "--max-files",
        type=int,
        default=20000,
        help="maximum files to inspect; default: 20000",
    )
    p.add_argument(
        "--max-file-bytes",
        type=int,
        default=262144,
        help="maximum bytes read from one file; default: 262144",
    )
    p.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="GLOB",
        help="only include matching repository-relative paths; repeatable",
    )
    p.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="exclude matching repository-relative paths; repeatable",
    )
    p.add_argument(
        "--deep",
        action="store_true",
        help="also read bounded entry, config and contract files",
    )
    p.add_argument(
        "--out",
        metavar="PATH",
        help="write a Markdown or .json report; default: no file",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(_explorer=True)

    p = sub.add_parser("check", help="validate artifacts")
    p.add_argument("--spec")
    p.add_argument("--all", action="store_true")
    p.add_argument(
        "--stage",
        default="auto",
        choices=["auto", "spec", "design", "tasks", "verify", "ci"],
    )
    p.add_argument("--check-git", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.check(
            a.spec,
            stage=a.stage,
            check_git=a.check_git,
            all_specs=a.all,
        )
    )

    p = sub.add_parser("repos", help="validate multi-repo repos.yaml (M-01)")
    repos_sub = p.add_subparsers(dest="repos_command", required=True)
    c = repos_sub.add_parser(
        "check", help="validate the six M-01 rules and Change-Set"
    )
    c.add_argument("--json", action="store_true")
    p.set_defaults(_repos=True, func=lambda a, w: multi_repo.check_repos(w.root))

    p = sub.add_parser("index", help="sync FEAT mapping rows into docs/prd-index.md")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.index(a.spec or w._resolve_current_spec())
    )

    p = sub.add_parser("verify", help="run test commands and record evidence")
    p.add_argument("--spec")
    p.add_argument("--command", dest="commands", action="append", default=[])
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: _verify_payload(
            w,
            a.spec or w._resolve_current_spec(),
            a.commands or [],
        )
    )

    p = sub.add_parser("approve", help="human approval: DRAFT -> SPEC_READY")
    p.add_argument("--spec")
    p.add_argument("--evidence")
    p.add_argument("--approver", help="approver identity, default: git config user")
    p.add_argument("--human", action="store_true")
    p.add_argument(
        "--request",
        action="store_true",
        help="issue a one-time confirmation code for chat approval",
    )
    p.add_argument(
        "--confirm",
        default=None,
        help="redeem a one-time confirmation code issued by --request",
    )
    p.add_argument(
        "--ttl",
        default=None,
        help="confirmation code lifetime, e.g. 30m, 2h, 90s (default 30m)",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.approve(
            a.spec,
            a.evidence,
            a.approver,
            human=a.human,
            request=a.request,
            confirm=a.confirm,
            ttl=a.ttl,
        )
    )

    p = sub.add_parser(
        "reapprove",
        help="human-only re-approval after the approved Spec changes",
    )
    p.add_argument("--spec")
    p.add_argument("--reason", required=True)
    p.add_argument("--evidence", required=True)
    p.add_argument("--approver")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.reapprove(
            a.spec,
            a.reason,
            a.evidence,
            approver=a.approver,
            human=a.human,
        )
    )

    p = sub.add_parser(
        "impact",
        help="read-only FEAT/FR/AC/Task/test/code impact view",
    )
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.impact(a.spec or w._resolve_current_spec())
    )

    p = sub.add_parser(
        "change",
        help="record a change-set before code changes",
    )
    p.add_argument("--spec")
    p.add_argument("--reason", required=True)
    p.add_argument("--docs-only", action="store_true")
    p.add_argument("--risk", choices=["low", "medium", "high"])
    p.add_argument("--rollback")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.change(
            a.spec or w._resolve_current_spec(),
            a.reason,
            docs_only=a.docs_only,
            risk=a.risk,
            rollback=a.rollback,
        )
    )

    p = sub.add_parser(
        "trace",
        help="read-only trace by test, AC or commit",
    )
    trace_group = p.add_mutually_exclusive_group(required=True)
    trace_group.add_argument("--test")
    trace_group.add_argument("--ac")
    trace_group.add_argument("--commit")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.trace(
            "test" if a.test else "ac" if a.ac else "commit",
            a.test or a.ac or a.commit,
        )
    )

    p = sub.add_parser("waive", help="human-only Gate check waiver")
    p.add_argument("--spec")
    p.add_argument("--check", required=True)
    p.add_argument("--scope", required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--expires-at", "--expires", dest="expires_at", required=True)
    p.add_argument("--evidence", required=True)
    p.add_argument("--approver")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.waive(
            a.spec or w._resolve_current_spec(),
            a.check,
            a.scope,
            a.reason,
            a.expires_at,
            a.evidence,
            approver=a.approver,
            human=a.human,
        )
    )

    p = sub.add_parser("merge", help="human merge: PR_READY -> MERGED")
    p.add_argument("--spec")
    p.add_argument("--evidence")
    p.add_argument("--approver", help="approver identity, default: git config user")
    p.add_argument("--human", action="store_true")
    p.add_argument(
        "--request",
        action="store_true",
        help="issue a one-time confirmation code for chat delivery approval",
    )
    p.add_argument(
        "--confirm",
        default=None,
        help="redeem a one-time confirmation code issued by --request",
    )
    p.add_argument(
        "--ttl",
        default=None,
        help="confirmation code lifetime, e.g. 30m, 2h, 90s (default 30m)",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.merge(
            a.spec,
            a.evidence,
            a.approver,
            human=a.human,
            request=a.request,
            confirm=a.confirm,
            ttl=a.ttl,
        )
    )

    p = sub.add_parser(
        "recall",
        help="harvest and validate sdd/context knowledge",
    )
    recall_sub = p.add_subparsers(dest="recall_command", required=True)

    h = recall_sub.add_parser(
        "harvest", help="extract candidate entries from Spec evidence"
    )
    h.add_argument("--spec", required=True)
    h.add_argument(
        "--write",
        action="store_true",
        help="persist new candidates; existing ids are never overwritten",
    )
    h.add_argument("--json", action="store_true")
    h.set_defaults(
        func=lambda a, w: w.recall_harvest(a.spec, write=a.write)
    )

    c = recall_sub.add_parser(
        "check", help="validate schema, sources, stale entries and index.md"
    )
    c.add_argument(
        "--write-index",
        action="store_true",
        help="regenerate sdd/context/index.md before comparing",
    )
    c.add_argument("--json", action="store_true")
    c.set_defaults(
        func=lambda a, w: w.recall_check(write_index=a.write_index)
    )

    l = recall_sub.add_parser("list", help="list context knowledge entries")
    l.add_argument(
        "--write-index",
        action="store_true",
        help="regenerate sdd/context/index.md",
    )
    l.add_argument("--json", action="store_true")
    l.set_defaults(
        func=lambda a, w: w.recall_list(write_index=a.write_index)
    )

    p = sub.add_parser("unblock", help="resume after a human answer")
    p.add_argument("--spec")
    p.add_argument("--evidence", default="")
    p.add_argument("--approver", help="approver identity, default: git config user")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: (
            _require_human(a),
            w.unblock(a.spec, a.evidence, a.approver),
        )[1]
    )

    p = sub.add_parser("rewind", help="human rewind to an earlier SDD stage")
    p.add_argument("--spec")
    p.add_argument("--to", required=True, help="target stage, e.g. VERIFYING")
    p.add_argument("--reason", required=True)
    p.add_argument("--approver", help="approver identity, default: git config user")
    p.add_argument("--force", action="store_true")
    p.add_argument("--reopen-task")
    p.add_argument("--reset-tasks", action="store_true")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: (
            _require_human(a),
            w.rewind(
                a.spec or w._resolve_current_spec(),
                a.to,
                a.reason,
                approver=a.approver,
                force=a.force,
                reopen_task=a.reopen_task,
                reset_tasks=a.reset_tasks,
            ),
        )[1]
    )

    p = sub.add_parser(
        "upgrade-workflow",
        help="human upgrade to a fixed workflow preset version",
    )
    p.add_argument("--spec")
    p.add_argument("--to", required=True, help="target preset, e.g. l2-standard@2")
    p.add_argument("--reason", required=True)
    p.add_argument("--approver", help="approver identity, default: git config user")
    p.add_argument("--allow-downgrade", action="store_true")
    p.add_argument("--design-change")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: (
            _require_human(a),
            w.upgrade_workflow(
                a.spec or w._resolve_current_spec(),
                a.to,
                a.reason,
                approver=a.approver,
                allow_downgrade=a.allow_downgrade,
                design_change=a.design_change,
            ),
        )[1]
    )

    p = sub.add_parser("complete", help="low-level completion compatibility")
    p.add_argument("--spec")
    p.add_argument("--task")
    p.add_argument("--evidence", required=True)
    p.add_argument("--commit")
    p.add_argument("--approver", help="approver identity for a manual gate")
    p.add_argument("--human", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.complete(
            a.spec or w._resolve_current_spec(),
            a.evidence,
            task=a.task,
            commit=a.commit,
            human=a.human,
            approver=a.approver,
        )
    )

    p = sub.add_parser("report", help="write PR_BODY.md")
    p.add_argument("--spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.report(a.spec or w._resolve_current_spec()))

    p = sub.add_parser("pr", help="record a PR URL")
    p.add_argument("--spec")
    p.add_argument("--url")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        func=lambda a, w: w.record_pr(
            a.spec or w._resolve_current_spec(), a.url
        )
    )

    p = sub.add_parser("context", help="read service cards, contracts and ADRs")
    p.add_argument("--spec")
    p.add_argument("--max-chars", type=int, default=40000)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: w.context(a.spec, a.max_chars))

    p = sub.add_parser("list-specs", help="list active specs")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: {"specs": w.list_specs()})

    p = sub.add_parser("sync-agent", help="merge the managed SDD block into AGENTS.md")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: sync_agents(w.root))

    p = sub.add_parser("verify-agent", help="verify the AGENTS.md managed block")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: _verify_agent_payload(w.root))

    p = sub.add_parser("manifest", help="write sdd/manifest.json")
    p.add_argument("--write", action="store_true", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: write_manifest(w.root))

    p = sub.add_parser("verify-core", help="verify protected core hashes")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=lambda a, w: _verify_core_payload(w.root))

    p = sub.add_parser("doctor", help="check whether SDD is fully installed")
    p.add_argument("--json", action="store_true")
    p.set_defaults(_doctor=True)

    p = sub.add_parser("workflow", help="validate declarative workflow profiles")
    workflow_sub = p.add_subparsers(dest="workflow_command", required=True)
    w = workflow_sub.add_parser("validate", help="validate a profile file")
    w.add_argument("--file", required=True)
    w.add_argument("--json", action="store_true")
    w.set_defaults(
        func=lambda a, w: w.validate_workflow(a.file)
    )

    return parser


def _verify_agent_payload(root: Path) -> dict[str, Any]:
    errors = verify_agents(root)
    return {"ok": not errors, "kind": "verify_agent", "errors": errors}


def _verify_core_payload(root: Path) -> dict[str, Any]:
    errors = verify_core(root)
    return {"ok": not errors, "kind": "verify_core", "errors": errors}


def _verify_payload(
    workspace: Workspace, spec: str, commands: list[str]
) -> dict[str, Any]:
    payload = workspace.verify(spec, commands)
    payload["ok"] = True
    payload["kind"] = "verify"
    return payload


def _run_explorer(args: argparse.Namespace) -> dict[str, Any]:
    payload = run_explorer(
        repos=args.repo,
        workspace=args.workspace,
        root=Path(args.root) if args.root else Path.cwd(),
        depth=args.depth,
        max_files=args.max_files,
        max_file_bytes=args.max_file_bytes,
        includes=args.include,
        excludes=args.exclude,
        deep=args.deep,
    )
    if args.out:
        out = Path(args.out).expanduser()
        report_format = write_report(payload, out)
        if args.json:
            _print_json(payload)
        else:
            summary = payload["summary"]
            print(
                f"[sdd] explorer scanned {summary['repos']} repo(s), "
                f"{summary['files']} file(s), "
                f"{summary['contracts']} contract(s), "
                f"{summary['risks']} risk(s)"
            )
            print(f"[sdd] explorer report written: {out} ({report_format})")
    elif args.json:
        _print_json(payload)
    else:
        print(render_markdown(payload), end="")
    return payload


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    args = build_parser().parse_args(argv)
    workspace: Workspace | None = None
    if args.command in ("init", "upgrade"):
        kind = args.command
        try:
            payload = run_init(args) if kind == "init" else run_upgrade(args)
        except (ValueError, OSError) as exc:
            payload = {
                "ok": False,
                "kind": kind,
                "mode": None,
                "target": str(Path(args.target).expanduser().resolve()),
                "project": None,
                "from_version": None,
                "to_version": None,
                "latest": False,
                "actions": [],
                "warnings": [],
                "notices": [],
                "preserved": [],
                "checks": [],
                "errors": [str(exc)],
                "dry_run": bool(args.dry_run),
                "next": None,
            }
        _emit(args, payload)
        return 0 if payload.get("ok") else 1
    try:
        if getattr(args, "_explorer", False):
            payload = _run_explorer(args)
            return 0 if payload.get("ok", True) else 1
        if getattr(args, "_repos", False):
            root = Path(args.root) if args.root else Path.cwd()
            payload = multi_repo.check_repos(root)
            _emit(args, payload)
            return 0 if payload.get("ok") else 1
        if getattr(args, "_doctor", False):
            payload = run_doctor(Path(args.root) if args.root else Path.cwd())
            _emit(args, payload)
            return 0 if payload.get("ok") else 1
        workspace = _workspace(args)
        payload = args.func(args, workspace)
        if payload is None:
            payload = {"ok": True}
        if not isinstance(payload, dict):
            payload = {"ok": True, "result": payload}
        payload = _apply_envelope(args, workspace, payload)
        if args.command in {"submit", "submit-task", "verify", "complete"}:
            spec = (
                payload.get("spec")
                or payload.get("spec_id")
                or getattr(args, "spec", None)
            )
            if not spec:
                try:
                    spec = workspace._resolve_current_spec()
                except ValueError:
                    spec = None
            if spec:
                paths = workspace.git_evidence_paths(str(spec))
                if paths:
                    payload["git_add"] = paths
                    payload["git_add_command"] = "git add " + " ".join(paths)
        _emit(args, payload)
        if payload.get("ok") is False:
            return 1
        return 0
    except (SddCommandError, ValueError, FileNotFoundError, OSError) as exc:
        payload = {"ok": False, "errors": [str(exc)]}
        if getattr(args, "_explorer", False):
            payload["kind"] = "explorer"
            payload["schema_version"] = 1
        payload = _apply_envelope(args, workspace, payload)
        if getattr(args, "json", False):
            _print_json(payload)
        else:
            print(f"[sdd] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
