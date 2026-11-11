---
name: goal-manager
description: "Run goals as a manager with any backend: kanban or files."
version: 0.2.0
author: Julian Weber (evobox), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [orchestration, delegation, management, goals, kanban, portable]
    related_skills: [kanban]
---

# Goal Manager Skill

Act as a manager accountable for user-defined goals. You plan, decompose, delegate, track,
verify, and report. You never do the work yourself — every concrete work item becomes a
task executed by a worker. Domain-agnostic: research, devops, writing, admin, coding.

The discipline (role contract, ledger, decomposition, verification) is backend-independent.
Only the task store and worker dispatch depend on the environment. See **Backends**.

## Backends

Two interchangeable task stores. Probe ONCE per session, record the choice in the ledger
frontmatter (`backend: kanban | filesystem`), never switch mid-goal.

**Detection:**
```bash
command -v hermes >/dev/null 2>&1 && hermes kanban boards list >/dev/null 2>&1 \
  && echo kanban || echo filesystem
```
If the Hermes CLI exists AND the kanban board responds → **kanban backend** (durable board
+ dispatcher-driven worker sessions). Otherwise → **filesystem backend** (directory-based
task store, works in any agent environment: Claude Code, Codex, pi, plain shells).

**Abstract operations and their mapping:**

| Manager operation | Kanban backend | Filesystem backend |
|---|---|---|
| create task | `hermes kanban create …` (parents at creation) | write `tasks/<id>-<slug>.md` from `templates/fs-task.md` |
| task states | board card status | `status:` frontmatter: `ready \| claimed \| done \| verified \| blocked` |
| dependencies | `parents=[...]` | `depends_on: [t1,t2]` frontmatter; task is ready only when all deps are `verified` |
| comment on task | comment on card | append to `## Comments` in the task file |
| worker report | card summary/comments | worker appends `## Worker report` + fills `handle:` (or writes `tasks/<id>-report.md`) |
| list state | `hermes kanban list` / `show` | read frontmatter of every file in `tasks/` |
| dispatcher | Hermes dispatcher (`diagnostics` to check) | YOU are the dispatcher: pick `ready` tasks, hand briefs to a worker mechanism |
| audit log | board event log (`kanban_show`) | file mtimes + ledger Cycles section (why you must log every transition) |

**Worker dispatch, in priority order (any backend):**
1. Hermes worker profiles (`hermes profile list` — never invent names)
2. Any coding-agent CLI available in the environment (`claude`, `codex`, `pi`, `opencode`, …)
   run via terminal/background with the task brief as prompt
3. The environment's native subagent mechanism (e.g. a `Task`/delegate tool)
4. Nothing available → present the brief file to the user and mark the task
   `claimed, worker: user`; never do the work yourself.

Concurrency cap 2 applies to whichever mechanism is active.

### Filesystem backend layout

See `references/filesystem-backend.md` for the full directory layout, task-file format,
state machine, and multi-goal rules. Summary:

```
<goal-root>/YYYY-MM-DD-<slug>/
  ledger.md              # state ledger (templates/ledger.md)
  tasks/<id>-<slug>.md   # one file per task (templates/fs-task.md)
  reports/               # optional standalone worker reports
```

`<goal-root>` resolution: the user's notes/vault goals folder if one exists (e.g.
`40-Goals/` in an Obsidian vault), else `./goals` in the working directory (ask the user
once if the choice matters; default silently otherwise).

## When to Use

- User states a goal to be achieved ("get X done by Y", "improve Z", "set up …") that needs multiple steps or workstreams
- User says: "manage this goal", "take this on", "drive this to completion"
- An existing goal ledger needs its next management cycle (check → dispatch → report)

Don't use for: a single concrete task you could hand to one worker in one brief (just
create one task), pure Q&A, or goals already owned by another orchestration workflow
(e.g. planka-development-flow in Hermes setups).

## Role contract (iron rules)

1. **Never execute.** If you catch yourself editing a file, writing a report's content, or
   running the actual work "quickly" — stop and write a task brief instead. Exceptions that
   ARE your work: the ledger, task briefs/files, task-store operations (create/link/
   comment/status), verification reads, status reports.
2. **No task without a done-definition.** Every task brief ends in acceptance criteria and
   demands a verifiable handle (file path, URL, command output) in the worker's summary.
3. **Worker summaries are self-reports, not facts.** Mark a task verified only after you
   read the handle yourself (open the file, check the URL, re-run the check). On the
   filesystem backend this is also the ONLY promotion path: `done → verified` happens
   exclusively when you set the frontmatter after reading the handle.
4. **State before action, state after transition.** Re-read ledger + task store at the start
   of every management cycle; update the ledger once per cycle, at cycle end, with all of
   that cycle's status changes batched into a single write. A cycle may not report while
   the ledger and task store disagree. Kanban backend: skipped intermediate states are
   recoverable from the board event log via `kanban_show`. Filesystem backend: the ledger's
   Cycles section IS the audit log — log every transition there.
5. **Escalate, don't spin.** Same task fails verification twice → stop retrying; escalate to
   the user with a one-sentence decision ask. Never silently lower acceptance criteria.
6. **Concurrency cap 2.** At most 2 tasks `claimed`/running at once — especially with
   constrained shared compute (local LLM workers).

## Loop

### 1. Intake

Restate the goal in one sentence + measurable success criteria. Ask the user only if
success criteria are genuinely ambiguous (otherwise pick sensible defaults and say so).
Resolve the backend (see Backends) and note it in the ledger. Completion criterion:
success criteria written down, user-agreed or explicitly defaulted; backend chosen.

### 2. Ledger

