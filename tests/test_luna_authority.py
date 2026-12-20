"""Tests for Mission 004B."""
import tempfile
import unittest
from pathlib import Path
import luna_authority as a

class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "authority.json"
        self.state = a.initial_state()
    def tearDown(self):
        self.tmp.cleanup()
    def test_ten_sisters_have_distinct_profiles(self):
        self.assertEqual(set(self.state["sisters"]), set(a.SISTERS))
        self.assertIn("simulate-local", self.state["sisters"]["Aurora"]["autonomous"])
        self.assertNotIn("simulate-local", self.state["sisters"]["Blues"]["autonomous"])
    def test_goal_reflection_and_no_duplicate_proposals(self):
        goal = a.add_goal(self.state, "Luna", "Learn", "Explore a gap", "Review open questions", 5)
        tasks = a.reflect(self.state, "Luna")
        self.assertEqual(tasks[0]["goal_id"], goal["id"])
        self.assertEqual(a.reflect(self.state, "Luna"), [])
    def test_agenda_prioritizes_and_filters(self):
        a.add_goal(self.state, "Luna", "Low", "p", "low task", 1)
        a.add_goal(self.state, "Aurora", "High", "p", "high task", 5)
        a.reflect(self.state)
        self.assertEqual(a.agenda(self.state)[0]["owner"], "Aurora")
        self.assertEqual(len(a.agenda(self.state, sister="Luna")), 1)
    def test_task_lifecycle(self):
        a.add_goal(self.state, "Ada", "Build", "p", "Inspect design", 4)
        task = a.reflect(self.state)[0]
        a.start(self.state, task["id"])
        a.complete(self.state, task["id"], "Reviewed.", "What tests are missing?")
        self.assertEqual(task["status"], "completed")
        self.assertEqual(task["next_question"], "What tests are missing?")
    def test_approval_and_blocked_actions_cannot_be_granted(self):
        self.assertEqual(a.check(self.state, "Luna", "publish"), "approval-required")
        self.assertEqual(a.check(self.state, "Luna", "bypass-security"), "blocked")
        with self.assertRaises(ValueError): a.permission(self.state, "Luna", "publish", "grant")
        with self.assertRaises(ValueError): a.permission(self.state, "Luna", "bypass-security", "grant")
    def test_safe_permission_can_be_revoked_and_restored(self):
        a.permission(self.state, "Luna", "analyze-local", "revoke")
        self.assertEqual(a.check(self.state, "Luna", "analyze-local"), "revoked")
        a.permission(self.state, "Luna", "analyze-local", "grant")
        self.assertEqual(a.check(self.state, "Luna", "analyze-local"), "autonomous")
    def test_persistence_and_tamper_detection(self):
        a.add_goal(self.state, "Luna", "Goal", "Purpose", "Next step", 3)
        a.save(self.path, self.state)
        loaded = a.load(self.path)
        self.assertTrue(a.verify(loaded)[0])
        loaded["journal"][0]["details"]["title"] = "tampered"
        self.assertFalse(a.verify(loaded)[0])
    def test_unknown_action_is_blocked(self):
        self.assertEqual(a.check(self.state, "Luna", "run-arbitrary-code"), "blocked")

if __name__ == "__main__": unittest.main()
