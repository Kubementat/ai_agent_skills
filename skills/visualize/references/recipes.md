# Visualization Recipes by Mode

Each recipe: which panels to draw. Pick 2–3; every panel teaches exactly one idea.
Order panels as a story: **what → how → where things stand / why it matters**.

## session-recap — "what have we done this session?"

Data source: your own conversation history. Distill, don't quote.

1. **Goal card row** (cards): initial goal, key outcomes, deliverables produced.
2. **Phase timeline** (flowchart LR): the session as 3–8 phases —
   `Explore → Design → Implement → Test → Fix`, with one-line labels per phase.
   Mark skipped/failed steps with edge labels like `-->|"dead end"|`.
3. **State cards**: `ok` (done), `warn` (in progress), `bad` (open questions / blockers).
4. Optional: decision tree (flowchart TB) of the 2–4 non-obvious decisions made and why.

Badges under the title: time span, files changed count, commits made (if any).

## git-repo — "explain this repository visually"

Data source: `git_overview.py` JSON. Map fields to panels:

1. **Repo identity** (badges): commit count, age (`first → last`), branch, tracked files.
2. **Branch topology** (flowchart LR/TB): main branches and their relationships from
   `branches[]` + `graph`. One node per branch with last-date label; edges for merges you
   can infer. Skip long-dead one-off branches or group them in one faded subgraph.
3. **Activity** (xychart-beta bar): `activity_weekly` — collapse older than ~26 weeks
   into monthly buckets to keep ≤15 bars.
4. **Who commits** (pie): `contributors[]`, lump the tail into "other".
5. **Hot spots** (cards with `bad`/`warn` borders): `hot_files[]` with commit counts —
   teaches where the action/churn is.
6. Optional: `top_level_dirs` as cards (name = dir, big number = file count).

For "understand this repo" questions, lead with an architecture panel: infer 4–8
components from `top_level_dirs` + file types and draw the data flow between them.

## codebase — "how is this built / how does X work"

1. **Component map** (flowchart): directories/modules as boxes, arrows = dependencies
   or request flow. Label arrows with the protocol/interaction ("imports", "HTTP", "queue").
2. **One happy path** (flowchart LR or sequence if the user asked "how does X work"):
   entry point → handlers → storage, 5–9 nodes.
3. **Anatomy** (cards): entry points, config, tests, infra — one card each with 1 line.

## concept — "teach me X graphically"

Default to analogy-first, minimal jargon:

1. **Analogy card** (plain card, full width): "X is like …" one-liner.
2. **Core mechanism** (flowchart LR): 4–7 nodes showing what actually happens.
3. **Steps** (`.steps` cards, numbered): the procedure or mental model in order.
4. Optional teaching devices, pick what fits:
   - Comparison table: `table` with columns (aspect, option A, option B).
   - Do/Don't: two cards, `ok` and `bad` borders, one list each.
   - Before/after: two subgraphs in one flowchart, side by side.
   - Timeline (xychart or flowchart TB) for history/evolution questions.
