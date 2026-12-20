# Mission 004C.1 — Memory & Initiative Bridge

Mission 004C.1 connects the existing First Light memory engine to the Mission 004B Authority Manager through a read-only retrieval layer.

## What it does

- Searches local memory JSON records for terms related to a Sister's task or a manually supplied query.
- Can build a search query from an existing authority task and its linked goal.
- Ranks results using simple, deterministic keyword overlap.
- Returns memory IDs, titles, categories, tags, short excerpts, and source filenames for traceability.
- Excludes records explicitly classified as private, sensitive, restricted, secret, or confidential.
- Reports malformed or unreadable memory records without modifying them.

## Run

From the repository root:

~~~sh
python3 luna_initiative.py context --query "Aurora observation"
python3 luna_initiative.py context --task-id TASK_ID
python3 luna_initiative.py context --task-id TASK_ID --json
~~~

Use `--memory-dir PATH` to point at another local memory JSON directory and `--authority-home PATH` to select another authority data directory.

## Boundaries

This is a local retrieval bridge, not an independent language model. It does not invent goals, infer facts, read transcript text, send memory to a model or network, execute tasks, change memory records, or mutate the authority journal. Search ranking is lexical and may miss conceptually related memories that use different words.

Only JSON files in the First Light memories directory are searched. Transcripts and imported originals are deliberately excluded. The output is a local context report for a Sister or a later reasoning component to review; it is not proof that a retrieved record is true or current.

Mission 004C.2 can add a transparent proposal/evaluation loop that records which memory references informed a proposal, while preserving human review for consequential actions.
