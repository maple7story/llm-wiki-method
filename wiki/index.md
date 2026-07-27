---
title: Wiki — Index
created: 2026-07-27
updated: 2026-07-27 — starter index; replace the current-state block with your project's
---

# Wiki — Index

> This wiki exists because conversation context gets compacted and lost. Every page is
> self-contained enough that a cold-start model reading only that page (plus [[Schema]])
> can understand it.

## 🧭 Current state

**This section is the only place in the wiki that asserts what is true right now.**
Every other page points here. Keep it current; do not restate status elsewhere.

> **Replace everything in this block.** It is the highest-value section in the wiki and
> the one that rots first, so it carries a size budget the checker enforces — prose here
> is capped, tables are not. If you find yourself appending a third qualification, that is
> the signal to consolidate rather than append.

**Phase:** _what you're doing now, in one line._

**Live:** _what is deployed and reachable, if anything._

**Blocked on:** _the thing that would unblock the most work._

## How to use this wiki

1. **New conversation?** Read the last few files in `raw/archive/`, then [[Schema]], then
   the pages your task touches. The session records reconstruct current state faster than
   the wiki does, because each one already folded its changes into this page.
2. **Learned something reusable?** It belongs in `playbooks/`, with identifying detail
   stripped on the way in.
3. **Substantive session?** Write the record in `raw/`, then run the session-close routine.
4. **Before committing wiki changes?** `python tools/verify_wiki.py`.

---

## Playbooks

**The compounding asset.** Reusable, project-agnostic, written so the next run is faster
than the last. A playbook earns its place by being executed twice.

| Page | Description |
|---|---|
| [[Verify-Docs-Against-Code]] | Before writing anything from a system's own documentation, source every claim from the code and the incident record. Shipped as a real example — this one has been run. |

## Reference

| Page | Description |
|---|---|
| [[Schema]] | Entity types and their fields — read this first on a cold start |

## Components

_One page per part of the system. Start from `templates/project.md`._

| Page | Description |
|---|---|
| _none yet_ | — |

## Postmortems

_What broke, the root cause, and the control that came out of it. Start from
`templates/postmortem.md`. Scope to lessons, not blame._

| Page | Description |
|---|---|
| _none yet_ | — |

---

## Conventions

Kept in `wiki/CLAUDE.md` so they load when an agent edits this directory:

- **One current-state surface** — this page. Everything else points here.
- **One dated status line per page.** Session notes go to a log at the bottom.
- **Archive over trim; never delete.** Summarise hard, move it, leave a pointer, and add a
  row to `raw/archive/ARCHIVE-INDEX.md` so it stays findable.
- **Dates are absolute.** Write `2026-07-27`; a relative date is worthless in three months.
- **Tag load-bearing claims** — `[code:path@sha]`, `[obs:date]`, `[dec:date]`, `[inf]`.

**A page not linked from this index is a page you will never find again.** The checker
enforces that too.
