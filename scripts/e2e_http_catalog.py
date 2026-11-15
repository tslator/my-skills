#!/usr/bin/env python3
"""Live end-to-end test: drive a real OpenCode instance against this repo's skills.

Proves the three phase-4 behaviors that unit-level checks cannot reach, each
against a live `opencode serve` (V2 HTTP API) running in the sandbox project:

- Stage 1 (HTTP catalog): serve `dist/catalog` on localhost, point the
  sandbox config's `skills` array at it, verify every catalog skill is
  advertised, one loads through the model's `skill` tool, and the cache
  refreshes only when `index.json` versions change.
- Stage 2 (zero-copy enable): `install_skills.py enable` merges checkout
  paths into the sandbox config and OpenCode discovers skills from the
  checkout itself; `disable` removes them again.
- Stage 3 (draft gating): a fixture subject area with one draft and one
  ready skill; after `install_skills.py gate`, loading the ready skill
  needs no approval while loading the draft raises a permission request
  that must be approved before the skill loads.

Requirements: `opencode` v2 on PATH with a working provider, python3 stdlib
only. The LLM steps use a small model (default `opencode/big-pickle`,
override with `--model provider/model`); each prompt retries once.

Usage:

    python3 scripts/e2e_http_catalog.py                 # all stages
    python3 scripts/e2e_http_catalog.py --stage 1       # one stage

Exits 0 only if every check passes. Cleans up its servers and the fixture
subject area on every exit path. Never touches the real $HOME.
"""

import argparse
import base64
import json
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install_skills as I  # noqa: E402  (jsonc merge helpers)

ROOT = I.ROOT
SANDBOX = ROOT / "sandbox"
PROJ = SANDBOX / "proj"
CATALOG = ROOT / "dist" / "catalog"
FIXTURE_AREA = ROOT / "e2e-skills"
SERVE_BOOT_SECONDS = 90
PROMPT_SECONDS = 150


class Report:
    def __init__(self):
        self.failed = 0

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))
        if not ok:
            self.failed += 1
        return ok

    def stage(self, title: str) -> None:
        print(f"\n=== {title} ===")


def run(cmd: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def installer(*args: str) -> subprocess.CompletedProcess:
    return run(["python3", "scripts/install_skills.py", *args])


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class CatalogServer:
    """Static file server over the generated catalog, with a request log."""

    def __init__(self, port: int, log_path: Path):
        self.port = port
        self.log_path = log_path
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1",
             "--directory", str(CATALOG)],
            stdout=open(log_path, "a"), stderr=subprocess.STDOUT)
        for _ in range(40):
            try:
                urllib.request.urlopen(self.url + "index.json", timeout=1)
                return
            except Exception:
                time.sleep(0.25)
        self.stop()
        raise RuntimeError("catalog server never became ready")

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/"

    def fetches_of(self, fragment: str) -> int:
        text = self.log_path.read_text() if self.log_path.is_file() else ""
        return sum(1 for line in text.splitlines() if fragment in line)

    def stop(self) -> None:
        if self.proc.poll() is None:
            self.proc.terminate()
            self.proc.wait(timeout=10)


