# Mission 004C.2 — Reflection & Proposal Loop

Mission 004C.2 adds an auditable proposal layer on top of the Mission 004B Authority Manager and Mission 004C.1 Memory & Initiative Bridge.

## What it does

- Starts from an existing Sister-owned authority task.
- Retrieves relevant, non-private local memory JSON records through the read-only 004C.1 bridge.
- Creates a proposal containing the task snapshot, a transparent recommendation, and traceable memory IDs/titles/source filenames/relevance scores.
- Records the number of private records excluded without exposing their contents.
- Requires review notes when a proposal is accepted or declined.
- Stores proposals in a separate local JSON file with a hash-chained tamper-evident journal.

## Run

~~~sh
python3 luna_reflection.py propose --task-id TASK_ID
python3 luna_reflection.py list
python3 luna_reflection.py review --proposal-id PROPOSAL_ID --decision accepted --notes "Reviewed the references; approved the next planning step."
python3 luna_reflection.py status
~~~

Use `--authority-home PATH` and `--memory-dir PATH` with `propose` to select alternate local data folders. Use global `--home PATH` before the subcommand to select the reflection data directory.

## Boundaries

This is a deterministic proposal recorder, not a language model or autonomous executor. It does not execute the recommendation, complete authority tasks, edit memories, read transcripts, send data to a model/network, or approve consequential actions. Acceptance records a human review decision only; a separate, explicitly authorized executor would be required to perform work.

Memory references store identifiers and metadata, not excerpts or private content. Hash chaining detects accidental or unsophisticated tampering but is not a digital signature and cannot prove who authored a record.
