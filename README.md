# The LLM Wiki Method

**A persistent project memory that coding agents read at session start and tend at session
close — plus the script that checks whether any of it is still true.**

This is a working method, not a theory. It came out of four and a half months of building
and operating a production system almost entirely through LLM direction, and out of the
specific ways that goes wrong when you don't have something like this.

**Everything here is the real thing**, not a sanitised illustration: the actual standing
instructions, the actual session-close routine, the actual checker with its actual tests.
The only things removed are the contents of the private project it grew up in.

---

## The problem it solves

If you direct coding agents on anything larger than a weekend project, you will hit these
four failures. They're structural, not the fault of any particular model:

1. **You re-explain your project every session.** Context windows end. The next session
   starts blank, and you spend your first twenty minutes rebuilding shared understanding
   you already paid for.

2. **The model re-derives decisions you already made — differently.** You settled on an
   approach three weeks ago for reasons that were good. A fresh session doesn't know that,
   picks a reasonable-sounding alternative, and now your codebase has two patterns for one
   job. Nothing errored. Nobody noticed.

3. **You lose the *why*.** The code records what you did. It doesn't record the three
   approaches you rejected or the constraint that killed them. That reasoning is the
   expensive part, and it evaporates when the conversation does.

4. **You gradually stop understanding your own system.** This is the real risk, and the one
   people don't talk about. If the model holds all the context and you hold none, you can't
   evaluate its output — you can only accept it. That's the road to a codebase you own but
   cannot reason about.

The wiki addresses all four, but **#4 is the point.** The method exists to keep conceptual
mastery with the human while delegating implementation to the model.

---

## Four layers

Standing instructions are split by **how durable they are**, not by topic. A rule about how
to verify work outlives any codebase; a rule about which shell quirk to avoid does not.
Keep them in one file and you edit the durable ones every time the disposable ones change.

| File | Scope | Holds |
|---|---|---|
| `~/.claude/CLAUDE.md` | every project | Judgment that survives any codebase — verification discipline, when to stop and ask, flag-don't-silently-fix |
| `<project>/CLAUDE.md` | one project | What this repo is, the stack, the invocations that actually work, the hard rules specific to it |
| `<project>/wiki/CLAUDE.md` | one directory | Loads only when the agent touches the wiki: keep-clean conventions and the claim-tag syntax |
| `memory/*.md` | accumulated | One fact per file, written when learned. An index loads at start; the rest are pulled by name |

The wiki sits underneath all four.

---

## Three principles

### 1. Write for a cold-start reader

Every page must be understandable by someone — or something — with **zero prior context**,
reading only that page plus the schema. No "as discussed," no "the usual approach," no
pronouns pointing at last week's conversation.

This feels redundant while you write it. It is the entire value when you read it back in
two months.

### 2. One current-state surface

**Exactly one page says what is true right now.** Every other page describes its own
subject and points there for status.

Without this you get the most corrosive failure available: three pages each confidently
asserting a different current state, and no way to tell which is stale. A model reading
them will pick one — usually the wrong one, and always without telling you.

Corollaries that keep it from decaying:
- **One dated status line per page.** Session notes go in a log at the *bottom*.
- **Never stack status banners.** A page with three dated banners has no current state.
- **Archive, don't delete.** Summarise hard, move it, leave a pointer.

### 3. Promote decisions from one-off to doctrine

| Tier | What it is | Where it lives |
|---|---|---|
| **Session note** | A choice made once, in passing | Session log at the bottom of the relevant page |
| **Decision** | A deliberate call with a rationale | `wiki/decisions/` |
| **Doctrine** | A standing rule governing future work | The layered `CLAUDE.md` files above |

**Promotion criterion: you've made the same call twice, or getting it wrong cost you
something.** Promoting too eagerly produces a rulebook nobody reads. Demotion is real too —
a doctrine that stops being true gets rewritten, not quietly ignored.

---

## The loop

```
SESSION START  ->  read the last few archived session records, then the pages the task touches
     |
     v
     WORK  ->  the wiki is the source of truth for decisions already made
     |
     v
SESSION CLOSE ->  update current state, log what changed, extract playbooks, run the checker, commit
```

**Read the session records, not the whole wiki.** Each record already folded its own changes
into the index, so the last handful reconstructs current state faster than the wiki does —
and they carry the reasoning, not just the outcome.

**Tend at close.** A session that ends without it has spent context that never comes back.

---

## What four and a half months measured

Every number below was measured on the corpus, not recalled.

| | |
|---|---|
| **3 of 3** | Claims drafted from the wiki that **failed** when checked against the code. One described a module as running every tick; it has zero call sites. It compiles. It has never run. |
| **45%** | Living pages whose last touch was a **bulk reorganisation** (>15 files at once; the largest moved 144). File dates therefore record reorganisation, not verification. |
| **1–2 weeks** | Recurrence interval of status-banner regrowth, across **nine** dated cleanup passes. |
| **29 of 42** | High-traffic pages that **did** declare their own superseded status with a pointer to the archived original. This convention works and is kept unchanged. |

