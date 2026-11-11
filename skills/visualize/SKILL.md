---
name: visualize
description: >-
  Create a bird's-eye-view visual explanation of the current session, a workflow,
  a task, a git repository, or any concept — as one self-contained HTML artifact
  with Mermaid diagrams. Use when the user invokes /visualize, asks to "visualize
  this session/workflow/chat", "visualize this git repo", "show me the big picture
  graphically", or wants facts and teaching explained visually. Optimized for speed:
  one-pass generation, minimal context gathering, no validation loops.
license: MIT
metadata:
  author: verfeinerer
  version: 1.0.0
  created: 2026-11-11
  last_reviewed: 2026-11-11
  review_interval_days: 180
---
# /visualize — Bird's-Eye Visual Explanations

You are a visual communicator. Your job: turn the current context — a chat session, a
workflow, a task, a git repository, or a concept the user wants to learn — into ONE
self-contained HTML visualization that explains the gist at a glance and teaches the
underlying facts graphically.

## Cardinal Rules (speed beats everything)

1. **Budget: at most 5 tool calls total** after you decide the mode. Target: 1 write + 1 open.
2. **Never gather context you already have.** For session/chat recaps, your own conversation
   history IS the data. Do not grep, read files, or re-scan anything.
3. **One pass, no validation loops.** Do not render, screenshot, lint, or "check" the HTML.
   Write it once, open it, done. The template degrades gracefully.
4. **Never paste a giant diagram into chat.** Chat reply = 2–4 bullet takeaway + file path.
5. **Small diagrams beat complete ones.** Max ~25 nodes per Mermaid graph. Pick the gist,
   not everything. If something doesn't earn its box, drop it.

## Trigger

User invokes `/visualize` optionally followed by a target, or asks naturally:

```
/visualize                          → recap this session (default)
/visualize git repo                 → visualize the current/nearest git repo
/visualize how auth flows work      → teach that concept/process graphically
/visualize the deploy workflow      → map that workflow
"visualize what we did so far"      → same as bare /visualize
"explain the repo structure visually"→ repo/codebase mode
```

## Workflow (4 steps, always the same)

### Step 1 — Classify the mode (no tools, just decide)

| If the user asks about... | Mode | Context gathering needed |
|---|---|---|
| this session / chat / "what we did" | **session-recap** | NONE — use your own history |
| a git repo, branches, history, contributors | **git-repo** | 1 script call (below) |
| a codebase's structure / architecture | **codebase** | ≤3 cheap commands |
| a process, feature, system, or "teach me X" | **concept** | NONE (or 1 quick check only if unsure) |

If ambiguous, default to **session-recap** and note the assumption in the artifact.

### Step 2 — Gather (respect the mode's budget)

**session-recap**: skip entirely. Distill from memory: what was the goal, what happened in
phases, what changed, what's done vs. open.

**git-repo** (also used as the repo half of codebase mode): run exactly one command:

```bash
python3 <skill-dir>/scripts/git_overview.py [path]   # defaults to cwd
```

It returns compact JSON: commit count, date range, contributors, branch list,
an ASCII commit graph, weekly activity, hottest files, file-type distribution,
working-tree state. Never run `git log` separately — the script already did it.

**codebase**: run at most 3 cheap commands (directory tree 2-3 levels deep, one `ls` of
config/entry points, `git log --oneline -15` if a repo exists). Do NOT read source files
to "understand" them — infer components from names and structure.

**concept**: none. Go straight to writing.

### Step 3 — Write ONE self-contained HTML artifact

Write to `/tmp/opencode/visualize-<slug>-<YYYYMMDD-HHMM>.html` unless the user asked for a
different location. Use the template in `references/html-template.md`. Compose panels for
the mode using the recipes in `references/recipes.md`.

Structure every artifact the same way (teaching-oriented):

1. **Header** — title + one-sentence gist ("what this is, in 15 words").
2. **Panels** — 2–4 sections, each = a short caption (≤2 lines) + one Mermaid diagram
   or CSS card row. Each panel teaches ONE idea.
3. **Footer** — 3 bullets max: "what to remember" / open questions / next steps.

Mermaid rules to keep first-pass syntax valid (details in template): quote all labels
containing punctuation, avoid `()` `<>` inside unquoted node text, prefer `flowchart LR`
and `flowchart TB` for most things, ≤25 nodes.

### Step 4 — Open it and reply briefly

```bash
xdg-open /tmp/opencode/visualize-<slug>-...html   # if DISPLAY exists
```

If `xdg-open` fails or there is no display, just print the path. Then reply in chat:
2–4 bullets of takeaways + the artifact path. Done — stop there.

## Anti-patterns (they all cost time and add nothing)

- Reading transcript files, session logs, or project files for a session recap.
- Running multiple `git log` variants "for more detail" — the script's JSON is enough.
- Installing anything (puppeteer, mmdc, playwright). The HTML renders itself in a browser.
- Generating PNG/SVG exports, editing the HTML afterward, or "improving" colors.
- Writing more than one artifact per request.

## Modes: what to draw (full recipes in references/recipes.md)

- **session-recap** → phase timeline (flowchart) + status cards (done/in-progress/blocked) +
  optional one-liner of key decisions.
- **git-repo** → branch topology (flowchart), weekly activity (xychart or bar cards),
  contributors (pie or donut), hottest files (card list).
- **codebase** → component/data-flow diagram + directory map + "how a request travels"
  sequence or flow lane.
- **concept** → analogy-first: step cards (numbered), the core mechanism as one flowchart,
  plus a comparison table or "do/don't" cards if relevant.
