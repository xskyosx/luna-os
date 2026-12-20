#!/usr/bin/env python3
"""Mission 004C.1: read-only bridge between Sister tasks and local memories.

This module retrieves context from memory JSON records only. It never reads
transcripts, changes authority state, edits memories, or contacts a network.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import luna_authority
import luna_memory

PRIVATE_LABELS = {"private", "sensitive", "restricted", "secret", "confidential"}
TOKEN_RE = re.compile(r"[a-z0-9]{2,}", re.IGNORECASE)


def tokens(value):
    return set(TOKEN_RE.findall(str(value or "").casefold()))


def _record_text(record):
    tags = record.get("tags", [])
    if not isinstance(tags, list):
        tags = []
    return {
        "title": str(record.get("title", "")),
        "category": str(record.get("category", "")),
        "tags": [str(tag) for tag in tags],
        "content": str(record.get("content", "")),
    }


def rank_record(record, query_tokens):
    fields = _record_text(record)
    title_tokens = tokens(fields["title"])
    tag_tokens = tokens(" ".join(fields["tags"]))
    category_tokens = tokens(fields["category"])
    content_tokens = tokens(fields["content"])
    score = (
        4 * len(query_tokens & title_tokens)
        + 3 * len(query_tokens & tag_tokens)
        + len(query_tokens & category_tokens)
        + len(query_tokens & content_tokens)
    )
    return score, fields


def build_context(query, memory_dir=None, limit=5):
    """Return ranked, read-only context from local memory JSON files."""
    query = str(query or "").strip()
    if not query:
        raise ValueError("A non-empty query is required.")
    if limit < 1 or limit > 50:
        raise ValueError("Limit must be between 1 and 50.")

    folder = Path(memory_dir) if memory_dir is not None else Path(luna_memory.MEMORIES)
    query_tokens = tokens(query)
    matches = []
    excluded_private = 0
    unreadable = []

    if folder.exists():
        for path in sorted(folder.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                unreadable.append({"file": path.name, "error": str(exc)})
                continue
            if not isinstance(record, dict):
                unreadable.append({"file": path.name, "error": "Record is not a JSON object."})
                continue
            privacy = str(record.get("classification", record.get("privacy", ""))).casefold()
            if privacy in PRIVATE_LABELS:
                excluded_private += 1
                continue
            score, fields = rank_record(record, query_tokens)
            if score <= 0:
                continue
            excerpt = " ".join(fields["content"].split())
            if len(excerpt) > 280:
                excerpt = excerpt[:277].rstrip() + "..."
            matches.append({
                "id": str(record.get("id", path.stem)),
                "title": fields["title"] or "(untitled)",
                "category": fields["category"],
                "tags": fields["tags"],
                "excerpt": excerpt,
                "score": score,
                "source_file": path.name,
            })

    matches.sort(key=lambda item: (-item["score"], item["title"].casefold(), item["id"]))
    return {
        "query": query,
        "matches": matches[:limit],
        "match_count": min(len(matches), limit),
        "excluded_private_count": excluded_private,
        "unreadable_records": unreadable,
        "read_only": True,
        "source": "local-memory-json-only",
    }


def task_query(task_id, authority_home=None):
    """Build a search query from an existing authority task without mutating it."""
    home = Path(authority_home).expanduser() if authority_home else luna_authority.DEFAULT_HOME
    state = luna_authority.load(home / "authority.json")
    task = luna_authority.task_by_id(state, task_id)
    goal = next((g for g in state.get("goals", []) if g.get("id") == task.get("goal_id")), {})
    parts = [task.get("title", ""), task.get("reason", ""), goal.get("title", ""), goal.get("purpose", "")]
    query = " ".join(str(part) for part in parts if part).strip()
    if not query:
        raise ValueError("The selected task has no searchable text.")
    return query, task


def parser():
    p = argparse.ArgumentParser(description="LUNA OS Mission 004C.1 — Memory & Initiative Bridge")
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("context", help="Find relevant local memories for a query or authority task.")
    source = c.add_mutually_exclusive_group(required=True)
    source.add_argument("--query", help="Search phrase.")
    source.add_argument("--task-id", help="Build the query from an existing authority task.")
    c.add_argument("--authority-home", help="Authority data directory (defaults to ~/.luna_os/authority).")
    c.add_argument("--memory-dir", help="Memory JSON directory (defaults to luna_memory.MEMORIES).")
    c.add_argument("--limit", type=int, default=5)
    c.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if args.command == "context":
        task = None
        query = args.query
        if args.task_id:
            query, task = task_query(args.task_id, args.authority_home)
        result = build_context(query, args.memory_dir, args.limit)
        if task is not None:
            result["task"] = {
                "id": task["id"], "owner": task["owner"],
                "title": task["title"], "status": task["status"],
            }
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("Read-only local memory context")
            print("Query:", result["query"])
            if task:
                print("Task:", task["owner"], "|", task["id"], "|", task["title"])
            print("Matches:", result["match_count"], "| Private records excluded:", result["excluded_private_count"])
            for item in result["matches"]:
                print("\n- {title} [{category}] score={score}".format(**item))
                print("  Memory:", item["id"], "|", item["source_file"])
                if item["tags"]:
                    print("  Tags:", ", ".join(item["tags"]))
                if item["excerpt"]:
                    print("  ", item["excerpt"])
            if not result["matches"]:
                print("No matching memory records found.")
            if result["unreadable_records"]:
                print("Unreadable records:", len(result["unreadable_records"]))
            print("\nNo memory, transcript, or authority files were changed.")
        return 0
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        raise SystemExit(1)