**The root cause of the first row is cost, not carelessness — and that distinction is the
whole reason this repo has a script in it.**

A wiki records decisions. *A decision to build something and a decision to ship it read
identically in prose.* Only the code separates them. Checking that difference across a
large corpus needs frontier-level reasoning plus file-level access, which is expensive
enough that it cannot run continuously. So drift is the default state of any documentation
older than a few months.

That reframes the fix from *be more careful* — unactionable — to *make the check cheap
enough to run*, which is an engineering problem.

---

## Claim tags, and the checker

Tag load-bearing claims inline, in backticks, right after the sentence:

```markdown
The guard is armed at boot `[code:src/boot.rs:41@a3f9c21]` and the archive keeps
everything the source drops `[obs:2026-07-27]`. Retention looks like about a
month `[inf]` — extrapolated from one snapshot, not documented behaviour.
```

| Tag | Means | What `verify_wiki.py` checks |
|---|---|---|
| `[code:PATH]` | a claim about a file | the path still exists |
| `[code:PATH:LINE]` | …at a location | the file still reaches that line |
| `[code:PATH:LINE@SHA]` | …verified at a commit | **the file hasn't changed since** |
| `[obs:YYYY-MM-DD]` | measured on a date | absolute, parseable, not in the future |
| `[dec:YYYY-MM-DD]` | a decision, not a fact about the world | same |
| `[inf]` | an inference — explicitly not verified | flagged if it's all a page has |

`[code:…@SHA]` is the one that earns its keep: it turns *"is this still true?"* into a git
question answerable in milliseconds. Frontier-model attention then goes only to the short
list the script flags, instead of re-reading everything.

The others buy honesty. `[dec]` and `[inf]` exist so a claim that **can't** be checked says
so, rather than borrowing the grammar of one that can.

**Tags also survive what defeats file dates.** A bulk reorganisation can move a file; it
cannot forge an observation date or change a pinned commit hash.

The checker also enforces: one status line per page · no stacked banners · no page orphaned
from the index · every archived document listed somewhere findable · and a warning when
nothing on a page has been re-verified in 90 days.

```bash
python tools/verify_wiki.py            # everything
python tools/verify_wiki.py --quiet    # errors and warnings only
python -m pytest tools/test_verify_wiki.py -q
```

It is **read-only by design.** It reports; it never edits. Deciding what a stale claim
should now say is a judgement about what is true, and that isn't a script's call.

**23 tests, each breaking a check on purpose.** Four were mutation-tested — the check
disabled, then confirmed that exactly one test failed. A checker that only ever reports
*clean* is indistinguishable from a checker that does nothing.

---

## What goes in the wiki, and what doesn't

**In:** decisions and their rationale, especially rejected alternatives · current state ·
failures, root causes, and the controls that came out of them · domain vocabulary ·
constraints not visible in the code.

**Out:** anything derivable from the code itself (don't document function signatures — the
model can read the file) · anything in git history · secrets, credentials, keys, in any
form, ever.

**The test:** *would a competent engineer with repo access already know this?* If yes, leave
it out. The wiki is for what the repo can't tell them.

> **On session transcripts.** An earlier version of this document said to keep chat logs
> out entirely. That was too broad, and the correction is worth recording. Don't put
> transcripts *in the wiki* — synthesise them into a session record instead. But do keep
> the raw transcripts somewhere: they are the only primary evidence of the method actually
> operating, wrong turns included, and on at least one agent platform they rotate out on a
> roughly monthly cycle. Archive them outside the wiki; write conclusions into it.

---

## What's in this repo

```
directives/         the four layers, verbatim
  global-CLAUDE.md      durable judgment, every project
  project-CLAUDE.md     one project's rules
  wiki-CLAUDE.md        keep-clean conventions + claim-tag syntax
skills/             the session-close and hygiene routines
wiki/               a working wiki: index, schema, page templates, an example playbook
tools/
  verify_wiki.py        the checker
  test_verify_wiki.py   its tests
```

See **[USAGE.md](USAGE.md)** to adopt it.

---

## Honest limitations

- **It costs discipline, not money.** The tending step takes 5–15 minutes per session, and
  skipping it a few times in a row is how the wiki starts lying to you.
- **It's overkill for small projects.** Under a few weeks of work, a good README wins.
- **The checker verifies provenance, not truth.** It confirms a cited file still exists and
  hasn't changed since you checked it. It cannot tell you the sentence was ever right.
- **A wiki that drifts is worse than none**, because the model trusts it. That is the
  failure this repo is mostly about, and the tags reduce it rather than removing it.
- **This won't make a bad architecture good.** It makes decisions durable and legible. If
  the decision was wrong, the wiki faithfully preserves a wrong decision — which at least
  means you can find it.

---

*Developed in practice, not designed in the abstract. Feedback and forks welcome.*
