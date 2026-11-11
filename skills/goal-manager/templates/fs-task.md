---
id: t<N>
title: <imperative one-liner>
status: ready          # ready | claimed | done | verified | blocked
depends_on: []         # task ids that must be `verified` before this is dispatchable
worker: null           # profile / CLI / user — set at dispatch
created: YYYY-MM-DD
dispatched: null
reported: null
handle: null           # path / URL / exact command+output — set by worker at done
verdict: null          # verified | rejected — manager only, after reading the handle
---

# Task: <imperative one-liner>

## Purpose
<why this task exists; which sub-goal it serves>

## Context (self-contained — the worker sees nothing else)
<goal summary, relevant facts, file paths, prior findings, constraints>

## Acceptance criteria
- [ ] <checkable criterion>
- [ ] <checkable criterion>

## Report shape (required)
Summary (≤5 lines) + a VERIFIABLE HANDLE for every claim: file path, URL, or exact
command + output excerpt. Claims without handles will be rejected at verification.

## Comments
<!-- manager: gaps, clarifications, rejections. Newest last. -->

## Worker report
<!-- worker: append ONLY here. Do not modify frontmatter or the brief. -->
