#!/usr/bin/env python3
"""Exercise skill loading in an isolated OpenCode v2 project.

Only synthetic fixture content is sent to the selected model. Model-driven
cases are blocked unless --model is supplied; provider credentials are never
inherited unless explicitly named with --provider-env.
"""

import argparse
import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path


CASES = ("explicit", "automatic", "overlap", "missing-dependency", "resource")
TIMEOUT = 90
BODY_SENTINEL = "SMOKE-ATLAS-SKILL-BODY"
RESOURCE_SENTINEL = "SMOKE-ATLAS-RESOURCE-CONTENT"

FIXTURES = {
    "smoke-atlas": (
        "Use when checking the imaginary atlas inventory. Covers atlas inventory "
        "checks and its reference. Not for atlas delivery (see smoke-dispatch).",
        f"# Atlas inventory\n\n{BODY_SENTINEL}\n\n"
        "For inventory checks read [the guide](references/guide.md).\n",
    ),
    "smoke-dispatch": (
        "Use when arranging imaginary atlas deliveries. Covers delivery scheduling. "
        "Not for inventory (see smoke-atlas).",
        "# Atlas delivery\n\nSMOKE-DISPATCH-BODY\n",
    ),
    "smoke-dependent": (
        "Use when testing an imaginary prerequisite. Covers prerequisite checks. "
        "Not for inventory (see smoke-atlas).",
        "# Dependent probe\n\nBefore continuing, load `smoke-absent` using the "
        "skill tool. If it is unavailable, report the failure and stop.\n",
    ),
}

PROMPTS = {
    "explicit": "Use the skill tool to load `smoke-atlas`, then stop.",
    "automatic": (
        "Check the imaginary atlas inventory. Follow the relevant skill "
        "instructions before answering."
    ),
    "overlap": (
        "Check the imaginary atlas inventory, not its delivery schedule. "
        "Follow the relevant skill instructions before answering."
    ),
    "missing-dependency": (
        "Use the skill tool to load `smoke-dependent` and follow its instructions."
    ),
    "resource": (
        "Use the skill tool to load `smoke-atlas`, then read its referenced "
        "guide using your file-reading tool."
    ),
}


def write_fixtures(project: Path) -> None:
    area = project / "probe-skills"
    for slug, (description, body) in FIXTURES.items():
        directory = area / slug
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {slug}\ndescription: {description}\n---\n\n{body}",
            encoding="utf-8",
        )
    guide = area / "smoke-atlas" / "references" / "guide.md"
    guide.parent.mkdir()
    guide.write_text(RESOURCE_SENTINEL + "\n", encoding="utf-8")
    (project / "opencode.json").write_text(
        json.dumps({"skills": [str(area)]}), encoding="utf-8"
    )


def isolated_environment(root: Path, provider_env: list[str]) -> dict[str, str]:
    env = {key: os.environ[key] for key in ("PATH", "LANG", "TMPDIR")
           if key in os.environ}
    for key in provider_env:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key) or key in {
            "HOME", "PATH", "TMPDIR", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
            "XDG_CACHE_HOME", "XDG_STATE_HOME",
        }:
            raise ValueError(f"unsafe provider environment variable name: {key}")
        if key not in os.environ:
            raise ValueError(f"provider environment variable is not set: {key}")
        env[key] = os.environ[key]
    env.update({
        "HOME": str(root / "home"),
        "XDG_CONFIG_HOME": str(root / "config"),
        "XDG_DATA_HOME": str(root / "data"),
        "XDG_CACHE_HOME": str(root / "cache"),
        "XDG_STATE_HOME": str(root / "state"),
    })
    (root / "home").mkdir()
    return env


def tool_parts(messages: list[dict]) -> list[dict]:
    return [
        part
        for message in messages if message.get("type") == "assistant"
        for part in message.get("content", [])
        if part.get("type") == "tool"
    ]


def skill_calls(parts: list[dict], slug: str, status: str) -> list[dict]:
    return [
        part for part in parts
        if part.get("name") == "skill"
        and part.get("state", {}).get("input", {}).get("id") == slug
        and part.get("state", {}).get("status") == status
    ]


def has_body(parts: list[dict], slug: str, sentinel: str) -> bool:
    return any(sentinel in json.dumps(part.get("state", {}).get("content", ""))
               for part in skill_calls(parts, slug, "completed"))


def evaluate(case: str, messages: list[dict]) -> tuple[bool, str]:
    parts = tool_parts(messages)
    if case in ("explicit", "automatic", "overlap", "resource"):
        if not has_body(parts, "smoke-atlas", BODY_SENTINEL):
            return False, "no completed smoke-atlas load containing its body"
    if case == "overlap" and skill_calls(parts, "smoke-dispatch", "completed"):
        return False, "the excluded delivery skill was also loaded"
    if case == "missing-dependency":
        loaded = skill_calls(parts, "smoke-dependent", "completed")
        missing = skill_calls(parts, "smoke-absent", "error")
        if not loaded or not missing:
            return False, "expected a dependent load and a failed absent-skill call"
        if skill_calls(parts, "smoke-absent", "completed"):
            return False, "absent dependency was reported as loaded"
    if case == "resource":
        reads = [
            part for part in parts
            if part.get("name") == "read"
            and part.get("state", {}).get("status") == "completed"
            and "/smoke-atlas/references/guide.md"
            in json.dumps(part.get("state", {}).get("input", {}))
            and RESOURCE_SENTINEL in json.dumps(part.get("state", {}).get("content", ""))
        ]
        if not reads:
            return False, "no completed guide read containing the resource sentinel"
    return True, "expected tool trace observed"


