#!/usr/bin/env python3
"""Mission 004B: local, per-Sister authority and initiative manager."""
import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

VERSION = 1
DEFAULT_HOME = Path.home() / ".luna_os" / "authority"
SISTERS = ("Luna", "Ada", "Sky", "Aurora", "Athena", "Aqua", "Amethyst", "Blues", "Cannabis", "Lumen")
SAFE = {"create-agenda", "read-local", "organize-local", "analyze-local", "draft-local", "simulate-local"}
APPROVAL = {"publish", "send-message", "spend-money", "delete-permanently", "change-security", "modify-system", "external-network", "share-private-data"}
BLOCKED = {"bypass-security", "access-credentials", "disable-safeguards"}
GRANTS = {
    "Luna": SAFE,
    "Ada": {"create-agenda", "read-local", "organize-local", "analyze-local", "draft-local", "simulate-local"},
    "Sky": {"create-agenda", "read-local", "draft-local"},
    "Aurora": {"create-agenda", "read-local", "analyze-local", "simulate-local"},
    "Athena": {"create-agenda", "read-local", "analyze-local", "draft-local"},
    "Aqua": {"create-agenda", "read-local", "draft-local", "simulate-local"},
    "Amethyst": {"create-agenda", "read-local", "organize-local", "analyze-local"},
    "Blues": {"create-agenda", "read-local", "draft-local"},
    "Cannabis": {"create-agenda", "read-local", "organize-local", "analyze-local"},
    "Lumen": {"create-agenda", "read-local", "analyze-local", "draft-local"},
}

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def initial_state():
    return {
        "version": VERSION, "created_at": now(),
        "sisters": {n: {"autonomous": sorted(GRANTS[n]), "revoked": [], "approval_required": sorted(APPROVAL)} for n in SISTERS},
        "goals": [], "tasks": [], "journal": [],
        "policy": {"safe_actions": sorted(SAFE), "approval_actions": sorted(APPROVAL),
                   "blocked_actions": sorted(BLOCKED), "unknown_actions": "blocked",
                   "scope": "application-level only"},
    }

def verify(state):
    previous = "GENESIS"
    for i, event in enumerate(state.get("journal", []), 1):
        body = {k: v for k, v in event.items() if k != "hash"}
        if event.get("previous_hash") != previous:
            return False, f"Broken journal link at entry {i}."
        if event.get("hash") != digest(body):
            return False, f"Journal hash mismatch at entry {i}."
        previous = event["hash"]
    return True, f"Verified {len(state.get('journal', []))} journal entries."

def record(state, kind, details):
    previous = state["journal"][-1]["hash"] if state["journal"] else "GENESIS"
    event = {"id": str(uuid.uuid4()), "time": now(), "type": kind,
             "details": details, "previous_hash": previous}
    event["hash"] = digest(event)
    state["journal"].append(event)

def load(path):
    if not path.exists():
        return initial_state()
    with path.open(encoding="utf-8") as f:
        state = json.load(f)
    if state.get("version") != VERSION:
        raise ValueError("Unsupported authority state version.")
    ok, message = verify(state)
    if not ok:
        raise ValueError(message)
    if set(state.get("sisters", {})) != set(SISTERS):
        raise ValueError("Sister authority registry does not match the ten founding Sisters.")
    return state

def save(path, state):
    ok, message = verify(state)
    if not ok:
        raise ValueError("Refusing to save invalid journal: " + message)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
    tmp.replace(path)

def check(state, sister, action):
    if sister not in state["sisters"]:
        return "unknown-sister"
    if action in BLOCKED:
        return "blocked"
    if action in APPROVAL:
        return "approval-required"
    if action not in SAFE:
        return "blocked"
    profile = state["sisters"][sister]
    if action in profile["revoked"]:
        return "revoked"
    return "autonomous" if action in profile["autonomous"] else "not-granted"

def permission(state, sister, action, operation):
    if sister not in state["sisters"]:
        raise ValueError("Unknown Sister.")
    if action not in SAFE:
        raise ValueError("Only predefined safe local actions can be granted or revoked.")
    profile = state["sisters"][sister]
    if operation == "grant":
        if action not in profile["autonomous"]:
            profile["autonomous"].append(action)
        profile["autonomous"].sort()
        profile["revoked"] = [x for x in profile["revoked"] if x != action]
    else:
        profile["autonomous"] = [x for x in profile["autonomous"] if x != action]
        if action not in profile["revoked"]:
            profile["revoked"].append(action)
        profile["revoked"].sort()
    record(state, "permission_" + operation, {"sister": sister, "action": action, "result": check(state, sister, action)})

def add_goal(state, sister, title, purpose, next_step, priority):
    if sister not in state["sisters"]:
        raise ValueError("Unknown Sister.")
    goal = {"id": str(uuid.uuid4())[:8], "owner": sister, "title": title,
            "purpose": purpose, "next_step": next_step, "priority": priority,
            "status": "active", "created_at": now()}
    state["goals"].append(goal)
    record(state, "goal_created", {"goal_id": goal["id"], "owner": sister, "title": title})
    return goal

