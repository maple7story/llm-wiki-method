# Usage

## Where the files go

This repo is laid out for **reading**, grouped by what each file is. Your project wants them
in the places the agent actually looks:

| In this repo | Goes to | Loaded when |
|---|---|---|
| `directives/global-CLAUDE.md` | `~/.claude/CLAUDE.md` | every session, every project |
| `directives/project-CLAUDE.md` | `<your-repo>/CLAUDE.md` | every session in that repo |
| `directives/wiki-CLAUDE.md` | `<your-repo>/wiki/CLAUDE.md` | when the agent touches `wiki/` |
| `skills/*/SKILL.md` | `<your-repo>/.claude/skills/*/SKILL.md` | when you say the keyword |
| `wiki/` | `<your-repo>/wiki/` | on demand, per the loop |
| `tools/` | `<your-repo>/tools/` | at session close |

The layering is the point: the global file holds judgment that outlives any codebase, so it
doesn't get edited every time a project-specific quirk changes.

## Starting

1. **Copy the files to the destinations above.**

2. **Gut what's project-specific.** `project-CLAUDE.md` is the real file from a freelance
   practice — its rules about client data and staging discipline are a worked example, not
   instructions for you. Keep the *shape*: what the project is, how to invoke things, what
   the hard rules are, where the alignment line sits.

3. **Write `wiki/index.md` first.** Even if the project is one day old. What is this, what's
   live, what's in progress, what's next. It'll be short and wrong. Fine — it's a surface
   you maintain, not a document you finish.

4. **Write `wiki/schema.md` second.** Define the nouns your project actually uses. Highest
   leverage page in the wiki: it's what lets every other page be terse without being
   ambiguous.

5. **Check it runs.**
   ```bash
   python tools/verify_wiki.py
   python -m pytest tools/test_verify_wiki.py -q
   ```
   Standard library only, no dependencies to install.

## Running the loop

**At session start** — point the agent at the last few files in `wiki/raw/archive/`, then
the pages your task touches. Not the whole wiki. Each session record already folded its
changes into the index, so a handful of them reconstructs current state faster and carries
the reasoning with it.

If you find yourself explaining the project out loud, that's a gap in the wiki. Note it and
fix it at close.

**During work** — when a decision gets made, say so: *"that's a decision, write it down."*
Decisions made silently are decisions lost.

**And tag as you go.** A claim is cheapest to tag at the moment you already know it's true.
`[code:src/thing.py:41@a3f9c21]` costs seconds now and saves re-deriving it in two months.

**At session close** — say the keyword and have the agent:

1. Update `wiki/index.md` if current state changed
2. Add a dated entry to the session log of any page it worked on
3. Write up any new decision
4. Write a postmortem if something broke
5. Check whether anything should be **promoted** (session note → decision → doctrine)
6. **Run `tools/verify_wiki.py`** and fix what it reports
7. Commit

Step 6 is the one people drop first, and it's the one that keeps the rest honest.

## Reading the checker's output

Most findings are hygiene. Two are worth stopping for:

**`code-tag-stale`** — a file changed since the claim about it was pinned. Go read the file,
decide whether the sentence is still true, then either rewrite it or re-pin. **Re-pinning
without reading is the exact failure the tag exists to prevent**, and it is the tempting
thing to do at the end of a long session.

**`page-unverified`** — nothing on that page has been re-checked in 90 days. This exists
because file dates can't answer the question: on the project this came from, 45% of pages
had their last-modified date reset by bulk reorganisations that verified nothing.

## Maintaining it

Run a hygiene pass when you notice a symptom, not on a schedule:

- Two pages disagree about current state
- A page has grown a second status banner
- A cold reader couldn't tell what's live
- The index says something you know is stale

The pass: sweep for those, fix in small batches, archive rather than delete, commit.
`skills/wiki-polish/` is the version of this routine that's actually been run.

## Adapting it

The three principles are the method. Everything else is a suggestion.

- **Directory names** — `playbooks/`, `decisions/`, `postmortems/` fit most projects. Swap
  them for your domain's real nouns.
- **The keyword** — use anything memorable. The ritual matters, not the word.
- **The budgets** — `MAX_UNVERIFIED_DAYS`, the banner caps, and the index prose limit are
  constants at the top of `verify_wiki.py`. Tune them; don't delete them. The one surface
  in the origin project that carried a size budget is the one surface that never rotted.
- **Granularity** — one page per component works until components get big. Split when a
  page stops being readable in one sitting.

## Common mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Documenting the code | Drifts the moment code changes; agent trusts stale docs | Document *decisions*, not implementations |
| Skipping the tending step | Wiki silently rots; agent confidently acts on stale state | Tend at close, every time |
| Stacking status banners | No page has a current state anymore | One status line; session notes at the bottom |
| Multiple current-state surfaces | Contradictions the agent resolves by guessing | Exactly one index; everything else points at it |
| Promoting everything to doctrine | A rulebook too long to read, so nobody does | Promote on the second occurrence, not the first |
| Tagging every sentence | Noise, so the output stops being read | Tag what's load-bearing: if being wrong changes what someone does |
| Re-pinning a stale tag without reading the file | The check passes and the claim is still false | Read the file. That's the whole job. |
