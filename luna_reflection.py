#!/usr/bin/env python3
"""Mission 004C.2: auditable reflection and proposal records.

This layer turns an existing authority task plus read-only memory retrieval
into a reviewable proposal. It does not execute tasks or change memory files.
"""
import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import luna_initiative

VERSION = 1
DEFAULT_HOME = Path.home() / ".luna_os" / "reflection"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def initial_state():
    return {"version": VERSION, "created_at": now(), "proposals": [], "journal": []}


def verify(state):
    previous = "GENESIS"
    for index, event in enumerate(state.get("journal", []), 1):
        body = {key: value for key, value in event.items() if key != "hash"}
        if event.get("previous_hash") != previous:
            return False, f"Broken journal link at entry {index}."
        if event.get("hash") != digest(body):
            return False, f"Journal hash mismatch at entry {index}."
        previous = event["hash"]
    latest_proposal_hashes = {}
    for event in state.get("journal", []):
        details = event.get("details", {})
        proposal_id = details.get("proposal_id") if isinstance(details, dict) else None
        proposal_hash = details.get("proposal_hash") if isinstance(details, dict) else None
        if proposal_id and proposal_hash:
            latest_proposal_hashes[proposal_id] = proposal_hash
    for proposal in state.get("proposals", []):
        if latest_proposal_hashes.get(proposal.get("id")) != digest(proposal):
            return False, f"Proposal integrity mismatch for {proposal.get('id', 'unknown')}."
    return True, f"Verified {len(state.get('journal', []))} journal entries and {len(state.get('proposals', []))} proposals."


def record(state, kind, details):
    previous = state["journal"][-1]["hash"] if state["journal"] else "GENESIS"
    event = {"id": str(uuid.uuid4()), "time": now(), "type": kind,
             "details": details, "previous_hash": previous}
    event["hash"] = digest(event)
    state["journal"].append(event)


def load(path):
    if not path.exists():
        return initial_state()
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("version") != VERSION:
        raise ValueError("Unsupported reflection state version.")
    ok, message = verify(state)
    if not ok:
        raise ValueError(message)
    if not isinstance(state.get("proposals"), list) or not isinstance(state.get("journal"), list):
        raise ValueError("Invalid reflection state structure.")
    return state


