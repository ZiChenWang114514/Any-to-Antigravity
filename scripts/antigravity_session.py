#!/usr/bin/env python3
"""Run, resume, and verify Google Antigravity CLI sessions from any harness."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any


SCHEMA_VERSION = 1
TARGET = "antigravity"
PROVIDER = "google-antigravity"
SMOKE_MODEL = "gemini-3.7-flash-high"


def executable() -> str:
    value = shutil.which("agy")
    if not value:
        raise RuntimeError("agy_not_found")
    return value


def run_text(
    command: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 60,
    stdin_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        input=stdin_text,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout,
        check=False,
    )


def envelope(
    command: str,
    *,
    ok: bool,
    workdir: str | None = None,
    session_id: str | None = None,
    requested_model: str | None = None,
    actual_model: str | None = None,
    result: Any = None,
    warnings: list[str] | None = None,
    error: Any = None,
    **extra: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "ok": ok,
        "target": TARGET,
        "command": command,
        "provider": PROVIDER,
        "workdir": workdir,
        "session_id": session_id,
        "requested_model": requested_model,
        "actual_model": actual_model,
        "result": result,
        "warnings": warnings or [],
        "error": error,
    }
    payload.update(extra)
    return payload


def parse_models(text: str) -> list[dict[str, str]]:
    models: list[dict[str, str]] = []
    for line in text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0] and not parts[0].startswith("Fetching"):
            models.append({"id": parts[0], "name": parts[1]})
    return models


def parse_stream(stdout: str) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    init: dict[str, Any] = {}
    result: dict[str, Any] = {}
    tool_steps: set[int] = set()
    for raw in stdout.splitlines():
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        events.append(event)
        if event.get("event") == "init" and isinstance(event.get("init"), dict):
            init = event["init"]
            init.setdefault("conversation_id", event.get("conversation_id"))
        elif event.get("event") == "result" and isinstance(event.get("result"), dict):
            result = event["result"]
        elif event.get("event") == "step_update" and isinstance(event.get("step_update"), dict):
            step = event["step_update"]
            if step.get("step_type") == "tool":
                tool_steps.add(int(step.get("step_index", len(tool_steps))))
    return {
        "events": events,
        "init": init,
        "result": result,
        "session_id": result.get("conversation_id") or init.get("conversation_id"),
        "actual_model": init.get("model"),
        "tool_call_count": len(tool_steps),
    }


def status_payload(args: argparse.Namespace) -> dict[str, Any]:
    exe = executable()
    version = run_text([exe, "--version"])
    help_result = run_text([exe, "--help"])
    help_text = help_result.stdout + "\n" + help_result.stderr
    model_result = run_text([exe, "models"], timeout=args.timeout)
    models = parse_models(model_result.stdout)
    model_ids = {item["id"] for item in models}
    required = [
        "--conversation",
        "--input-format",
        "--output-format",
        "--model",
        "--effort",
        "--mode",
        "--print-timeout",
    ]
    support = {flag: flag in help_text for flag in required}
    model_available = args.model in model_ids
    ok = bool(
        version.returncode == 0
        and model_result.returncode == 0
        and all(support.values())
        and model_available
    )
    return envelope(
        "status",
        ok=ok,
        requested_model=args.model,
        actual_model=args.model if model_available else None,
        result={
            "executable": exe,
            "version": version.stdout.strip(),
            "model_catalog_available": model_result.returncode == 0,
            "model_available": model_available,
            "models": models,
            "required_flag_support": support,
            "authentication": "verified_by_live_invocation_only",
        },
        error=None if ok else "antigravity_status_failed",
    )


def prompt_text(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8")
    return args.prompt


def agy_command(args: argparse.Namespace) -> list[str]:
    command = [
        executable(),
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
        "--model",
        args.model,
        "--effort",
        args.effort,
        "--mode",
        args.mode,
        "--print-timeout",
        f"{args.timeout}s",
    ]
    if args.command == "resume":
        command += ["--conversation", args.session_id]
    if args.agent:
        command += ["--agent", args.agent]
    if args.project:
        command += ["--project", args.project]
    if args.sandbox:
        command.append("--sandbox")
    if args.dangerously_skip_permissions:
        command.append("--dangerously-skip-permissions")
    return command


def execute_payload(args: argparse.Namespace) -> dict[str, Any]:
    workdir = Path(args.workdir).resolve()
    if not workdir.is_dir():
        return envelope(
            args.command,
            ok=False,
            workdir=str(workdir),
            session_id=getattr(args, "session_id", None),
            requested_model=args.model,
            error="directory_not_found",
        )
    message = {"event": "user", "message": {"content": prompt_text(args)}}
    try:
        process = run_text(
            agy_command(args),
            cwd=workdir,
            timeout=args.timeout + 30,
            stdin_text=json.dumps(message, ensure_ascii=False) + "\n",
        )
    except subprocess.TimeoutExpired as exc:
        return envelope(
            args.command,
            ok=False,
            workdir=str(workdir),
            session_id=getattr(args, "session_id", None),
            requested_model=args.model,
            warnings=[str(exc.stderr)] if exc.stderr else [],
            error="timeout",
        )
    parsed = parse_stream(process.stdout)
    result = parsed["result"]
    status = result.get("status")
    response = str(result.get("response") or "").strip()
    actual_model = parsed.get("actual_model")
    ok = bool(
        process.returncode == 0
        and status == "SUCCESS"
        and response
        and actual_model == args.model
    )
    warnings = [process.stderr.strip()] if process.stderr.strip() else []
    error = result.get("error")
    if not error and actual_model != args.model:
        error = "model_mismatch"
    if not error and not ok:
        error = "antigravity_command_failed"
    return envelope(
        args.command,
        ok=ok,
        workdir=str(workdir),
        session_id=parsed.get("session_id") or getattr(args, "session_id", None),
        requested_model=args.model,
        actual_model=actual_model,
        result=response or None,
        warnings=warnings,
        error=None if ok else error,
        requested_effort=args.effort,
        actual_effort=args.effort if actual_model else None,
        tool_call_count=parsed.get("tool_call_count", 0),
        usage=result.get("usage"),
        duration_seconds=result.get("duration_seconds"),
        num_turns=result.get("num_turns"),
        permission_mode=parsed.get("init", {}).get("permission_mode"),
        exit_code=process.returncode,
    )


def smoke_payload(args: argparse.Namespace) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="any-to-antigravity-") as temp:
        workdir = Path(temp) / "work"
        workdir.mkdir()
        run_text(["git", "init", "--quiet"], cwd=workdir)
        common = {
            "workdir": str(workdir),
            "prompt_file": None,
            "model": args.model,
            "effort": args.effort,
            "mode": "plan",
            "agent": None,
            "project": None,
            "sandbox": False,
            "dangerously_skip_permissions": False,
            "timeout": args.timeout,
        }
        first = execute_payload(
            argparse.Namespace(
                command="invoke",
                session_id=None,
                prompt="Reply with exactly ANY_TO_ANTIGRAVITY_NEW and nothing else.",
                **common,
            )
        )
        session_id = first.get("session_id")
        if not first["ok"] or first.get("result") != "ANY_TO_ANTIGRAVITY_NEW" or not session_id:
            return envelope(
                "smoke-test",
                ok=False,
                workdir=str(workdir),
                session_id=session_id,
                requested_model=args.model,
                actual_model=first.get("actual_model"),
                result={"invoke": first},
                error="invoke_failed",
                isolated_git_workspace=True,
            )
        resumed = execute_payload(
            argparse.Namespace(
                command="resume",
                session_id=session_id,
                prompt="Reply with exactly ANY_TO_ANTIGRAVITY_RESUME and nothing else.",
                **common,
            )
        )
        ok = bool(
            resumed["ok"]
            and resumed.get("result") == "ANY_TO_ANTIGRAVITY_RESUME"
            and resumed.get("session_id") == session_id
            and first.get("actual_model") == args.model
            and resumed.get("actual_model") == args.model
            and first.get("tool_call_count") == 0
            and resumed.get("tool_call_count") == 0
        )
        return envelope(
            "smoke-test",
            ok=ok,
            workdir=str(workdir),
            session_id=session_id,
            requested_model=args.model,
            actual_model=first.get("actual_model"),
            result={"invoke": first, "resume": resumed},
            error=None if ok else "lifecycle_failed",
            isolated_git_workspace=True,
            tool_call_count=(first.get("tool_call_count", 0) + resumed.get("tool_call_count", 0)),
        )


def add_common(item: argparse.ArgumentParser, *, session: bool) -> None:
    item.add_argument("--workdir", required=True)
    if session:
        item.add_argument("--session-id", required=True)
    prompts = item.add_mutually_exclusive_group(required=True)
    prompts.add_argument("--prompt")
    prompts.add_argument("--prompt-file")
    item.add_argument("--model", default=SMOKE_MODEL)
    item.add_argument("--effort", choices=("low", "medium", "high"), default="high")
    item.add_argument("--mode", choices=("plan", "accept-edits"), default="plan")
    item.add_argument("--agent")
    item.add_argument("--project")
    item.add_argument("--sandbox", action="store_true")
    item.add_argument("--dangerously-skip-permissions", action="store_true")
    item.add_argument("--timeout", type=int, default=600)
    item.add_argument("--json", action="store_true")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status")
    status.add_argument("--model", default=SMOKE_MODEL)
    status.add_argument("--timeout", type=int, default=60)
    status.add_argument("--json", action="store_true")
    add_common(sub.add_parser("invoke"), session=False)
    add_common(sub.add_parser("resume"), session=True)
    smoke = sub.add_parser("smoke-test")
    smoke.add_argument("--model", default=SMOKE_MODEL)
    smoke.add_argument("--effort", choices=("low", "medium", "high"), default="high")
    smoke.add_argument("--timeout", type=int, default=600)
    smoke.add_argument("--json", action="store_true")
    return root


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for key, value in payload.items():
            print(f"{key}: {value}")


def main() -> int:
    args = parser().parse_args()
    try:
        if args.command == "status":
            payload = status_payload(args)
        elif args.command == "smoke-test":
            payload = smoke_payload(args)
        else:
            payload = execute_payload(args)
    except Exception as exc:
        payload = envelope(args.command, ok=False, error=str(exc))
    emit(payload, args.json)
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
