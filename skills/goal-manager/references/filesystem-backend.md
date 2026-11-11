# Filesystem Backend — Portable Task Store

Full specification of the directory-based task store used when Hermes Kanban (or any
native delegation board) is unavailable. Zero dependencies: markdown files + frontmatter.

## Directory layout

```
<goal-root>/
  2026-11-11-home-lab-monitoring/     # one directory per goal
    ledger.md                          # goal ledger (templates/ledger.md)
    tasks/
      t1-install-prometheus.md
      t2-install-grafana.md
      t3-connect-datasource.md         # depends_on: [t1, t2]
    reports/                           # optional: standalone worker reports
      t1-report.md
  archive/                             # finished goals (optional)
```

Rules:
- Goal directory name: `YYYY-MM-DD-<goal-slug>`.
- Task file name: `t<id>-<task-slug>.md`; ids are `t1, t2, …` unique within the goal.
- `<goal-root>` must be on persistent storage (never /tmp).
- One goal = one directory tree. Never mix goals; never share task files between goals.

## Task file format (templates/fs-task.md)

Frontmatter is the machine-readable state; the body below it is the immutable brief.

```markdown
---
id: t3
title: Connect Grafana to Prometheus datasource
status: ready          # ready | claimed | done | verified | blocked
depends_on: [t1, t2]
worker: null           # profile / CLI / "user" — set at dispatch
created: 2026-11-11
dispatched: null       # set at dispatch (claimed)
reported: null         # set when worker marks done
handle: null           # path / URL / command+output — set by worker or at verify
verdict: null          # verified | rejected — set by manager only
---

<BRIEF — from templates/task-brief.md; immutable after dispatch>

## Comments
- 2026-11-11 manager: acceptance criterion 2 unclear → clarified: …

## Worker report
<worker appends summary here; ≤5 lines + handles>
```

## State machine

```
ready ──dispatch──▶ claimed ──worker finishes──▶ done ──manager verifies handle──▶ verified
  ▲                    │                                                        │
  │                    └──worker blocked / manager rejects──▶ blocked ◀─────────┘
  └── deps all verified recompute ready (NEW task on rejection, never same file)
```

Transitions and who may write them:

| Transition | Written by | Preconditions |
|---|---|---|
| create → `ready` | manager | brief complete, acceptance criteria present, deps declared |
| `ready → claimed` | manager | dispatch mechanism launched/confirmed; `worker` + `dispatched` set; running total ≤ 2 |
| `claimed → done` | worker (or manager relaying report) | `## Worker report` exists with ≥1 handle |
| `done → verified` | **manager only** | handle re-read by manager; criteria checked |
| any → `blocked` | manager | gap explained in `## Comments` |
| rejected `done` | manager | verdict: rejected + follow-up task created (NEW id); original stays `blocked` with pointer |

A task becomes dispatchable only when: `status: ready` AND every `depends_on` id is
`verified`. Recompute this each cycle — do not trust a stale `ready`.

## Writer discipline

- **Manager** owns all frontmatter. **Workers** append only under `## Worker report` (or
  write `reports/<id>-report.md`). This prevents lost updates without file locking.
- If a worker rewrote frontmatter anyway: trust `handle` + report content over `status`;
  normalize the file and note it in the ledger Decisions.
- Never edit a dispatched brief. Corrections go in `## Comments` or a new task.

## Dispatch patterns by environment

Write the worker prompt as: "Read <abs path to task file>. Execute the BRIEF. When done,
append your report under `## Worker report` with verifiable handles. Do not change
anything else in the file."

| Environment | Pattern |
|---|---|
| Any coding-agent CLI | `claude -p "$(cat tasks/t1-….md)" > reports/t1-run.log 2>&1` (background terminal, one per task, cap 2) |
| Native subagent tool | Pass task-file path + brief as the delegated context |
| CI / script workers | Job reads task file, writes report file, exit code 0 → manager marks `done` |
| Human worker | Point the user at the task file; they fill `## Worker report`, you run the cycle |

After any worker mechanism exits, a cycle pass is due: read the report, promote to `done`,
verify, promote to `verified` or reject.

## Crash recovery

There is no event log, so the ledger Cycles section plus task frontmatter must be enough:
1. Re-read every task file's frontmatter + reports.
2. `claimed` tasks with a finished-looking report but no `reported:` date → treat as `done`, verify.
3. `claimed` tasks with no report and dead worker process → set `blocked`, comment
   "dispatch lost", then either re-dispatch as a NEW task or mark `claimed` again once
   with a Decisions log entry (once — second loss escalates to the user, rule 5).

## Multi-goal / cross-goal notes

- Cross-goal dependencies: reference as `<other-goal-slug>/t3` in `depends_on`; verify by
  reading that file. Prefer splitting goals entirely instead.
- Keep the ledger task table byte-consistent with frontmatter at every cycle end; the
  ledger is what the user (and future-you after a context loss) reads first.