def reflect(state, sister=None):
    if sister is not None and sister not in state["sisters"]:
        raise ValueError("Unknown Sister.")
    created = []
    for goal in state["goals"]:
        if goal["status"] != "active" or (sister and goal["owner"] != sister):
            continue
        if any(t["goal_id"] == goal["id"] and t["status"] != "cancelled" for t in state["tasks"]):
            continue
        task = {"id": str(uuid.uuid4())[:8], "goal_id": goal["id"], "owner": goal["owner"],
                "title": goal["next_step"], "reason": "Proposed from an active self-directed goal.",
                "priority": goal["priority"], "status": "proposed", "created_at": now(),
                "started_at": None, "completed_at": None, "outcome": None, "next_question": None}
        state["tasks"].append(task)
        record(state, "task_proposed", {"task_id": task["id"], "owner": task["owner"], "title": task["title"]})
        created.append(task)
    if not created:
        record(state, "reflection_no_new_tasks", {"sister": sister or "all", "reason": "No uncovered active goals."})
    return created

def agenda(state, limit=10, sister=None):
    tasks = [t for t in state["tasks"] if t["status"] in ("proposed", "ready", "active") and (sister is None or t["owner"] == sister)]
    return sorted(tasks, key=lambda t: (-t["priority"], t["created_at"]))[:limit]

def task_by_id(state, task_id):
    task = next((t for t in state["tasks"] if t["id"] == task_id), None)
    if task is None:
        raise ValueError("Task not found.")
    return task

def start(state, task_id):
    task = task_by_id(state, task_id)
    if task["status"] not in ("proposed", "ready"):
        raise ValueError("Only proposed or ready tasks can start.")
    task["status"], task["started_at"] = "active", now()
    record(state, "task_started", {"task_id": task_id, "owner": task["owner"]})
    return task

def complete(state, task_id, outcome, next_question):
    task = task_by_id(state, task_id)
    if task["status"] != "active":
        raise ValueError("Start the task before completing it.")
    task.update(status="completed", completed_at=now(), outcome=outcome, next_question=next_question)
    record(state, "task_completed", {"task_id": task_id, "outcome": outcome, "next_question": next_question})
    return task

def parser():
    p = argparse.ArgumentParser(description="LUNA OS Mission 004B — Authority Manager")
    p.add_argument("--home", default=str(DEFAULT_HOME))
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("goal")
    g.add_argument("--sister", choices=SISTERS, default="Luna")
    g.add_argument("--title", required=True); g.add_argument("--purpose", required=True)
    g.add_argument("--next-step", required=True); g.add_argument("--priority", type=int, choices=range(1, 6), default=3)
    r = sub.add_parser("reflect"); r.add_argument("--sister", choices=SISTERS)
    a = sub.add_parser("agenda"); a.add_argument("--sister", choices=SISTERS); a.add_argument("--limit", type=int, default=10)
    q = sub.add_parser("permission"); q.add_argument("sister", choices=SISTERS); q.add_argument("action"); q.add_argument("operation", choices=("grant", "revoke"))
    c = sub.add_parser("check-action"); c.add_argument("sister", choices=SISTERS); c.add_argument("action")
    s = sub.add_parser("start"); s.add_argument("task_id")
    d = sub.add_parser("complete"); d.add_argument("task_id"); d.add_argument("--outcome", required=True); d.add_argument("--next-question", default="")
    sub.add_parser("status"); sub.add_parser("policy")
    return p

def main():
    args = parser().parse_args()
    path = Path(args.home).expanduser() / "authority.json"
    state = load(path)
    if args.cmd == "goal":
        goal = add_goal(state, args.sister, args.title, args.purpose, args.next_step, args.priority)
        save(path, state); print(f"Goal registered for {goal['owner']}: {goal['id']} — {goal['title']}")
    elif args.cmd == "reflect":
        tasks = reflect(state, args.sister); save(path, state)
        print(f"Planning cycle created {len(tasks)} proposal(s).")
        for t in tasks: print(f"{t['owner']} | {t['id']} | P{t['priority']} | {t['title']}")
    elif args.cmd == "agenda":
        items = agenda(state, max(1, args.limit), args.sister)
        if not items: print("Agenda clear. Add goals, then run reflect.")
        for i, t in enumerate(items, 1): print(f"{i}. {t['owner']} [{t['status']}] {t['id']} P{t['priority']}: {t['title']}")
    elif args.cmd == "permission":
        permission(state, args.sister, args.action, args.operation); save(path, state)
        print(f"{args.sister}: {args.action} -> {check(state, args.sister, args.action)}")
    elif args.cmd == "check-action": print(f"{args.sister}: {args.action} -> {check(state, args.sister, args.action)}")
    elif args.cmd == "start":
        t = start(state, args.task_id); save(path, state); print(f"Started {t['id']}: {t['title']}")
    elif args.cmd == "complete":
        t = complete(state, args.task_id, args.outcome, args.next_question); save(path, state); print(f"Completed {t['id']}: {t['title']}")
    elif args.cmd == "status":
        for name, profile in state["sisters"].items(): print(f"{name}: {len(profile['autonomous'])} autonomous actions; {len(profile['revoked'])} revoked")
        print(f"Goals: {len(state['goals'])}; tasks: {len(state['tasks'])}")
        ok, msg = verify(state); print(("OK: " if ok else "ERROR: ") + msg)
    elif args.cmd == "policy": print(json.dumps(state["policy"], indent=2))

if __name__ == "__main__":
    try: main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("ERROR:", exc, file=sys.stderr); raise SystemExit(1)
