---
name: wiki-polish
description: Use when the operator says POLISH or "wiki polish". Weekly maintenance pass over wiki/ — sweeps for stale facts, banner drift, un-indexed pages, un-closed bid rows, and playbook debt; fixes them in tranches and commits. The hygiene routine that keeps the wiki true as the practice grows.
---

## Wiki polish (keyword: POLISH)

Weekly-ish maintenance pass. **SWEEP → FIX → CHECK → COMMIT.**

The wiki degrades in predictable ways. This routine catches each one before it compounds.

---

### 1. SWEEP — find the drift

Work through all of these and report findings *before* fixing anything.

| Check | Symptom | Where |
|---|---|---|
| **Stale current-state** | `index.md` tables disagree with client/project pages | `wiki/index.md` |
| **Banner drift** | A page grew a second dated status line at the top | any living page |
| **Un-indexed pages** | A page exists but no index table links to it — it's effectively lost | `wiki/**` vs `index.md` |
| **Stale status** | A project marked `active` with no session-log entry in weeks | `wiki/projects/` |
| **Delivered ≠ paid** | Projects at `delivered` that never moved to `paid` — **money you're owed** | `wiki/projects/` |
| **Un-closed bids** | Ledger rows at `pending` older than ~2 weeks | `Bid-Ledger.md` |
| **Missing actuals** | Delivered projects with empty `hours_actual` — the estimate loop is broken | `wiki/projects/` |
| **Playbook debt** | A task done 2+ times across projects with no playbook | `wiki/projects/` vs `playbooks/` |
| **Anonymization leak** | A client name, domain, or credential in `playbooks/` | `wiki/playbooks/` |
| **Raw backlog** | Files sitting in `wiki/raw/` that were already ingested | `wiki/raw/` |
| **Relative dates** | "last week", "recently" — worthless in three months | any page |

**"Delivered ≠ paid" and "un-closed bids" are the two highest-value checks.** They're about
money, not tidiness. Lead the report with them.

### 2. FIX — in tranches

- Fix in small batches, verifying as you go. Don't attempt the whole sweep in one edit pass.
- **Archive over trim, never delete.** Summarize hard, move to `wiki/raw/archive/`, and leave
  a pointer behind.
- Before claiming content was "preserved elsewhere," **grep the target and confirm**. That
  claim has been wrong before, and a fold that silently drops content is worse than no fold.
- Collapse stacked banners into the page's bottom **Session log**, keeping at most one dated
  status line at top.

### 3. CHECK — the recurring growth points

- **`index.md` is still the only current-state surface.** If a topic page has started
  asserting its own status, fold it back.
- **Playbooks still client-agnostic.** No names, domains, or credentials.
- **`Upwork-Strategy.md` reflects the ledger.** Once there's data, the "what wins" section
  should be evidence, not the day-one hypotheses. If the hypotheses are still unlabeled
  guesses, label them.
- **Templates still match practice.** If every project page is being edited the same way
  after creation, the template should absorb that change.

### 4. COMMIT

Same staging discipline as EOC — explicit paths only, never `git add -A`, never anything
under `work/`, scan the diff for secrets first.

Commit message: `wiki POLISH YYYY-MM-DD: <one-line summary>`

---

### Cadence note

Target is weekly, but this is **condition-triggered as much as scheduled** — run it early if
symptoms appear (two pages disagreeing about current state, a second banner, a cold reader
who couldn't tell what's live). Early on, with few pages, a pass will take minutes. Run it
anyway; the habit is what matters, and the money checks are worth it even at N=1.
