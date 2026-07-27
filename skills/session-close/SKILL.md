---
name: eoc-ingest
description: Use when the user says EOC (End-of-Conversation), or when a freelance session was substantive and the user hasn't mentioned EOC (gently ask before closing out). Covers the two-tier ingest process — lightweight session logging vs. full raw-doc synthesis — playbook extraction, index-table maintenance, and the safe commit rules for a repo containing client work.
---

## End-of-Conversation Ingest (keyword: EOC)

When the user says **EOC**, run this process.

**This routine is deliberately two-tier.** Most freelance sessions are "did work for client
X" and don't warrant a full synthesis document — writing one every time produces archive
bloat that nobody reads. Escalate only when the session genuinely earned it.

---

### Step 1 — Classify the session

| Tier | When | Output |
|---|---|---|
| **LIGHT** (default) | Ordinary client work, a bug fixed, a page built, a call summarized | Dated entry appended to the project/client **Session log** |
| **FULL** | Any of: a new reusable system built · a postmortem-worthy failure · a significant strategic/pricing decision · a large proposal · a session whose reasoning would be expensive to reconstruct | A document in `wiki/raw/` **written first**, then wiki edits, then archived |

State which tier you're running and why. If it's borderline, ask.

---

### Step 2 — LIGHT path

1. **Append to the session log** on the relevant `wiki/projects/<Project>.md` (and
   `wiki/clients/<Client>.md` if the client relationship changed). Newest first, dated
   absolutely, at the **bottom** of the page — never as a new top-of-page banner.
2. **Update hours.** If work was done, update `hours_actual` on the project page. Honestly.
   This number feeds every future estimate; a flattering entry corrupts the input.
3. **Playbook check** — the step that makes this whole system pay off:
   > *Did I do something here I will do again?*
   - Done it **twice now** → write the playbook (`wiki/templates/playbook.md`), anonymized.
   - Playbook already exists → increment `runs`, add the date, and fold in any new gotcha.
   - One-off → skip. Not everything deserves a playbook; one-run playbooks are noise.
4. **Update `wiki/index.md`** if any of the four current-state tables changed (active
   clients, open engagements, bids outstanding, money outstanding).
5. **Commit** (see Step 5).

---

### Step 3 — FULL path

1. **Write the raw file FIRST** — `wiki/raw/session-YYYY-MM-DD-<slug>.md`. This is the
   synthesis step and it proves you understood the session. Do **not** skip ahead to wiki
   edits. Cover every item in the checklist below that applies.
2. **Present the wiki update list** — every page to be created or changed, and why.
3. **Wait for approval** before making the edits.
4. Make the edits, consolidating **into** existing sections per the keep-clean conventions
   in `wiki/CLAUDE.md` — not by stacking new banners.
5. **Move the raw doc to `wiki/raw/archive/`** once ingested, so `raw/` stays a working dir.
6. **Commit** (see Step 5).

#### Raw file checklist (FULL path)

Go through this explicitly; the file isn't done until every applicable item is covered.

- [ ] **What was built / delivered** — what changed, in which files or systems, and why
- [ ] **Decisions made** — especially pricing, scope, and client-relationship calls, with rationale
- [ ] **Problems hit** — root cause and whether it's fixed, plus whether it's postmortem-worthy
- [ ] **Reusable patterns** — anything that should become or update a playbook
- [ ] **Estimate accuracy** — quoted vs actual hours, and what the miss teaches
- [ ] **Client signals** — how they communicate, pay, scope-creep. Feeds the client page.
- [ ] **Open items** — discovered but not addressed
- [ ] **Operator framing** — vocabulary or mental models the user introduced. These shape how
      future sessions should think about the work, and they're easy to lose.

---

### Step 4 — Always ask the compounding question

Before closing out, regardless of tier:

> **Did this session teach something reusable, and is it written down?**

If the answer is "yes / no," the ingest isn't finished. That gap is the entire difference
between a freelancer who gets faster and one who doesn't.

---

### Step 4b — Run the wiki checker

```bash
./.venv/Scripts/python.exe tools/verify_wiki.py
```

**Exit 0 or fix what it reports before committing.** A check that never runs is worse than
no check, because its existence implies the wiki was verified.

Two findings deserve real attention rather than a quick silencing:

- **`code-tag-stale`** — a file changed since the claim about it was pinned. Go read the
  file, decide whether the sentence is still true, then either rewrite it or re-pin.
  Re-pinning without reading is the exact failure the tag exists to prevent.
- **`page-unverified`** — nothing on that page has been re-checked in 90+ days. On the
  sibling project, 45% of pages had their last-modified date reset by *bulk reorganisation
  passes* that verified nothing, so file dates cannot answer this and this check can.

If a session made a claim that a script or a file backs, **tag it while you still know it's
true** (`[code:path@sha]`, `[obs:date]`). Tagging later means re-deriving it later.
Conventions: `wiki/CLAUDE.md`.

---

### Step 5 — Commit safely

⚠️ **This repo sits next to client work. Staging discipline is not optional.**

- **Stage explicit paths only** — `wiki/`, `.claude/`, `CLAUDE.md`, `tools/`.
- **NEVER `git add -A` or `git add .`.** `work/` is gitignored, but the gitignore is a
  safety net, not a substitute for careful staging.
- **NEVER stage anything under `work/`**, even if git offers it.
- **Scan the diff for secrets before committing** — credentials, API keys, client domains,
  personal data. If anything sensitive appears, stop and tell the operator; do not commit
  and "fix it in the next one." Git history is not a draft.
- Memory files live **outside** the repo (`~/.claude/projects/.../memory/`), so they persist
  without git and are never part of this commit — that's why `git status` never shows them.

Commit message form: `wiki EOC YYYY-MM-DD: <what changed in one line>`

---

If a conversation was substantive and the user hasn't mentioned EOC, gently ask whether
they want to run it before closing out.
