# Mission 004B — Luna's Authority Manager

Mission 004B adds a local, inspectable authority and initiative registry to LUNA OS.

## Features
- Separate application-level permissions for each of the ten founding Sisters.
- Safe local actions and revocable grants.
- Approval gates for publishing, messaging, spending, permanent deletion, security changes, system modification, network activity, and sharing private data.
- Explicit blocking of credential access, safeguard bypass, and unknown actions.
- Self-directed goals, independent planning cycles, prioritized agendas, task records, and a hash-chained decision journal.
- Python-standard-library-only JSON persistence.

## Run

~~~sh
python3 luna_authority.py status
python3 luna_authority.py goal --sister Luna --title "Memory intelligence" --purpose "Connect related memories" --next-step "Design a local memory-link index" --priority 5
python3 luna_authority.py reflect
python3 luna_authority.py agenda
python3 luna_authority.py check-action Luna analyze-local
python3 luna_authority.py check-action Luna publish
~~~

The default data directory is ~/.luna_os/authority/. Use --home PATH to select another local directory.

## Grant or revoke safe actions

~~~sh
python3 luna_authority.py permission Ada simulate-local grant
python3 luna_authority.py permission Ada simulate-local revoke
~~~

Approval-required actions cannot be converted into autonomous grants by this interface. Unknown actions are blocked.

## Scope and limitations

This is an application-level policy and planning engine. It does not create operating-system users, grant filesystem or server privileges, run arbitrary commands, connect to the network, publish content, send messages, or spend money. A policy result of autonomous means only that this module permits the action; a separate executor must enforce the policy before performing real work.

The planner turns recorded goals into proposed next tasks. It does not independently invent new factual knowledge or operate as a continuously running AI daemon. Connecting a language model, scheduler, and narrowly scoped tool adapters is a later milestone. Model-generated proposals must be treated as proposals, recorded with provenance, and checked against this policy.

The JSON journal is tamper-evident against accidental or unsophisticated edits, not cryptographically signed against an attacker who can rewrite the entire file. State is readable JSON, not encrypted. Protect the directory and maintain backups.
