"""Run the offline regression tests: python run_tests.py"""
import asyncio
import unittest
from unittest.mock import patch

from chat import validate_prompt
from conversation import Conversation, MAX_TURNS
from providers import create_provider, MockProvider, ProviderError, classify_provider_error
from streaming import collect_stream
from tool_dispatcher import dispatch_tool
from cost_estimator import estimate_cost


class MultiModelChatTests(unittest.TestCase):
    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):
            create_provider("not-a-provider")

    def test_missing_gemini_key_produces_local_error(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ProviderError, "GEMINI_API_KEY is missing"):
                create_provider("gemini")

    def test_blank_and_oversized_prompts_rejected(self):
        with self.assertRaises(ValueError):
            validate_prompt("   ")
        with self.assertRaises(ValueError):
            validate_prompt("x" * 4001)

    def test_ordinary_prompt_and_mock_result(self):
        prompt = validate_prompt("Explain photosynthesis simply")
        result = MockProvider().generate(prompt, [])
        self.assertIn("Mock response:", result.text)
        self.assertEqual(result.status, "success")

    def test_two_conversations_are_isolated_and_capped(self):
        first, second = Conversation(), Conversation()
        first.add_turn("first secret", "first reply")
        second.add_turn("second secret", "second reply")
        self.assertNotIn("first secret", str(second.messages))
        self.assertNotIn("second secret", str(first.messages))
        for i in range(8):
            first.add_turn(f"question {i}", f"answer {i}")
        self.assertEqual(first.turn_count, MAX_TURNS)
        self.assertEqual(len(first.messages), MAX_TURNS * 2)

    def test_simulated_provider_failure_is_visible(self):
        with self.assertRaises(ProviderError):
            MockProvider().generate("__RAISE_PROVIDER_ERROR__", [])

    def test_async_stream_combines_chunks(self):
        result = asyncio.run(collect_stream(["Hello", " ", "there"]))
        self.assertEqual(result, "Hello there")

    def test_interrupted_stream_raises(self):
        with self.assertRaises(RuntimeError):
            asyncio.run(collect_stream(["A", "B", "C"], interrupt_after=2))

    def test_tool_dispatcher_accepts_only_known_tool(self):
        self.assertEqual(dispatch_tool("add_numbers", {"a": 2, "b": 3})["result"], 5)
        with self.assertRaises(ValueError):
            dispatch_tool("delete_everything", {})

    def test_error_classification(self):
        self.assertIn("Authentication", classify_provider_error("HTTP 401 unauthorized"))
        self.assertIn("Rate limit", classify_provider_error("HTTP 429"))
        self.assertIn("Temporary", classify_provider_error("HTTP 503 unavailable"))

    def test_example_cost(self):
        self.assertGreater(estimate_cost(100, 50), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