class OpenCodeServe:
    """A private `opencode serve` plus its password-authed API and event log."""

    def __init__(self, cwd: Path):
        self.port = free_port()
        self.proc = subprocess.Popen(
            ["opencode", "serve", "--hostname", "127.0.0.1", "--port", str(self.port)],
            cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        import os
        os.set_blocking(self.proc.stdout.fileno(), False)
        password, buf = None, ""
        deadline = time.time() + SERVE_BOOT_SECONDS
        while time.time() < deadline:
            buf += self.proc.stdout.read(4096) or ""
            if "password " in buf:
                password = buf.split("password ")[1].split("\n")[0].strip()
                break
            if self.proc.poll() is not None:
                raise RuntimeError("opencode serve died:\n" + buf)
            time.sleep(0.2)
        if not password:
            self.stop()
            raise RuntimeError("opencode serve printed no password:\n" + buf)
        self.headers = {"Authorization": "Basic " + base64.b64encode(
            ("opencode:" + password).encode()).decode(),
            "Content-Type": "application/json"}
        self.events: list[dict] = []
        threading.Thread(target=self._collect_events, daemon=True).start()

    def api(self, path: str, data: dict | None = None, method: str | None = None):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(data).encode() if data is not None else None,
            headers=self.headers, method=method)
        body = urllib.request.urlopen(req, timeout=PROMPT_SECONDS).read()
        return json.loads(body) if body.strip() else {}

    def _collect_events(self) -> None:
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.port}/api/event",
                headers={**self.headers, "Accept": "text/event-stream"})
            for line in urllib.request.urlopen(req, timeout=1800):
                line = line.decode(errors="replace").strip()
                if line.startswith("data:"):
                    try:
                        self.events.append(json.loads(line[5:].strip()))
                    except ValueError:
                        pass
        except Exception:
            pass  # stream end is not a test failure

    def skills(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.api("/api/skill")["data"]}

    def reload(self, settle: float = 3.0) -> None:
        self.api("/api/location/reload", {}, "POST")
        time.sleep(settle)

    def wait_skills(self, ids: list[str], want: bool = True,
                    timeout: float = 60) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            present = {sid for sid in self.skills()} >= set(ids)
            if present == want:
                return True
            time.sleep(1)
        return False

    def pending_permission(self, session_id: str) -> dict | None:
        for p in self.api("/api/permission/request")["data"]:
            if p.get("sessionID") == session_id:
                return p
        return None

    def prompt(self, title: str, text: str) -> str:
        sess = self.api("/api/session", {
            "title": title, "agent": "build", "model": MODEL})["data"]
        self.api(f"/api/session/{sess['id']}/prompt", {"text": text, "resume": True})
        return sess["id"]

    def skill_tool_parts(self, session_id: str) -> list[dict]:
        parts = []
        for m in self.api(f"/api/session/{session_id}/message")["data"]:
            if m["type"] == "assistant":
                parts += [c for c in m.get("content", [])
                          if c.get("type") == "tool" and c.get("name") == "skill"]
        return parts

    def assistant_done(self, session_id: str) -> bool:
        for m in self.api(f"/api/session/{session_id}/message")["data"]:
            if m["type"] == "assistant" and m.get("finish") == "stop":
                return True
        return False

    def stop(self) -> None:
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


