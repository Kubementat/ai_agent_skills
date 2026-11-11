---
type: goal-ledger
status: active   # active | blocked | complete | abandoned
created: YYYY-MM-DD
owner: <user>
manager: <agent profile>
backend: kanban        # kanban | filesystem (probed at intake; never switch mid-goal)
board: <kanban board slug>   # kanban backend only; omit for filesystem
goal_dir: <path>             # filesystem backend: directory holding ledger.md + tasks/
---

# Goal: <one-sentence goal>

## Success criteria (from intake)
1. <measurable criterion>
2. ...

## Sub-goals
- SG1: <sub-goal> — status

## Task ledger
| Task id | Task title | Sub-goal | Worker | Status (ready/claimed/done/verified/blocked) | Verdict | Evidence handle |
|---|---|---|---|---|---|---|
| t1 | ... | SG1 | default | done | verified | path/url |

## Decisions
- YYYY-MM-DD: <decision + reason>

## Cycles
### Cycle 1 — YYYY-MM-DD
Dispatched: … · Verified: … · Blocked: … · Next: …

## Closing report
(only when complete)
- Outcome per success criterion + evidence
- Intentionally skipped / deferred
