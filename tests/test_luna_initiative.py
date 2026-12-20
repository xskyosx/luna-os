"""Regression tests for Mission 004C.1."""
import json
import tempfile
import unittest
from pathlib import Path

import luna_authority
import luna_initiative


class InitiativeBridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.memories = self.root / "memories"
        self.memories.mkdir()
        self.authority_home = self.root / "authority"
        self.authority_home.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def write_memory(self, filename, record):
        (self.memories / filename).write_text(json.dumps(record), encoding="utf-8")

    def test_ranks_relevant_memories_and_excludes_private(self):
        self.write_memory("one.json", {
            "id": "m1", "title": "Aurora observation log", "category": "project",
            "tags": ["aurora", "experiment"], "content": "Review the northern light observation."
        })
        self.write_memory("two.json", {
            "id": "m2", "title": "Garden notes", "category": "note",
            "tags": ["plants"], "content": "Botanical observations."
        })
        self.write_memory("private.json", {
            "id": "secret", "title": "Aurora private journal",
            "classification": "private", "content": "Do not surface."
        })
        result = luna_initiative.build_context("Aurora observation", self.memories)
        self.assertEqual(result["matches"][0]["id"], "m1")
        self.assertEqual(result["excluded_private_count"], 1)
        self.assertTrue(result["read_only"])

    def test_task_context_uses_authority_goal_without_mutating_state(self):
        state = luna_authority.initial_state()
        goal = luna_authority.add_goal(
            state, "Luna", "Memory intelligence",
            "Connect saved memories to open work", "Review memory indexing", 4
        )
        task = luna_authority.reflect(state)[0]
        authority_file = self.authority_home / "authority.json"
        luna_authority.save(authority_file, state)
        self.write_memory("memory.json", {
            "id": "memory-1", "title": "Memory indexing plan",
            "category": "project", "content": "Index saved memory records."
        })
        before = authority_file.read_bytes()
        query, loaded_task = luna_initiative.task_query(task["id"], self.authority_home)
        result = luna_initiative.build_context(query, self.memories)
        self.assertEqual(loaded_task["id"], task["id"])
        self.assertEqual(result["matches"][0]["id"], "memory-1")
        self.assertEqual(authority_file.read_bytes(), before)
        self.assertEqual(goal["id"], task["goal_id"])

    def test_empty_query_and_invalid_limit_are_rejected(self):
        with self.assertRaises(ValueError):
            luna_initiative.build_context(" ", self.memories)
        with self.assertRaises(ValueError):
            luna_initiative.build_context("memory", self.memories, 0)

    def test_unreadable_or_non_object_records_are_reported(self):
        (self.memories / "bad.json").write_text("{", encoding="utf-8")
        (self.memories / "array.json").write_text("[]", encoding="utf-8")
        result = luna_initiative.build_context("memory", self.memories)
        self.assertEqual(len(result["unreadable_records"]), 2)
        self.assertEqual(result["matches"], [])


if __name__ == "__main__":
    unittest.main()
