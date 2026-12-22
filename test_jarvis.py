import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import jarvis


class TestJarvis(unittest.TestCase):
    @patch("jarvis.urlopen")
    def test_roles_share_one_model(self, send):
        send.return_value.__enter__.return_value.read.return_value = (
            b'{"choices":[{"message":{"content":"hello"}}]}')
        session = jarvis.Session("dummy")
        for role in jarvis.ROLES:
            session.ask("/" + role)
            self.assertEqual(session.ask("hi"), "hello")
            request = send.call_args.args[0]
            body = json.loads(request.data)
            self.assertEqual(body["model"], "openai/gpt-oss-120b")
            self.assertEqual(len(body["messages"]), 2)
            self.assertIn(jarvis.ROLES[role], body["messages"][0]["content"])
            self.assertEqual(request.get_header("Authorization"), "Bearer dummy")

    @patch("jarvis.complete", return_value="ok")
    def test_history(self, complete):
        session = jarvis.Session("dummy")
        for i in range(9):
            session.ask(str(i))
        self.assertEqual(len(session.history), 12)
        self.assertEqual(session.history[0]["content"], "3")
        session.ask("/reset")
        self.assertFalse(session.history)
        self.assertEqual(complete.call_count, 9)

    @patch("jarvis.urlopen")
    def test_failure(self, send):
        session = jarvis.Session("dummy")
        for code in [401, 429, 500]:
            send.side_effect = HTTPError(jarvis.URL, code, "", {}, None)
            with self.assertRaisesRegex(RuntimeError, str(code)):
                session.ask("hi")
            self.assertFalse(session.history)