def wait_until(fn, timeout: float = 30.0, interval: float = 1.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if fn():
            return True
        time.sleep(interval)
    return False


def reset_sandbox() -> None:
    r = run(["python3", "scripts/make_sandbox.py", "--reset"])
    assert r.returncode == 0, r.stdout + r.stderr


def jsonc_edit(config: Path, key: str, values: list[str], remove: bool = False) -> bool:
    original = config.read_text()
    text, changed = (I.jsonc_array_remove(original, key, values) if remove
                     else I.jsonc_array_add(original, key, values))
    return bool(changed) and I.write_valid_jsonc(config, text, original)


def first_heading(skill_md: Path) -> str:
    text = skill_md.read_text()
    body = text.split("---", 2)[2]
    return next(line for line in body.splitlines() if line.startswith("# "))


def load_skill_via_model(rep: Report, oc: OpenCodeServe, slug: str,
                         expect: str) -> bool:
    """Ask the model to load `slug` via the skill tool; verify body arrived."""
    prompt = (f"Use the skill tool to load the skill with id `{slug}`. After it "
              f"loads, reply with the exact text of the first markdown heading "
              f"in the skill body, nothing else.")
    for attempt in (1, 2):
        sid = oc.prompt(f"e2e-load-{slug}", prompt)
        deadline = time.time() + PROMPT_SECONDS

        def loaded_body():
            for p in oc.skill_tool_parts(sid):
                st = p.get("state", {})
                if st.get("input", {}).get("id") == slug and st.get("status") == "completed":
                    return json.dumps(st.get("content", ""))
            return None

        while time.time() < deadline:
            time.sleep(1.5)
            body = loaded_body()
            if body and expect in body:
                return rep.check(f"skill `{slug}` loaded via skill tool", True,
                                 f"attempt {attempt}")
            if body is None and oc.assistant_done(sid):
                break  # model finished without a completed load; retry
        if attempt == 1:
            print(f"  retrying `{slug}` load (model did not complete the tool call)")
    return rep.check(f"skill `{slug}` loaded via skill tool", False,
                     "no completed skill tool call carrying the expected body")


def stage1_catalog(rep: Report, catalog_port: int) -> None:
    rep.stage("Stage 1: HTTP catalog served on localhost")
    reset_sandbox()
    r = installer("catalog")
    if not rep.check("catalog generation", r.returncode == 0, r.stderr.strip()):
        return
    index = json.loads((CATALOG / "index.json").read_text())
    names = [e["name"] for e in index["skills"]]
    jsonc_edit(PROJ / "opencode.json", "skills", [f"http://127.0.0.1:{catalog_port}/"])
    cat = CatalogServer(catalog_port, SANDBOX / "catalog_access.log")
    oc = OpenCodeServe(PROJ)
    try:
        rep.check("all catalog skills advertised",
                  oc.wait_skills(names), f"{len(names)} skills expected")
        entry = oc.skills().get("python-debugging", {})
        rep.check("skills served from HTTP cache (not local paths)",
                  bool(entry) and not entry["path"].startswith(str(ROOT)),
                  entry.get("path", "missing"))
        heading = first_heading(CATALOG / "python-debugging" / "SKILL.md")
        load_skill_via_model(rep, oc, "python-debugging", heading)

        probe = "/python-debugging/SKILL.md"
        before = cat.fetches_of(probe)
        oc.reload()
        rep.check("cache not refetched when version unchanged",
                  cat.fetches_of(probe) == before, f"fetches={before}")
        served = CATALOG / "python-debugging" / "SKILL.md"
        sentinel = "SENTINEL-E2E-REFRESH-OK"
        served.write_text(served.read_text() + f"\n{sentinel}\n")
        idx = json.loads((CATALOG / "index.json").read_text())
        for e in idx["skills"]:
            if e["name"] == "python-debugging":
                e["version"] = "ffffffffffff"
        (CATALOG / "index.json").write_text(json.dumps(idx, indent=2) + "\n")
        oc.reload()
        rep.check("cache refetched after version bump", wait_until(
            lambda: cat.fetches_of(probe) > before))
        rep.check("refreshed content served to OpenCode", wait_until(
            lambda: sentinel in oc.skills().get(
                "python-debugging", {}).get("content", "")))
    finally:
        oc.stop()
        cat.stop()


def stage2_enable(rep: Report) -> None:
    rep.stage("Stage 2: installer enable (zero-copy) discovered by OpenCode")
    reset_sandbox()
    r = installer("enable", "--project", "sandbox/proj")
    if not rep.check("enable command", r.returncode == 0, r.stderr.strip()):
        return
    config_text = (PROJ / "opencode.json").read_text()
    rep.check("checkout paths merged into config",
              all(f'"{p}"' in config_text
                  for p in [str((ROOT / a.name).resolve())
                            for a in ROOT.iterdir()
                            if a.is_dir() and a.name.endswith("-skills")
                            and (a / "taxonomy.csv").is_file()]))
    rep.check("existing config keys preserved", "$schema" in config_text)
    oc = OpenCodeServe(PROJ)
    try:
        slugs = sorted(I.flatten(I.load_catalog()))
        rep.check("skills discovered from checkout paths",
                  oc.wait_skills(slugs), f"{len(slugs)} slugs expected")
        entry = oc.skills().get("python-debugging", {})
        rep.check("skill path points into the checkout",
                  entry.get("path", "").startswith(str(ROOT / "python-skills")),
                  entry.get("path", "missing"))
        heading = first_heading(ROOT / "python-skills" / "python-debugging" / "SKILL.md")
        load_skill_via_model(rep, oc, "python-debugging", heading)
        r = installer("disable", "--project", "sandbox/proj")
        rep.check("disable command", r.returncode == 0, r.stderr.strip())
        oc.reload()
        rep.check("skills disappear after disable",
                  oc.wait_skills(slugs, want=False))
    finally:
        oc.stop()


FIXTURE_SKILL = """---
name: {slug}
description: Use when running the {title} end-to-end probe. Covers sentinel \
reporting and probe bookkeeping. Not for real work (see {other}).
---

# {title}

Sentinel: {sentinel}.

## Workflow
{steps}
"""


def make_fixture() -> None:
    """Throwaway subject area with one draft and one ready skill."""
    shutil.rmtree(FIXTURE_AREA, ignore_errors=True)
    for slug, status, other in [("e2e-draft-skill", "draft", "e2e-ready-skill"),
                                ("e2e-ready-skill", "ready", "e2e-draft-skill")]:
        d = FIXTURE_AREA / slug
        d.mkdir(parents=True)
        steps = "\n".join(f"{i}. Step {i} of the {slug} probe." for i in range(1, 53))
        (d / "SKILL.md").write_text(FIXTURE_SKILL.format(
            slug=slug, title=slug.replace("e2e-", "").title(),
            other=other, sentinel=f"{slug.upper()} LOADED", steps=steps))
    (FIXTURE_AREA / "taxonomy.csv").write_text(
        "Classification,Skill,Slug,Status,Depends-on,Brief description\n"
        'Probe,E2E Draft Skill,e2e-draft-skill,draft,,"Draft fixture for the '
        'live e2e gate test."\n'
        'Probe,E2E Ready Skill,e2e-ready-skill,ready,,"Ready fixture for the '
        'live e2e gate test."\n')


def gate_skill(rep: Report, oc: OpenCodeServe, slug: str, expect_ask: bool) -> None:
    prompt = (f"Use the skill tool to load the skill with id `{slug}`, "
              f"then reply DONE.")
    for attempt in (1, 2):
        sid = oc.prompt(f"e2e-gate-{slug}", prompt)
        deadline = time.time() + PROMPT_SECONDS
        permission = None
        while time.time() < deadline and permission is None:
            time.sleep(1)
            permission = oc.pending_permission(sid)
            if permission is None and oc.assistant_done(sid):
                break
        if expect_ask:
            if permission is not None:
                break
        elif permission is None and oc.skill_tool_parts(sid):
            break  # ready path: no ask, model actually attempted the tool
        if attempt == 1:
            print(f"  retrying gate prompt for `{slug}` (model did not call the tool)")
    if expect_ask:
        if not rep.check(f"draft `{slug}` triggers approval prompt",
                         permission is not None,
                         json.dumps(permission or {})[:160]):
            return
        oc.api(f"/api/session/{sid}/permission/{permission['id']}/reply",
               {"decision": "once"}, "POST")
        rep.check("approval event observed on event stream",
                  any(e.get("type") == "permission.asked" for e in oc.events))
        rep.check(f"draft `{slug}` loads after approval", wait_until(
            lambda: any(p.get("state", {}).get("status") == "completed"
                        for p in oc.skill_tool_parts(sid))))
    else:
        rep.check(f"ready `{slug}` needs no approval", permission is None)
        rep.check(f"ready `{slug}` loads without approval", wait_until(
            lambda: any(p.get("state", {}).get("status") == "completed"
                        for p in oc.skill_tool_parts(sid))))


def stage3_gate(rep: Report) -> None:
    rep.stage("Stage 3: draft gating (ask) vs ready skill (allow)")
    reset_sandbox()
    make_fixture()
    try:
        r = installer("install", "e2e-draft-skill", "e2e-ready-skill",
                      "--project", "sandbox/proj")
        if not rep.check("fixture install", r.returncode == 0, r.stderr.strip()):
            return
        r = installer("gate", "--project", "sandbox/proj")
        if not rep.check("gate command", r.returncode == 0, r.stderr.strip()):
            return
        rules = json.loads(I.strip_jsonc_comments(
            (PROJ / "opencode.json").read_text())).get("permissions", [])
        gated = {rule.get("resource") for rule in rules
                 if rule.get("action") == "skill" and rule.get("effect") == "ask"}
        rep.check("only the draft skill is gated", gated == {"e2e-draft-skill"},
                  f"gated={sorted(gated)}")
        oc = OpenCodeServe(PROJ)
        try:
            rep.check("fixture skills advertised",
                      oc.wait_skills(["e2e-draft-skill", "e2e-ready-skill"]))
            gate_skill(rep, oc, "e2e-ready-skill", expect_ask=False)
            gate_skill(rep, oc, "e2e-draft-skill", expect_ask=True)
        finally:
            oc.stop()
    finally:
        shutil.rmtree(FIXTURE_AREA, ignore_errors=True)


MODEL = {"id": "big-pickle", "providerID": "opencode"}


def main() -> int:
    global MODEL
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", choices=["1", "2", "3", "all"], default="all")
    parser.add_argument("--model", metavar="PROVIDER/MODEL", default="opencode/big-pickle",
                        help="cheap model for the prompt-driven checks")
    parser.add_argument("--catalog-port", type=int, default=free_port(),
                        help="localhost port for the catalog server")
    args = parser.parse_args()
    provider, _, model = args.model.partition("/")
    MODEL = {"id": model, "providerID": provider}
    if run(["opencode", "--version"]).returncode != 0:
        print("FAIL: opencode is not on PATH", file=sys.stderr)
        return 2
    rep = Report()
    stages = {"1": lambda: stage1_catalog(rep, args.catalog_port),
              "2": lambda: stage2_enable(rep),
              "3": lambda: stage3_gate(rep)}
    try:
        for key in (["1", "2", "3"] if args.stage == "all" else [args.stage]):
            stages[key]()
    finally:
        shutil.rmtree(FIXTURE_AREA, ignore_errors=True)
    print(f"\n{'FAILED' if rep.failed else 'OK'}: "
          f"{rep.failed} failed check(s)")
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
