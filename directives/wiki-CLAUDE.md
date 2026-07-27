# CLAUDE.md (wiki/)

Guidance for working with files under `wiki/`. Loads in addition to the root `CLAUDE.md`.

## Keep-clean conventions

A wiki scatters structurally: each era only *partially* supersedes the one below, and
session-ingest keeps appending status banners with no consolidation step — so current
truth smears across stale banners until a cold reader can't tell what's live. These five
rules are what stop it. They were learned the expensive way on a sibling project; adopt
them from day one rather than after the mess.

1. **One current-state surface.** `wiki/index.md` is the *only* place that asserts
   "what's live now" — active clients, open engagements, outstanding invoices. Every
   other page points there. Never restate a status on a topic page; it rots in exactly
   that spot.

2. **One status line per page.** A living page carries at most ONE dated status line at
   the top. Dated session notes go to a bottom **Session log** section, never stacked as
   banners above the body. Collapse any pile you find.

3. **EOC consolidates INTO the page, it doesn't append banners.** When ingest updates
   current state, *edit* the canonical section — don't add a fresh top-of-page banner.

4. **Archive over trim; never delete.** Stale detail gets summarized hard, then moved to
   `raw/archive/` **with a pointer left behind**. Stale ≠ dead. When unsure, flag it —
   don't move it. Before claiming content was "preserved elsewhere," grep the target and
   confirm. That claim has been wrong before.

5. **Consolidation is condition-triggered, not scheduled.** Run a consolidation pass when
   symptoms appear — a page grows a second top-of-page banner, two pages disagree about
   current state, or a cold reader couldn't tell what's live — not on a fixed cadence.

## Claim tags — provenance, and why it's mechanical

**The problem, stated exactly.** A wiki records decisions. A decision to *build* something
and a decision to *ship* it read identically in prose — both are confident present tense.
Only the code tells them apart. On 2026-07-27, three of three claims drafted from a
sibling project's wiki failed verification against its code; all three were plausible,
specific, and wrong. The cause was not carelessness. Checking that difference across a
large corpus needs frontier reasoning *plus* file-level access, which is expensive enough
that it can't run continuously — so drift accumulates by default.

The fix is not "be more careful." It's to make the check cheap enough to run.

**Tag load-bearing claims inline, in backticks, right after the sentence:**

| Tag | Means | Checked |
|---|---|---|
| `[code:PATH]` | a claim about a file | the path still exists |
| `[code:PATH:LINE]` | …at a location | the file still reaches that line |
| `[code:PATH:LINE@SHA]` | …verified at a commit | **the file hasn't changed since** |
| `[obs:YYYY-MM-DD]` | measured or observed on a date | parseable, absolute, not future |
| `[dec:YYYY-MM-DD]` | a decision, not a fact about the world | same |
| `[inf]` | an inference — explicitly **not** verified | flagged if it's all a page has |

`[code:…@SHA]` is the one that earns its keep: it turns "is this still true?" into a git
question. The others mostly buy honesty — `[dec]` and `[inf]` exist so a claim that
*can't* be checked says so, instead of borrowing the grammar of one that can.

**Tag what's load-bearing, not every sentence.** A tag on every clause is noise, and noise
is how a check stops being read. If a claim being wrong would change what someone does,
tag it.

**Run the checker before committing wiki changes:**

```bash
./.venv/Scripts/python.exe tools/verify_wiki.py           # everything
./.venv/Scripts/python.exe tools/verify_wiki.py --quiet   # errors + warnings only
```

It is read-only by design. It reports; it never edits. Deciding what a stale claim should
now say is a judgement about what's true, and that isn't a script's call.

Its own tests live at `tools/test_verify_wiki.py` — each one breaks something deliberately
and asserts the checker notices.

## Writing rules

- **Every page is self-contained.** A cold-start LLM reading only that page (plus
  `schema.md`) should understand it. Conversation context gets compacted and lost; that's
  the entire reason this wiki exists.
- **Link liberally** with `[[Page-Name]]`. A link to a page that doesn't exist yet is
  fine — it marks something worth writing.
- **Dates are absolute.** "Last Tuesday" is worthless in three months. Write `2026-07-26`.
- **Numbers carry their units and their date.** `$45/hr (as of 2026-07)`, not `45`.
- **Anonymize on the way into `playbooks/`.** Client names, domains, and identifying
  detail stay in `clients/` and `projects/`. A playbook is client-agnostic by definition.

## Starting a new page

Copy the matching template from `wiki/templates/` — `client.md`, `project.md`,
`playbook.md`, `postmortem.md`, `proposal.md`. Then add it to the relevant table in
`wiki/index.md`. A page not linked from the index is a page you will never find again.
