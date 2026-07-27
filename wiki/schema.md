---
title: Schema — entity definitions
created: 2026-07-26
updated: 2026-07-26
---

# Schema

Entity types used across this wiki, their fields, and how they relate. **Read this first
on a cold start** — it's what makes every other page interpretable in isolation.

Everything on this page is a **definition chosen for this practice** `[dec:2026-07-26]`,
not an observation about the world. It can't drift out of date the way a factual claim
can; it can only stop being useful. If a field here isn't earning its place after real
engagements, change it — the schema serves the work, not the reverse.

## The shape of this wiki

```
CLIENT ──has many──> PROJECT ──produces──> DELIVERABLE
   │                    │
   │                    └──teaches──> PLAYBOOK  (anonymized, reusable)
   │
   └──preceded by──> BID  (the proposal that won or lost the work)
```

The **client/project** axis is primary. **Playbooks** are factored *out* of projects so
they can be reused; they never name a client.

---

## Client

A person or company paying for work. One page per client in `clients/`.

| Field | Meaning |
|---|---|
| `status` | `prospect` · `active` · `dormant` · `closed` · `blacklist` |
| `channel` | Where they came from — Upwork, referral, direct |
| `rate` | Agreed rate, with unit and date: `$45/hr (2026-07)` |
| `contact` | Name + preferred channel. **Never credentials.** |
| `payment_terms` | Net-15, milestone, escrow, etc. |
| `projects` | Links to their `[[Project]]` pages |

**`blacklist`** is a real and useful status. If a client was abusive, scope-crept without
paying, or haggled below floor, record it — you will forget, and they will come back.

## Project

One engagement / deliverable. One page per project in `projects/`.

| Field | Meaning |
|---|---|
| `owner` | Who the work is for -- a team, a stakeholder, a client |
| `state` | `scoping` · `active` · `blocked` · `review` · `delivered` · `paid` · `abandoned` |
| `pricing` | `fixed $X` or `hourly $X/hr`, and what was quoted |
| `hours_quoted` / `hours_actual` | The pair that reveals whether you price correctly |
| `stack` | What it's built with |
| `repo` | Path under `work/<slug>/` and the remote, if any |
| `session_log` | Dated entries at the bottom of the page — appended by EOC |

**`hours_quoted` vs `hours_actual` is the single most valuable number you record.** It is
the input to every future estimate. Log actual hours honestly, including the ugly ones.

## Playbook

A reusable, client-agnostic procedure. One page per playbook in `playbooks/`.

| Field | Meaning |
|---|---|
| `scope` | What problem it solves, in one line |
| `prereqs` | Tools/access needed before starting |
| `steps` | The actual procedure — copy-pasteable where possible |
| `gotchas` | What bit you last time |
| `time_estimate` | Realistic duration once practiced — feeds quoting |
| `runs` | Count + dates it's been executed. A playbook is proven by repetition. |

**Bar for creating one:** you've done it twice, or you're confident you'll do it again.
Not every task deserves a playbook — a wiki full of one-run playbooks is noise.

**Anonymization is mandatory.** No client names, domains, credentials, or identifying
detail. If a step only makes sense with client context, that step belongs in the project
page, not here.

## Bid

A proposal sent. Recorded as a **row** in a single ledger page, not as its own page.

| Field | Meaning |
|---|---|
| `date_sent` | Absolute date |
| `posting` | Role/title + link |
| `bid_amount` | What you quoted, and fixed vs hourly |
| `outcome` | `pending` · `won` · `lost` · `ghosted` · `withdrawn` |
| `response_time` | How long until they replied — a signal about the client |
| `notes` | What angle you led with. **This is the field that teaches you to bid.** |

`ghosted` is tracked separately from `lost` deliberately: a high ghost rate means the
posting selection is wrong, while a high loss rate means the pitch or price is wrong.
Those are different problems with different fixes.

## Postmortem

Written after something went wrong: a blown estimate, a lost client, a broken delivery.
One page per incident in `postmortems/`.

| Field | Meaning |
|---|---|
| `date` | When it happened |
| `what_happened` | Factual sequence, no editorializing |
| `root_cause` | The actual cause, not the proximate one |
| `cost` | Hours, dollars, or relationship |
| `prevention` | What changes — ideally a playbook edit or a policy line |

Scope these to **lessons, not blame**. A postmortem that only says "I should have been
more careful" has extracted nothing.

---

## Status vocabulary (quick reference)

| Entity | Values |
|---|---|
| Client | `prospect` · `active` · `dormant` · `closed` · `blacklist` |
| Project | `scoping` · `active` · `blocked` · `review` · `delivered` · `paid` · `abandoned` |
| Bid | `pending` · `won` · `lost` · `ghosted` · `withdrawn` |

Note that Project separates **`delivered`** from **`paid`**. They are not the same event,
and conflating them is how freelancers lose track of money they're owed.
