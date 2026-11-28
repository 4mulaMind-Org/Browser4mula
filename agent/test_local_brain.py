import unittest
from unittest.mock import MagicMock, patch

from agent.agent import query_4mulaquery, run_agent
from agent.local_brain import (
    loopback_http_url,
    parse_agent_decision,
    read_only_database_query,
    validate_nlp_server_url,
    validate_query_api_url,
    validate_web_url,
)


class LocalAgentValidationTests(unittest.TestCase):
    def test_agent_executes_one_validated_action_and_returns_final_answer(self):
        class FakeClient:
            decisions = iter([
                {
                    "action": "tool_call",
                    "name": "search",
                    "arguments": {"query": "4mulaQuery"},
                },
                {"action": "final", "content": "Search completed."},
            ])

            def chat(self, messages):
                return next(self.decisions)

        browser_tools = MagicMock()
        browser_tools.search.return_value = "Search results."

        result = run_agent(
            "Search 4mulaQuery",
            FakeClient(),
            browser_tools,
            {},
        )

        self.assertEqual(result, "Search completed.")
        browser_tools.search.assert_called_once_with("4mulaQuery")

    def test_parse_agent_decision_accepts_json_tool_call(self):
        decision = parse_agent_decision({
            "message": {
                "content": (
                    '{"action":"tool_call","name":"search",'
                    '"arguments":{"query":"4mulaQuery"}}'
                ),
            },
        })

        self.assertEqual(decision["name"], "search")
        self.assertEqual(decision["arguments"]["query"], "4mulaQuery")

    def test_parse_agent_decision_rejects_invalid_json_and_unknown_shape(self):
        with self.assertRaisesRegex(ValueError, "invalid JSON"):
            parse_agent_decision({"message": {"content": "not-json"}})

        with self.assertRaisesRegex(ValueError, "unsupported action shape"):
            parse_agent_decision({
                "message": {
                    "content": '{"action":"tool_call","name":"search","arguments":[]}'
                }
            })

    def test_navigate_rejects_non_web_schemes(self):
        with self.assertRaisesRegex(ValueError, "HTTP or HTTPS"):
            validate_web_url("file:///etc/passwd")

    def test_query_api_rejects_remote_host(self):
        token = "x" * 32
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            validate_query_api_url("http://fourmulaquery.onrender.com", token)

        with self.assertRaisesRegex(ValueError, "FOURMULAQUERY_API_TOKEN"):
            validate_query_api_url("https://fourmulaquery.onrender.com", "")

        self.assertEqual(
            validate_query_api_url(
                "https://fourmulaquery.onrender.com",
                token,
            ),
            "https://fourmulaquery.onrender.com",
        )

        with self.assertRaisesRegex(ValueError, "FOURMULAQUERY_API_TOKEN"):
            validate_query_api_url("http://127.0.0.1:8080", "")

        self.assertEqual(
            validate_query_api_url("http://127.0.0.1:8080", token),
            "http://127.0.0.1:8080",
        )

    def test_ollama_must_be_local(self):
        with self.assertRaisesRegex(ValueError, "loopback"):
            loopback_http_url("https://ollama.example", "OLLAMA_BASE_URL")

        self.assertEqual(
            loopback_http_url("http://127.0.0.1:11434", "OLLAMA_BASE_URL"),
            "http://127.0.0.1:11434",
        )

    def test_remote_llm_requires_https_and_authentication(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            validate_nlp_server_url("http://llm.example", "x" * 32)
        with self.assertRaisesRegex(ValueError, "NLP_SERVER_API_TOKEN"):
            validate_nlp_server_url("https://llm.example", "")
        self.assertEqual(
            validate_nlp_server_url("https://llm.example", "x" * 32),
            "https://llm.example",
        )
        self.assertEqual(
            validate_nlp_server_url("http://127.0.0.1:5001", ""),
            "http://127.0.0.1:5001",
        )

    def test_database_tool_rejects_mutations(self):
        for command in ("INSERT", "DELETE", "UNSUPPORTED"):
            with self.subTest(command=command):
                with self.assertRaisesRegex(ValueError, "read-only"):
                    read_only_database_query({"command": command, "id": 5})

    def test_database_search_requires_a_nonnegative_integer_id(self):
        with self.assertRaisesRegex(ValueError, "valid record ID"):
            read_only_database_query({"command": "SEARCH", "id": True})

        self.assertEqual(
            read_only_database_query({"command": "SEARCH", "id": 5}),
            ("SEARCH", 5),
        )

    @patch("agent.agent.urlopen")
    @patch("agent.agent.post_json")
    def test_database_tool_uses_translation_and_service_token(self, post_json, urlopen):
        post_json.return_value = {"command": "SEARCH", "id": 42}
        response = MagicMock()
        response.read.return_value = b'{"success":true,"result":"42,alice"}'
        urlopen.return_value.__enter__.return_value = response

        result = query_4mulaquery(
            "find user 42",
            "http://127.0.0.1:5001",
            "nlp-secret",
            "https://query.example",
            "query-secret",
        )

        self.assertIn("alice", result)
        post_json.assert_called_once_with(
            "http://127.0.0.1:5001/translate",
            {"query": "find user 42"},
            "nlp-secret",
        )
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer query-secret",
        )
        self.assertTrue(request.full_url.endswith("/api/agent/search?id=42"))

    @patch("agent.agent.urlopen")
    @patch("agent.agent.post_json")
    def test_database_tool_never_sends_delete_to_query_api(self, post_json, urlopen):
        post_json.return_value = {"command": "DELETE", "id": 42}

        with self.assertRaisesRegex(ValueError, "read-only"):
            query_4mulaquery(
                "delete user 42",
                "http://127.0.0.1:5001",
                "",
                "http://127.0.0.1:8080",
                "",
            )

        urlopen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