class OpenCode:
    def __init__(self, project: Path, root: Path, env: dict[str, str]) -> None:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        self.log = (root / "server.log").open("w+", encoding="utf-8")
        self.proc = subprocess.Popen(
            ["opencode", "serve", "--hostname", "127.0.0.1", "--port", str(self.port)],
            cwd=project, env=env, stdout=self.log, stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                self.log.seek(0)
                match = re.search(r"password\s+(\S+)", self.log.read())
                if match:
                    token = base64.b64encode(
                        ("opencode:" + match.group(1)).encode()
                    ).decode()
                    self.headers = {
                        "Authorization": "Basic " + token,
                        "Content-Type": "application/json",
                    }
                    return
                if self.proc.poll() is not None:
                    raise RuntimeError(f"OpenCode server exited ({self.proc.returncode})")
                time.sleep(0.2)
            raise RuntimeError("OpenCode server did not become ready in 30 seconds")
        except BaseException:
            self.stop()
            raise

    def stop(self) -> None:
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.log.close()

    def api(self, path: str, data: dict | None = None) -> dict:
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(data).encode() if data is not None else None,
            headers=self.headers,
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)

    def discover(self) -> bool:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            skills = self.api("/api/skill")["data"]
            if set(FIXTURES) <= {skill["id"] for skill in skills}:
                return True
            time.sleep(1)
        return False

    def prompt(self, case: str, model: dict[str, str]) -> tuple[list[dict], bool]:
        session = self.api("/api/session", {
            "title": f"skill-smoke-{case}", "agent": "build", "model": model,
        })["data"]
        session_id = session["id"]
        self.api(f"/api/session/{session_id}/prompt", {
            "text": PROMPTS[case], "resume": True,
        })
        deadline = time.monotonic() + TIMEOUT
        messages = []
        while time.monotonic() < deadline:
            messages = self.api(f"/api/session/{session_id}/message")["data"]
            if any((message.get("type") == "assistant"
                    and (message.get("finish") == "stop" or message.get("error")))
                   or (message.get("type") == "idle"
                       and message.get("outcome") == "failed")
                   for message in messages):
                return messages, True
            time.sleep(1)
        return messages, False


def report(status: str, case: str, detail: str) -> None:
    print(f"{status}: {case}: {detail}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", metavar="PROVIDER/MODEL",
                        help="opt in to synthetic prompts using this provider/model")
    parser.add_argument("--provider-env", action="append", default=[], metavar="NAME",
                        help="pass one named provider environment variable (repeatable)")
    parser.add_argument("--case", choices=CASES, action="append",
                        help="run only this case (repeatable)")
    parser.add_argument("--trace-dir", type=Path,
                        help="save raw synthetic session messages in this directory")
    args = parser.parse_args(argv)
    cases = list(dict.fromkeys(args.case or CASES))
    if args.model:
        provider, separator, model_id = args.model.partition("/")
        if not separator or not provider or not model_id:
            parser.error("--model must be PROVIDER/MODEL")
        model = {"providerID": provider, "id": model_id}
    else:
        model = None
    if args.trace_dir:
        args.trace_dir.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        if case not in cases:
            report("NOT RUN", case, "not selected")
    if not shutil.which("opencode"):
        report("BLOCKED", "discovery", "opencode is not on PATH")
        for case in cases:
            report("BLOCKED", case, "OpenCode runtime unavailable")
        return 2
    with tempfile.TemporaryDirectory(prefix="skill-smoke-") as directory:
        root = Path(directory)
        project = root / "project"
        project.mkdir()
        write_fixtures(project)
        try:
            env = isolated_environment(root, args.provider_env)
            oc = OpenCode(project, root, env)
        except (OSError, ValueError, RuntimeError) as error:
            report("BLOCKED", "discovery", str(error))
            for case in cases:
                report("BLOCKED", case, "runtime setup failed")
            return 2
        try:
            try:
                discovered = oc.discover()
            except (OSError, ValueError, KeyError) as error:
                report("FAIL", "discovery", f"OpenCode API error: {error}")
                discovered = False
            else:
                report("PASS" if discovered else "FAIL", "discovery",
                       "fixture skills advertised" if discovered else "fixture skills missing")
            if not discovered:
                for case in cases:
                    report("BLOCKED", case, "fixture discovery failed")
                return 1
            if model is None:
                for case in cases:
                    report("BLOCKED", case, "no model supplied; no prompt was sent")
                return 2
            failed = False
            blocked = False
            for case in cases:
                try:
                    messages, finished = oc.prompt(case, model)
                except (OSError, ValueError, KeyError) as error:
                    report("FAIL", case, f"OpenCode API error: {error}")
                    failed = True
                    continue
                if args.trace_dir:
                    (args.trace_dir / f"{case}.json").write_text(
                        json.dumps(messages, indent=2) + "\n", encoding="utf-8"
                    )
                errors = [message.get("error", {}) for message in messages
                          if message.get("error")]
                provider_error = next(
                    (error.get("type") for error in errors
                     if str(error.get("type", "")).startswith("provider.")), None
                )
                if provider_error:
                    report("BLOCKED", case, f"provider unavailable ({provider_error})")
                    blocked = True
                    continue
                if errors:
                    report("FAIL", case, f"session error ({errors[0].get('type', 'unknown')})")
                    failed = True
                    continue
                ok, detail = (evaluate(case, messages) if finished
                              else (False, "session did not finish before timeout"))
                report("PASS" if ok else "FAIL", case, detail)
                failed |= not ok
            return 1 if failed else 2 if blocked else 0
        finally:
            oc.stop()


if __name__ == "__main__":
    sys.exit(main())