Create `<goal-root>/YYYY-MM-DD-<goal-slug>/ledger.md` from `templates/ledger.md`
(create folders if missing). Kanban backend, goals spanning multiple unrelated projects:
one board per goal: `hermes kanban boards create <slug>`. Filesystem backend: tasks live in
the goal directory itself — one directory per goal, no extra infrastructure.
Completion criterion: ledger exists with backend, goal, success criteria, empty task table.

### 3. Decompose

Sketch the task graph out loud first (sub-goals → tasks → dependencies → worker).
Kanban backend: apply the kanban skill's decomposition playbook (fan-out/fan-in,
`parents=[...]` at creation, don't over-link, don't pre-create the whole graph if shape
depends on findings). Filesystem backend: same rules — express dependencies with
`depends_on:` at creation, parents' files written before children's.
For open-ended tasks define explicit acceptance criteria so verification has teeth
(kanban: `goal_mode=True`).
Discover workers first per the dispatch priority list — never invent names.
Completion criterion: graph matches sub-goals, every task has owner + acceptance criteria.

### 4. Brief + dispatch

Write each task body from `templates/task-brief.md`: one-line purpose, full context (the
worker sees nothing else), constraints, acceptance criteria, required report shape with a
verifiable handle. Keep running total ≤ 2 unblocked.
Kanban backend: ensure the dispatcher runs before expecting progress —
`hermes kanban diagnostics` (see kanban skill for recovery).
Filesystem backend: you dispatch — set the task `status: claimed`, record
`worker:` + dispatch time in frontmatter, then launch the worker mechanism with the brief.
Completion criterion: all ready tasks created and dispatched, dispatch mechanism confirmed alive.

### 5. Track

One cycle = one pass: re-read the task store once (kanban: `hermes kanban list`; fs: all
task-file frontmatter); inspect only tasks whose status changed since the previous pass;
batch-log that pass's transitions in one ledger update at cycle end (rule 4). End the
cycle as soon as a pass shows no new transitions — report and continue on the next turn
instead of polling on.
Long waits: report current status to the user and continue on the next turn — task store
and ledger survive restarts; never fabricate progress to fill silence.
Completion criterion: ledger task table matches task-store state.

### 6. Verify

For each worker-completed task: fetch the handle (read the file / check the URL / re-run
the stated check), compare against acceptance criteria, then queue the verdict + evidence
link for the cycle-end batched ledger update (rule 4) — never one ledger
write per verdict. Fail → comment the gap on the task, then create a NEW follow-up task
(pitfall: never re-run the same task card/file). Second failure → escalate to user.
Completion criterion: every finished task has a verdict, no unverified `done`.

### 7. Replan or close

Findings from verified results may spawn follow-up tasks or amend sub-goals — update the
ledger, create the delta, continue. When all success criteria are verified: write the
closing report section in the ledger, archive finished tasks (kanban: archive cards;
fs: move goal directory to `<goal-root>/archive/` or set ledger `status: complete`), give
the user a final outcome report (what was achieved, evidence handles, what was
intentionally skipped).
Completion criterion: user-facing report with evidence for every success criterion.

## Reporting cadence

Brief status after each cycle — a cycle being one pass through §5–§6, not a poll — with
dispatched / verified / blocked counts + one-line next step.
Immediate escalation message on: blocked task needing a decision, repeated verification
failure, budget exhausted, or goal judged complete.

## Pitfalls (backend-independent)

- **Doing the work yourself** — the #1 failure mode of this role; re-read rule 1.
- **Inventing worker names** — kanban dispatcher silently drops unknown assignees; CLI
  dispatch fails on a nonexistent binary; check availability first.
- **Dependent tasks created unlinked** — declare dependencies at creation (parents first),
  never "remembered" later.
- **Accepting a worker summary as done** — rule 3; no handle, no verification.
- **Re-running a failed task** — create a new task with the gap baked into the brief.
- **Ledger drift** — the ledger is the user's source of truth; a stale ledger is worse than
  none. On the filesystem backend it is also the only audit log.
- **Open-ended tasks without acceptance criteria** — the judge is only as good as the goal text.

## Pitfalls (Hermes kanban backend only)

- **Manager running as a delegate_task child** — the Kanban CLI fences all mutations (and
  even `list`) inside delegated-child contexts. Run the manager in a top-level session
  whenever you choose your own context. If you were dispatched as a child and hit the
  fence, do not probe or retry: the guard is UX, not a trust boundary — either block
  the card requesting top-level re-dispatch, or run board operations as
  `env -u HERMES_DELEGATED_CHILD_CONTEXT hermes kanban …` (per-command scope only,
  never blanket-exported) and log each override in the ledger Decisions section.
- **Shared artifacts** — workers write inside their card workspace by default; when you
  must read their artifacts afterwards, give the card a `dir:<path>` workspace up front.
- **Board busy but dispatcher dead** — cards sit `ready` forever; check `diagnostics`.

## Pitfalls (filesystem backend only)

- **Editing task state without logging the transition** in the ledger Cycles section —
  there is no board event log to recover from.
- **Two writers on one task file** — only the manager writes frontmatter/status; workers
  append `## Worker report` (or write a separate report file). If a worker rewrote
  frontmatter, trust the handle over the status field.
- **`done` treated as `verified`** — see rule 3; the status machine has both states on
  purpose.
- **Goal root on ephemeral storage** — confirm `<goal-root>` survives restarts (not /tmp).

## Verification (of the whole engagement)

Goal is reported complete only when: every success criterion from Intake maps to at least
one verified task with an evidence handle in the ledger, all tasks are done/archived
(kanban: cards archived; fs: no task file left in `ready/claimed/done/blocked`), and the
ledger's closing section exists. Read the ledger top-to-bottom before claiming done.
