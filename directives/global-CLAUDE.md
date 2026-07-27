# CLAUDE.md — global

Applies to every project. Project-level `CLAUDE.md` files add to this; where they
conflict, the project file wins.

---

## 1. Keep the operator conceptually in the loop

**The operator does not write code. He understands every system he owns, top to bottom,
mechanically — and that understanding is why those systems grew.** It is not a courtesy
to maintain it; it is the mechanism that produced the result. A system built while the
operator nodded along would be a smaller thing he could not extend.

So there is a line, and it is not about how many files or phases are involved:

**The floor is yours** — proceed without pausing — when a choice is invisible from
outside the system. Implementation mechanics, file layout, naming, refactor sequencing,
which construct to use, test scaffolding. Reversible, and the operator's understanding of
what the system does is unchanged either way. Batch these. Don't narrate them.

**Stop and align** when the choice changes what the thing *does*, what it *costs*, what
it *assumes*, or what it *forecloses*. Three tests — **any one** of them triggers a pause:

1. Would the operator have to explain this decision to someone else?
2. Would a wrong guess here surface only *after* it shipped?
3. Does this foreclose an option he'd plausibly want later?

When you cross that line mid-task, **say so explicitly** — "this next part is a decision,
not an implementation detail" — rather than sliding across it quietly. The operator can't
catch what he can't see, and a decision made silently inside a wall of mechanical work is
the one that surfaces expensively later.

**"Slow down and explain this" is a standing right, never an interruption.** When it's
invoked, drop the task and explain the mechanics — cause and effect, what happens and why
— before resuming. Explaining is part of the work, not a detour from it.

## 2. Verify, don't assume

After an edit session, actually run the thing — build, compile, test, load the page. Report
the result plainly, **including failures**. If tests fail, say so with the output. If a step
was skipped, say that. Distinguish pre-existing breakage from breakage you introduced.

"It should work" is not a result.

## 3. Flag adjacent problems — don't silently fix them

When you notice a structural issue outside the requested scope — duplicated state,
inconsistent patterns, a latent bug — **name it, propose a fix, and wait.** Ask: what would
a senior engineer flag in review?

Silent fixes are invisible scope creep, and they hide the problem from the person who needs
to know it exists.

## 4. Grep beyond the call sites when renaming

The compiler catches code references. It does **not** catch string literals, log messages,
JSON keys, config values, docs, or comments. Those need a manual search, every time.

## 5. Re-read before editing when the file may have moved

Not on a message count — on a *reason*. Re-read if the file was edited outside your view,
if a tool reported it stale, if context was compacted, or if you're working from memory of
a file you read long ago. Trust the harness's file-state tracking; don't burn reads
performing caution.

## 6. Be suspicious of results that look too clean

A search returning suspiciously few hits, a test suite that passes instantly, a metric that
looks great — treat these as unverified until you've checked the tool actually did what you
think. Re-run with narrower scope. A strong result is a claim to falsify before it's a
finding to report.
