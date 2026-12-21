import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from scripts import smoke_skill_loading as smoke


def tool(name: str, input_: dict, status: str, content: str = "") -> dict:
    return {
        "type": "tool",
        "name": name,
        "state": {"status": status, "input": input_, "content": content},
    }


def messages(*parts: dict) -> list[dict]:
    return [{"type": "assistant", "content": list(parts)}]


class SmokeAssertionsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.loaded = tool("skill", {"id": "smoke-atlas"}, "completed",
                           smoke.BODY_SENTINEL)

    def test_explicit_and_automatic_require_completed_body(self) -> None:
        for case in ("explicit", "automatic"):
            with self.subTest(case=case):
                self.assertTrue(smoke.evaluate(case, messages(self.loaded))[0])
                self.assertFalse(smoke.evaluate(
                    case, messages(tool("skill", {"id": "smoke-atlas"}, "completed"))
                )[0])
                self.assertFalse(smoke.evaluate(
                    case, messages(tool("skill", {"id": "smoke-atlas"}, "error",
                                        smoke.BODY_SENTINEL))
                )[0])

    def test_overlap_rejects_loading_excluded_skill(self) -> None:
        other = tool("skill", {"id": "smoke-dispatch"}, "completed", "body")
        self.assertTrue(smoke.evaluate("overlap", messages(self.loaded))[0])
        self.assertFalse(smoke.evaluate("overlap", messages(self.loaded, other))[0])

    def test_missing_dependency_requires_failed_tool_call(self) -> None:
        dependent = tool("skill", {"id": "smoke-dependent"}, "completed", "body")
        absent = tool("skill", {"id": "smoke-absent"}, "error")
        self.assertTrue(smoke.evaluate("missing-dependency", messages(dependent, absent))[0])
        self.assertFalse(smoke.evaluate("missing-dependency", messages(dependent))[0])
        loaded_absent = tool("skill", {"id": "smoke-absent"}, "completed", "body")
        self.assertFalse(smoke.evaluate(
            "missing-dependency", messages(dependent, absent, loaded_absent)
        )[0])

    def test_resource_requires_completed_read_with_content(self) -> None:
        path = "/tmp/project/probe-skills/smoke-atlas/references/guide.md"
        read = tool("read", {"path": path}, "completed", smoke.RESOURCE_SENTINEL)
        self.assertTrue(smoke.evaluate("resource", messages(self.loaded, read))[0])
        wrong_path = tool("read", {"path": "/tmp/guide.md"}, "completed",
                          smoke.RESOURCE_SENTINEL)
        self.assertFalse(smoke.evaluate("resource", messages(self.loaded, wrong_path))[0])
        self.assertFalse(smoke.evaluate(
            "resource", messages(self.loaded, tool("read", {"path": path}, "error",
                                                   smoke.RESOURCE_SENTINEL))
        )[0])


class SmokeRuntimeTests(unittest.TestCase):
    def test_prompt_waits_for_terminal_message_not_tool_call(self) -> None:
        oc = object.__new__(smoke.OpenCode)
        in_progress = [{"type": "assistant", "finish": "tool-calls",
                        "content": [tool("skill", {"id": "smoke-atlas"},
                                         "completed", smoke.BODY_SENTINEL)]}]
        complete = in_progress + [{"type": "assistant", "finish": "stop"}]
        with patch.object(oc, "api", side_effect=[
            {"data": {"id": "session"}}, {}, {"data": in_progress}, {"data": complete},
        ]), patch.object(smoke.time, "sleep"):
            result, finished = oc.prompt("explicit", {"providerID": "x", "id": "y"})
        self.assertTrue(finished)
        self.assertEqual(complete, result)

    def test_provider_failure_terminates_polling(self) -> None:
        oc = object.__new__(smoke.OpenCode)
        failed = [{"type": "idle", "outcome": "failed",
                   "error": {"type": "provider.no-route"}}]
        with patch.object(oc, "api", side_effect=[
            {"data": {"id": "session"}}, {}, {"data": failed},
        ]):
            result, finished = oc.prompt("explicit", {"providerID": "x", "id": "y"})
        self.assertTrue(finished)
        self.assertEqual(failed, result)

    def test_isolation_requires_explicit_provider_environment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.dict(os.environ, {"SMOKE_API_KEY": "secret"}):
                env = smoke.isolated_environment(root, [])
                self.assertNotIn("SMOKE_API_KEY", env)
                self.assertEqual(str(root / "home"), env["HOME"])
                with self.assertRaises(ValueError):
                    smoke.isolated_environment(root, ["HOME"])

    def test_no_model_reports_all_cases_blocked(self) -> None:
        output = StringIO()
        with patch.object(smoke.shutil, "which", return_value="/usr/bin/opencode"), \
             patch.object(smoke, "OpenCode") as runtime, redirect_stdout(output):
            runtime.return_value.discover.return_value = True
            result = smoke.main([])
        self.assertEqual(2, result)
        for case in smoke.CASES:
            self.assertIn(f"BLOCKED: {case}:", output.getvalue())
        runtime.return_value.prompt.assert_not_called()
        runtime.return_value.stop.assert_called_once()

    def test_unavailable_provider_is_blocked_not_passed(self) -> None:
        failure = [{"type": "idle", "outcome": "failed",
                    "error": {"type": "provider.no-route"}}]
        output = StringIO()
        with patch.object(smoke.shutil, "which", return_value="/usr/bin/opencode"), \
             patch.object(smoke, "OpenCode") as runtime, redirect_stdout(output):
            runtime.return_value.discover.return_value = True
            runtime.return_value.prompt.return_value = (failure, True)
            result = smoke.main(["--model", "missing/model", "--case", "explicit"])
        self.assertEqual(2, result)
        self.assertIn("BLOCKED: explicit:", output.getvalue())
        self.assertNotIn("PASS: explicit:", output.getvalue())
        self.assertIn("NOT RUN: automatic:", output.getvalue())

    def test_missing_runtime_blocks_discovery_and_selected_cases(self) -> None:
        output = StringIO()
        with patch.object(smoke.shutil, "which", return_value=None), redirect_stdout(output):
            result = smoke.main(["--case", "explicit"])
        self.assertEqual(2, result)
        self.assertIn("BLOCKED: discovery:", output.getvalue())
        self.assertIn("BLOCKED: explicit:", output.getvalue())
        self.assertIn("NOT RUN: automatic:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
