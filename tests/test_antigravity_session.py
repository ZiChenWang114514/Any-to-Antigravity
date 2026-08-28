import importlib.util
from pathlib import Path
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "antigravity_session.py"
SPEC = importlib.util.spec_from_file_location("antigravity_session", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AntigravitySessionTests(unittest.TestCase):
    def test_parse_stream_reads_model_session_and_result(self):
        text = "\n".join([
            '{"event":"init","conversation_id":"conv-1","init":{"model":"gemini-3.7-flash-high","permission_mode":"request-review"}}',
            '{"event":"step_update","step_update":{"step_index":2,"step_type":"tool","state":"DONE"}}',
            '{"event":"result","result":{"conversation_id":"conv-1","status":"SUCCESS","response":"done\\n"}}',
        ])
        parsed = MODULE.parse_stream(text)
        self.assertEqual(parsed["session_id"], "conv-1")
        self.assertEqual(parsed["actual_model"], "gemini-3.7-flash-high")
        self.assertEqual(parsed["result"]["response"], "done\n")
        self.assertEqual(parsed["tool_call_count"], 1)

    def test_envelope_has_shared_fields(self):
        result = MODULE.envelope("status", ok=True)
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["target"], "antigravity")
        self.assertEqual(result["provider"], "google-antigravity")
        self.assertIsNone(result["error"])

    def test_parse_models(self):
        models = MODULE.parse_models(
            "Fetching available models...\n"
            "gemini-3.7-flash-high\tGemini 3.7 Flash (High)\n"
            "claude-sonnet-4-6\tClaude Sonnet 4.6 (Thinking)\n"
        )
        self.assertEqual(models[0]["id"], "gemini-3.7-flash-high")
        self.assertEqual(models[1]["name"], "Claude Sonnet 4.6 (Thinking)")

    def test_resume_command_uses_exact_conversation(self):
        args = type("Args", (), {
            "command": "resume",
            "session_id": "exact-id",
            "model": "gemini-3.7-flash-high",
            "effort": "high",
            "mode": "plan",
            "timeout": 600,
            "agent": None,
            "project": None,
            "sandbox": False,
            "dangerously_skip_permissions": False,
        })()
        original = MODULE.executable
        MODULE.executable = lambda: "agy"
        try:
            command = MODULE.agy_command(args)
        finally:
            MODULE.executable = original
        self.assertIn("--conversation", command)
        self.assertEqual(command[command.index("--conversation") + 1], "exact-id")
        self.assertNotIn("--continue", command)


if __name__ == "__main__":
    unittest.main()

