"""Regression tests for Mission 004C.2."""
import json
import tempfile
import unittest
from pathlib import Path

import luna_authority
import luna_reflection


class ReflectionLoopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.authority = self.root / "authority"
        self.authority.mkdir()
        self.memories = self.root / "memories"
        self.memories.mkdir()
        self.home = self.root / "reflection"
        state = luna_authority.initial_state()
        luna_authority.add_goal(state, "Aurora", "Observation review",
                                "Compare earlier observation notes", "Review Aurora observation log", 4)
        self.task = luna_authority.reflect(state)[0]
        luna_authority.save(self.authority / "authority.json", state)
        (self.memories / "aurora.json").write_text(json.dumps({
            "id": "mem-aurora", "title": "Aurora observation log",
            "category": "project", "tags": ["aurora", "observation"],
            "content": "Earlier observation notes for comparison."
        }), encoding="utf-8")
        (self.memories / "private.json").write_text(json.dumps({
            "id": "secret", "title": "Aurora private note",
            "classification": "private", "content": "Do not include."
        }), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_proposal_cites_nonprivate_memory_without_copying_content(self):
        state = luna_reflection.initial_state()
        proposal = luna_reflection.create_proposal(state, self.task["id"], self.authority, self.memories)
        self.assertEqual(proposal["owner"], "Aurora")
        self.assertEqual(proposal["decision"], "pending")
        self.assertEqual([x["memory_id"] for x in proposal["memory_references"]], ["mem-aurora"])
        self.assertEqual(proposal["private_records_excluded"], 1)
        self.assertNotIn("Earlier observation notes", json.dumps(proposal))
        self.assertTrue(luna_reflection.verify(state)[0])

    def test_duplicate_pending_proposal_is_reused_and_audited(self):
        state = luna_reflection.initial_state()
        first = luna_reflection.create_proposal(
            state, self.task["id"], self.authority, self.memories
        )
        journal_count = len(state["journal"])

        second = luna_reflection.create_proposal(
            state, self.task["id"], self.authority, self.memories
        )

        self.assertEqual(second["id"], first["id"])
        self.assertEqual(len(state["proposals"]), 1)
        self.assertEqual(len(state["journal"]), journal_count + 1)
        self.assertEqual(state["journal"][-1]["type"], "duplicate_proposal_prevented")
        self.assertTrue(luna_reflection.verify(state)[0])

    def test_new_proposal_allowed_after_previous_one_is_reviewed(self):
        state = luna_reflection.initial_state()
        first = luna_reflection.create_proposal(
            state, self.task["id"], self.authority, self.memories
        )
        luna_reflection.review_proposal(
            state, first["id"], "declined", "Reviewed; a revised proposal may be useful later."
        )

        second = luna_reflection.create_proposal(
            state, self.task["id"], self.authority, self.memories
        )

        self.assertNotEqual(second["id"], first["id"])
        self.assertEqual(len(state["proposals"]), 2)
        self.assertEqual(second["decision"], "pending")
        self.assertTrue(luna_reflection.verify(state)[0])

    def test_review_requires_notes_and_only_happens_once(self):
        state = luna_reflection.initial_state()
        proposal = luna_reflection.create_proposal(state, self.task["id"], self.authority, self.memories)
        with self.assertRaises(ValueError):
            luna_reflection.review_proposal(state, proposal["id"], "accepted", " ")
        reviewed = luna_reflection.review_proposal(
            state, proposal["id"], "accepted", "References checked; proceed with manual review."
        )
        self.assertEqual(reviewed["decision"], "accepted")
        with self.assertRaises(ValueError):
            luna_reflection.review_proposal(state, proposal["id"], "declined", "Second decision.")

    def test_corrupt_journal_is_detected(self):
        state = luna_reflection.initial_state()
        proposal = luna_reflection.create_proposal(state, self.task["id"], self.authority, self.memories)
        proposal["recommendation"] = "tampered"
        self.assertFalse(luna_reflection.verify(state)[0])

    def test_persist_and_reload(self):
        state = luna_reflection.initial_state()
        luna_reflection.create_proposal(state, self.task["id"], self.authority, self.memories)
        target = self.home / "reflections.json"
        luna_reflection.save(target, state)
        loaded = luna_reflection.load(target)
        self.assertEqual(len(loaded["proposals"]), 1)
        self.assertTrue(luna_reflection.verify(loaded)[0])


if __name__ == "__main__":
    unittest.main()