def save(path, state):
    ok, message = verify(state)
    if not ok:
        raise ValueError("Refusing to save invalid journal: " + message)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as stream:
        json.dump(state, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
    temp.replace(path)


def find_pending_proposal(state, task_id):
    """Return the existing pending proposal for a task, if one exists."""
    return next(
        (item for item in state["proposals"]
         if item.get("task_id") == task_id and item.get("decision") == "pending"),
        None,
    )


def create_proposal(state, task_id, authority_home=None, memory_dir=None, limit=5):
    # Idempotency guard: repeated requests reuse the pending proposal.
    existing = find_pending_proposal(state, task_id)
    if existing is not None:
        record(state, "duplicate_proposal_prevented", {
            "task_id": task_id,
            "existing_proposal_id": existing["id"],
        })
        return existing

    query, task = luna_initiative.task_query(task_id, authority_home)
    context = luna_initiative.build_context(query, memory_dir, limit)
    references = [
        {"memory_id": item["id"], "title": item["title"],
         "category": item["category"], "source_file": item["source_file"],
         "relevance_score": item["score"]}
        for item in context["matches"]
    ]
    if references:
        recommendation = (
            f"Review {len(references)} related memory reference(s), then decide "
            "whether they support the next step before doing any work."
        )
    else:
        recommendation = (
            "No matching non-private memories were found. Clarify the task's "
            "scope or add relevant non-private notes before proceeding."
        )
    proposal = {
        "id": str(uuid.uuid4())[:12],
        "created_at": now(),
        "owner": task["owner"],
        "task_id": task["id"],
        "task_title": task["title"],
        "task_status_at_proposal": task["status"],
        "query": context["query"],
        "recommendation": recommendation,
        "memory_references": references,
        "private_records_excluded": context["excluded_private_count"],
        "unreadable_records_reported": len(context["unreadable_records"]),
        "decision": "pending",
        "reviewed_at": None,
        "review_notes": None,
    }
    state["proposals"].append(proposal)
    record(state, "proposal_created", {
        "proposal_id": proposal["id"], "task_id": task["id"],
        "owner": task["owner"], "memory_reference_count": len(references),
        "private_records_excluded": context["excluded_private_count"],
        "proposal_hash": digest(proposal),
    })
    return proposal


def review_proposal(state, proposal_id, decision, notes):
    if decision not in ("accepted", "declined"):
        raise ValueError("Decision must be accepted or declined.")
    notes = str(notes or "").strip()
    if not notes:
        raise ValueError("Review notes are required for an auditable decision.")
    proposal = next((item for item in state["proposals"] if item["id"] == proposal_id), None)
    if proposal is None:
        raise ValueError("Proposal not found.")
    if proposal["decision"] != "pending":
        raise ValueError("Only pending proposals can be reviewed.")
    proposal.update(decision=decision, reviewed_at=now(), review_notes=notes)
    record(state, "proposal_reviewed", {
        "proposal_id": proposal_id, "decision": decision, "notes": notes,
        "proposal_hash": digest(proposal),
    })
    return proposal


def parser():
    root = argparse.ArgumentParser(description="LUNA OS Mission 004C.2 — Reflection & Proposal Loop")
    root.add_argument("--home", default=str(DEFAULT_HOME), help="Reflection data directory.")
    sub = root.add_subparsers(dest="command", required=True)
    propose = sub.add_parser("propose", help="Create a reviewable proposal from an authority task.")
    propose.add_argument("--task-id", required=True)
    propose.add_argument("--authority-home")
    propose.add_argument("--memory-dir")
    propose.add_argument("--limit", type=int, default=5)
    review = sub.add_parser("review", help="Accept or decline a pending proposal.")
    review.add_argument("--proposal-id", required=True)
    review.add_argument("--decision", choices=("accepted", "declined"), required=True)
    review.add_argument("--notes", required=True)
    listing = sub.add_parser("list", help="List recorded proposals.")
    listing.add_argument("--decision", choices=("pending", "accepted", "declined"))
    sub.add_parser("status", help="Verify the proposal journal.")
    return root


def main(argv=None):
    args = parser().parse_args(argv)
    path = Path(args.home).expanduser() / "reflections.json"
    state = load(path)
    if args.command == "propose":
        previous_count = len(state["proposals"])
        proposal = create_proposal(state, args.task_id, args.authority_home, args.memory_dir, args.limit)
        save(path, state)
        if len(state["proposals"]) == previous_count:
            print(f"Duplicate prevented: reusing pending proposal {proposal['id']} for task {proposal['task_id']}.")
        else:
            print(f"Proposal {proposal['id']} created for {proposal['owner']}: {proposal['task_title']}")
        print("Decision: pending human review")
        print("Recommendation:", proposal["recommendation"])
        print("Memory references:", len(proposal["memory_references"]),
              "| private records excluded:", proposal["private_records_excluded"])
        for ref in proposal["memory_references"]:
            print(f"- {ref['memory_id']} | {ref['title']} | {ref['source_file']}")
    elif args.command == "review":
        proposal = review_proposal(state, args.proposal_id, args.decision, args.notes)
        save(path, state)
        print(f"Recorded {proposal['decision']} decision for proposal {proposal['id']}.")
    elif args.command == "list":
        items = [item for item in state["proposals"]
                 if args.decision is None or item["decision"] == args.decision]
        if not items:
            print("No matching proposals.")
        for item in items:
            print(f"{item['id']} | {item['owner']} | {item['decision']} | {item['task_title']}")
    elif args.command == "status":
        ok, message = verify(state)
        print(("OK: " if ok else "ERROR: ") + message)
        print("Proposals:", len(state["proposals"]))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        raise SystemExit(1)
