import tempfile
import unittest
from pathlib import Path

from nexus_ncbre.chat import ChatStore


class ChatStoreTests(unittest.TestCase):
    def test_persists_ordered_session_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ChatStore(Path(tmp) / "history.sqlite")
            store.append("s1", "system", "be concise")
            store.append("s1", "user", "hello")
            store.append("s1", "assistant", "hi")
            self.assertEqual([m["role"] for m in store.history("s1")],
                             ["system", "user", "assistant"])
            self.assertEqual(store.history("missing"), [])

    def test_rejects_unknown_role(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ChatStore(Path(tmp) / "history.sqlite")
            with self.assertRaises(ValueError):
                store.append("s1", "tool", "not allowed")


if __name__ == "__main__":
    unittest.main()
