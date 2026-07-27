---
title: Verify Docs Against Code
type: playbook
time_estimate: ~2-4h        # per system, for a codebase you did not write
runs: 1
created: 2026-07-27
updated: 2026-07-27 — first run, on the operator's own trading system
---

# Verify Docs Against Code

**Scope:** before writing anything client-facing *about* an existing system — a handover
doc, a README rewrite, an architecture summary, a capability claim — source every factual
claim from the code and the incident record, never from the system's existing
documentation.

**When to use it:** any engagement where you describe a system you didn't build.
Documentation audits, handover packages, onboarding docs, technical marketing copy about
a client's own product.

**When not to:** greenfield work where you wrote the code and the docs together.

> ⚠️ **Client-agnostic by definition.** No client names, domains, credentials, or
> identifying detail.

## Why this is not just "be careful"

A wiki records **decisions**. A decision to *build* something and a decision to *ship* it
read identically in prose — both appear as a confident present-tense description of a
feature. Only the code distinguishes them.

The reason the difference survives is **cost, not carelessness.** Verifying documentation
against code across a large surface needs frontier-model reasoning *plus* file-level
checking, on a corpus that may be tens of thousands of lines and hundreds of pages. That
is expensive enough that it cannot run continuously — so drift accumulates as the default
state of any system whose docs are older than a few months.

Assume it. Do not treat a client's docs as careless; treat them as **un-reconciled**.

**Measured on a real corpus `[obs:2026-07-27]`:** on a 4.5-month-old wiki of 154 living
pages, **45%** had last been touched by a *bulk reorganisation* (>15 files in one commit;
the largest touched 144). So a file's last-modified date records reorganisation, not
verification — it cannot tell you whether anyone has checked the content is still true.
Encouragingly, **29 of 42** high-traffic pages *did* declare their own superseded status
in their opening lines, so the convention works where it's applied; what's missing is any
record of when a claim was last **checked**.

That's what makes this cheap enough to run: tag the checkable claims at write time, then a
script re-checks them. See the claim-tag convention in `wiki/CLAUDE.md` and
`tools/verify_wiki.py` `[code:tools/verify_wiki.py]`.

## The commercial point

**"Audit the docs against the code" is billable scope.** It is real work with a real
cost. Quoting a documentation job as if the existing docs are a reliable input is how a
fixed-price engagement goes underwater — the discovery that half the described features
were never wired in arrives *after* the price is agreed.

Price it explicitly, or quote hourly. Price it into the quote, or quote hourly.

## Prerequisites

- Read access to the source repository, not just the docs
- Access to the incident/postmortem record if one exists — this is the highest-value
  source in the whole exercise
- Agreement on what happens when a claim fails verification (see step 5)

## Steps

1. **Draft from the docs, but mark every claim as unverified.** The docs are a map of
   what to go looking for. They are not evidence.

2. **For every specific claim, find the call site — not the definition.** A module that
   exists proves nothing. The question is always *does anything invoke it.*
   ```bash
   # the definition exists...
   rg "fn read_permissions" src/
   # ...but does anything call it?
   rg "read_permissions\(" src/ --glob '!**/definition_file'
   ```
   A declared interface with zero callers is the single most common false claim. Watch for
   `#[allow(dead_code)]`, `@unused`, `// TODO: wire up`, or a module declared but never
   imported.

3. **For every default or configuration claim, read the fallback.** "It defaults to safe"
   is the claim that is wrong most often, and it is one line to check.
   ```bash
   rg "unwrap_or|getenv|os.environ.get|\?\?" src/ | rg -i "dry|safe|enable|debug"
   ```

4. **For every diagram, trace the branch.** A picture asserts things too, and it gets
   checked less often than a sentence does. Confirm each box exists, each arrow is a real
   call or data flow, and — most missed — that no *shared* step was omitted because it
   sits on both branches.

5. **Cut what doesn't survive; do not soften it.** A hedge ("the system is designed to…")
   reads as a claim to a client and fails the same way in a meeting. Either it is verified
   or it is out. Log what was cut and why — that log is often the most valuable thing you
   hand back.

6. **Record the sourcing rule next to the artifact**, so the next person to edit it does
   not quietly reintroduce doc-sourced claims.

## Gotchas

| Gotcha | Fix |
|---|---|
| A module exists, compiles, and is described in detail — but nothing calls it | Search for call sites, not definitions. Dead-code annotations are the tell. |
| "Defaults to the safe value" | Read the actual fallback expression. An unset env var resolving to `false` may mean *unsafe*. |
| Diagrams inherited from the docs | Trace every branch. Look hardest for steps common to **all** branches — those get dropped from diagrams most often. |
| The real safety property is at a different layer than documented | Process-level vs per-item configuration are easy to conflate. Find where the value is actually consumed. |
| Verifying feels done because the syntax checked | Well-formed XML/JSON/YAML says nothing about whether the content is true or renders correctly. Validate the *claim*, not the *format*. |
| The incident record is buried | Ask for it explicitly. Postmortems are dated, specific, and were written under pressure to be accurate — the most trustworthy prose in any repo. |

## Time estimate

| Phase | Realistic |
|---|---|
| Orient — repo layout, entry points, where truth lives | ~0.5h |
| Claim-by-claim verification | ~1-2h per major subsystem |
| Rewrite + cut log | ~1h |
| **Total** | **~2-4h per system** |

Scales with the number of *claims*, not with LOC.

## Run history

_A playbook is proven by repetition, not by being written._

| Date | Project | Notes / what changed |
|---|---|---|
| 2026-07-27 `[obs:2026-07-27]` | (first run) | First run, on the operator's own system. **Three of three** doc-sourced claims failed: an advisory module with zero call sites described as running every tick; a "defaults to dry-run" claim where the unset env var resolved to live; and both panels of an architecture diagram. All verified claims came from code or the numbered postmortem register. Cost mechanism identified — see the "why" section above. |
