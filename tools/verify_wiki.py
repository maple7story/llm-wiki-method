#!/usr/bin/env python3
"""verify_wiki.py -- mechanical checks over wiki/.

WHY THIS EXISTS
---------------
A wiki records decisions. A decision to *build* something and a decision to *ship* it
read identically in prose -- both are confident present tense. Only the code tells them
apart. Checking that difference by re-reading the wiki with a frontier model costs enough
that it cannot run continuously, so drift accumulates as the default state.

This script makes the cheap part cheap. Claims that can be checked mechanically get a
provenance tag; this walks the tags and reports the ones that no longer hold. What's left
over -- the genuinely judgement-shaped claims -- is a short list a human or a model can
afford to read.

It is deliberately read-only. It reports; it never edits. Fixing a stale claim is a
decision about what is true, and that is not a script's call.

CLAIM TAGS
----------
Written inline, in backticks, immediately after the sentence they support:

    The venv interpreter is the only working Python `[code:.venv/Scripts/python.exe]`
    The bid ledger had 0 rows as of this morning `[obs:2026-07-27]`
    Artifacts live as top-level siblings, not nested `[dec:2026-07-27]`
    Clients likely screen for auditability more than for stack `[inf]`

    [code:PATH]            a claim about a file -- checked: the path exists
    [code:PATH:LINE]       ... and that the file reaches that line
    [code:PATH:LINE@SHA]   ... and that the file has not changed since SHA (needs git)
    [obs:YYYY-MM-DD]       measured or observed on a date -- checked: parseable, not future
    [dec:YYYY-MM-DD]       a decision, not a fact about the world -- same date check
    [inf]                  an inference. Explicitly NOT verified. Checked only for honesty:
                           a page whose load-bearing claims are all [inf] is flagged.

The tag vocabulary is the point. [dec] and [inf] exist so that a claim which cannot be
checked says so out loud, instead of borrowing the grammar of one that can.

USAGE
-----
    ./.venv/Scripts/python.exe tools/verify_wiki.py
    ./.venv/Scripts/python.exe tools/verify_wiki.py --strict   # warnings fail too

Exit 0 clean, 1 findings, 2 could not run. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WIKI = REPO / "wiki"

# --- budgets -----------------------------------------------------------------
# The one surface in the sibling project that carried a size budget is the one surface
# that never rotted. These are that lesson, applied before the rot rather than after.

MAX_FRONTMATTER_UPDATED_LINES = 1   # the `updated:` field is a status line, not a changelog
MAX_STATUS_BLOCKS_PER_PAGE = 1      # a page with two dated banners has no current state
MAX_INDEX_BANNER_LINES = 40         # the current-state surface stays readable in one screen

# How long a page may go without a single claim being re-verified.
#
# Measured on the sibling project 2026-07-27: 45% of its living pages were last touched
# by a BULK reorganisation pass (>15 files in one commit; the largest touched 144). So
# git's last-modified date records reorganisation, not verification -- it says when bytes
# moved, never whether anyone checked the content was still true. Frontmatter `updated:`
# has the same defect.
#
# Provenance tags don't: a reorg cannot forge an [obs:] date and cannot change a pinned
# @sha. The newest tag on a page is therefore the only honest answer to "when was
# anything here last actually checked?"
#
# The case that motivated this: a design-principles page pulled into 23 separate sessions,
# last substantively updated 111 days earlier, frontmatter reading `confidence: high`, and
# no staleness marker anywhere on it.
MAX_UNVERIFIED_DAYS = 90

RELATIVE_DATE_WORDS = [
    "yesterday", "last week", "last month", "last tuesday", "next week",
    "recently", "a while back", "the other day", "currently",
]

SEVERITY_ORDER = {"ERROR": 0, "WARN": 1, "INFO": 2}


@dataclass(frozen=True)
class Finding:
    severity: str
    page: str
    line: int
    code: str
    message: str

    def render(self) -> str:
        where = f"{self.page}:{self.line}" if self.line else self.page
        return f"  {self.severity:<5} {self.code:<18} {where}\n        {self.message}"


# --- tag parsing -------------------------------------------------------------

TAG_RE = re.compile(
    r"\[(?P<kind>code|obs|dec|inf)"
    r"(?::(?P<body>[^\]]+))?"
    r"\]"
)
CODE_BODY_RE = re.compile(
    r"^(?P<path>[^:@]+)"
    r"(?::(?P<line>\d+))?"
    r"(?:@(?P<sha>[0-9a-fA-F]{7,40}))?$"
)
WIKILINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|[^\]]+)?\]\]")

# A page documenting the tag syntax writes `[obs:YYYY-MM-DD]` and means the *shape*, not a
# claim. Without this the checker fails on its own documentation -- which it did, the first
# time it ran on a wiki that explained the convention to a reader.
#
# Explicit vocabulary rather than a heuristic: a real path has an extension, a real date has
# digits, and guessing at that is how you get a checker nobody trusts.
PLACEHOLDER_TOKENS = {
    "path", "line", "sha", "date", "commit", "file",
    "yyyy", "mm", "dd", "yyyy-mm-dd", "n",
}


def _is_placeholder(body: str) -> bool:
    tokens = [t for t in re.split(r"[:@/\-.]", body.strip().lower()) if t]
    return bool(tokens) and all(t in PLACEHOLDER_TOKENS for t in tokens)


def _strip_code_fences(text: str) -> str:
    """Blank out fenced blocks, preserving line numbers so findings still point right.

    A tag inside a fence is an example being shown to a reader, never a claim being made.
    """
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
        else:
            out.append("" if fenced else line)
    return "\n".join(out)


def wiki_pages() -> list[Path]:
    """Living pages only. raw/ is a working dir and archive/ is frozen by definition."""
    return sorted(
        p for p in WIKI.rglob("*.md")
        if "raw" not in p.relative_to(WIKI).parts
        and p.name != "CLAUDE.md"
    )


def is_template(page: Path) -> bool:
    """Templates are shaped like pages but assert nothing.

    Their prose is instructions, their [[links]] are placeholders, and nothing links to
    them from the index on purpose. Content checks would flag all of that as drift, so
    they get the structural checks only.
    """
    return "templates" in page.relative_to(WIKI).parts


def rel(p: Path) -> str:
    return p.relative_to(REPO).as_posix()


# --- checks ------------------------------------------------------------------

def check_code_tags(page: Path, text: str) -> list[Finding]:
    """A [code:] tag asserts something about a file. Verify the file still backs it."""
    out: list[Finding] = []
    for lineno, line in enumerate(_strip_code_fences(text).splitlines(), 1):
        for m in TAG_RE.finditer(line):
            if m.group("kind") != "code":
                continue
            body = m.group("body")
            if body and _is_placeholder(body):
                continue                      # syntax documentation, not a claim
            if not body:
                out.append(Finding("ERROR", rel(page), lineno, "code-tag-empty",
                                   "[code:] with no path."))
                continue
            cm = CODE_BODY_RE.match(body.strip())
            if not cm:
                out.append(Finding("ERROR", rel(page), lineno, "code-tag-malformed",
                                   f"Cannot parse [code:{body}]. "
                                   "Expected PATH, PATH:LINE, or PATH:LINE@SHA."))
                continue

            target = REPO / cm.group("path")
            if not target.exists():
                out.append(Finding("ERROR", rel(page), lineno, "code-tag-missing",
                                   f"{cm.group('path')} does not exist. The claim it "
                                   "supports is now unsourced."))
                continue

            if cm.group("line"):
                want = int(cm.group("line"))
                try:
                    have = len(target.read_text(encoding="utf-8",
                                                errors="replace").splitlines())
                except OSError as e:
                    out.append(Finding("WARN", rel(page), lineno, "code-tag-unreadable",
                                       f"{cm.group('path')}: {e}"))
                    continue
                if want > have:
                    out.append(Finding("ERROR", rel(page), lineno, "code-tag-line-gone",
                                       f"{cm.group('path')} has {have} lines; tag cites "
                                       f"line {want}. The file shrank under the claim."))

            if cm.group("sha"):
                out.extend(_check_sha(page, lineno, cm.group("path"), cm.group("sha")))
    return out


def _check_sha(page: Path, lineno: int, path: str, sha: str) -> list[Finding]:
    """Has the cited file changed since the commit the claim was verified against?

    This is the drift detector. Everything else here is hygiene; this is the check that
    catches a wiki sentence quietly becoming false.
    """
    try:
        r = subprocess.run(
            ["git", "-C", str(REPO), "log", "--oneline", f"{sha}..HEAD", "--", path],
            capture_output=True, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as e:
        return [Finding("INFO", rel(page), lineno, "sha-check-skipped",
                        f"git unavailable ({e}); could not verify {path}@{sha}.")]

    if r.returncode != 0:
        return [Finding("WARN", rel(page), lineno, "sha-unknown",
                        f"git could not resolve {sha} for {path}. "
                        f"{r.stderr.strip().splitlines()[0] if r.stderr.strip() else ''}")]

    commits = [c for c in r.stdout.strip().splitlines() if c]
    if commits:
        return [Finding("WARN", rel(page), lineno, "code-tag-stale",
                        f"{path} changed in {len(commits)} commit(s) since {sha}. "
                        f"Re-verify the claim, then re-pin. Latest: {commits[0]}")]
    return []


def check_date_tags(page: Path, text: str, today: dt.date) -> list[Finding]:
    out: list[Finding] = []
    for lineno, line in enumerate(_strip_code_fences(text).splitlines(), 1):
        for m in TAG_RE.finditer(line):
            kind = m.group("kind")
            if kind not in ("obs", "dec"):
                continue
            body = (m.group("body") or "").strip()
            if _is_placeholder(body):
                continue                      # syntax documentation, not a claim
            try:
                when = dt.date.fromisoformat(body)
            except ValueError:
                out.append(Finding("ERROR", rel(page), lineno, "date-tag-malformed",
                                   f"[{kind}:{body}] is not an absolute YYYY-MM-DD date."))
                continue
            if when > today:
                out.append(Finding("ERROR", rel(page), lineno, "date-tag-future",
                                   f"[{kind}:{body}] is in the future."))
    return out


def check_unverified_page(page: Path, text: str, today: dt.date) -> list[Finding]:
    """When was anything on this page last actually checked?

    Only dated tags count. A [code:] tag with no @sha pin asserts a file exists, which
    stays true long after the claim about it stops being true; a pinned tag is checked
    continuously by _check_sha and needs no date.
    """
    body = _strip_code_fences(_strip_frontmatter(text))
    dates: list[dt.date] = []
    pinned = False
    for m in TAG_RE.finditer(body):
        kind, raw = m.group("kind"), (m.group("body") or "").strip()
        if kind in ("obs", "dec"):
            try:
                dates.append(dt.date.fromisoformat(raw))
            except ValueError:
                pass                      # already reported by check_date_tags
        elif kind == "code" and "@" in raw:
            pinned = True

    if pinned or not dates:
        return []

    age = (today - max(dates)).days
    if age > MAX_UNVERIFIED_DAYS:
        return [Finding("WARN", rel(page), 0, "page-unverified",
                        f"Newest dated claim is {age} days old. Nothing here has been "
                        "re-checked since; a reorg would still leave the file looking "
                        "recently modified.")]
    return []


def check_untagged_page(page: Path, text: str) -> list[Finding]:
    """A page of confident prose with no provenance anywhere is the failure mode itself."""
    body = _strip_code_fences(_strip_frontmatter(text))
    if len(body.split()) < 150:
        return []
    kinds = {m.group("kind") for m in TAG_RE.finditer(body)}
    if not kinds:
        return [Finding("WARN", rel(page), 0, "page-untagged",
                        f"{len(body.split())} words, zero provenance tags. Every claim "
                        "here reads as verified and none of it is marked.")]
    if kinds == {"inf"}:
        return [Finding("INFO", rel(page), 0, "page-all-inference",
                        "Every tagged claim on this page is [inf]. Honest, but it means "
                        "nothing here is checkable -- treat as opinion.")]
    return []


def _strip_frontmatter(text: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    return text if end == -1 else text[end + 4:]


def check_frontmatter(page: Path, text: str) -> list[Finding]:
    """One status line per page. The sibling project's index grew this into a paragraph."""
    if not text.startswith("---"):
        return []
    end = text.find("\n---", 3)
    if end == -1:
        return [Finding("ERROR", rel(page), 1, "frontmatter-unclosed",
                        "Frontmatter opens with --- and never closes.")]

    out: list[Finding] = []
    fm = text[3:end].splitlines()
    for i, line in enumerate(fm, 2):
        if not line.startswith("updated:"):
            continue
        # count the field's own line plus any continuation lines under it
        span = 1
        for nxt in fm[i - 1:]:
            if not nxt.strip() or re.match(r"^\w[\w-]*:", nxt):
                break
            span += 1
        if span > MAX_FRONTMATTER_UPDATED_LINES:
            out.append(Finding("WARN", rel(page), i, "frontmatter-changelog",
                               f"`updated:` spans {span} lines. It is a status line, not "
                               "a changelog -- move the history to the session log."))
        if len(line) > 300:
            out.append(Finding("WARN", rel(page), i, "frontmatter-bloat",
                               f"`updated:` is {len(line)} chars. This is how an index "
                               "banner becomes a paragraph."))
    return out


def check_status_blocks(page: Path, text: str) -> list[Finding]:
    """Dated banners stacked above the body -- the disease, caught at onset."""
    body = _strip_frontmatter(text)
    lines = body.splitlines()

    # only look above the first H2; that is where banners pile up
    horizon = next((i for i, l in enumerate(lines) if l.startswith("## ")), len(lines))
    dated_banners = [
        i for i, l in enumerate(lines[:horizon], 1)
        if l.lstrip().startswith(">") and re.search(r"20\d\d-\d\d-\d\d", l)
    ]
    if len(dated_banners) > MAX_STATUS_BLOCKS_PER_PAGE:
        return [Finding("WARN", rel(page), dated_banners[0], "banner-stack",
                        f"{len(dated_banners)} dated banner lines above the first section. "
                        "Collapse to one status line; dated notes belong in the session "
                        "log at the bottom.")]
    return []


def check_index_banner(text: str) -> list[Finding]:
    """Budget the *prose* in the current-state section, not the whole section.

    Tables are structured and self-limiting -- a row is a row. Prose banners are what
    metastasize: the sibling project's index banner reached ~1,000 words of stacked
    qualifications while its tables stayed the same size throughout.
    """
    body = _strip_frontmatter(text)
    lines = body.splitlines()
    horizon = next((i for i, l in enumerate(lines) if l.startswith("## How to use")),
                   len(lines))

    prose = [
        l for l in lines[:horizon]
        if l.strip() and not l.lstrip().startswith(("|", "#"))
    ]
    if len(prose) > MAX_INDEX_BANNER_LINES:
        return [Finding("WARN", "wiki/index.md", 1, "index-banner-bloat",
                        f"{len(prose)} lines of prose in the current-state section "
                        f"(budget {MAX_INDEX_BANNER_LINES}, tables excluded). The one "
                        "surface that must stay readable is the one that rots first.")]
    return []


def check_wikilinks(pages: list[Path]) -> list[Finding]:
    known = {p.stem.lower() for p in pages} | {"index", "schema"}
    out: list[Finding] = []
    for page in (p for p in pages if not is_template(p)):
        for lineno, line in enumerate(page.read_text(encoding="utf-8",
                                                     errors="replace").splitlines(), 1):
            for m in WIKILINK_RE.finditer(line):
                if m.group(1).strip().lower() not in known:
                    out.append(Finding("INFO", rel(page), lineno, "link-unresolved",
                                       f"[[{m.group(1)}]] has no page yet."))
    return out


def check_indexed(pages: list[Path]) -> list[Finding]:
    """A page not linked from the index is a page you will never find again."""
    index = WIKI / "index.md"
    if not index.exists():
        return [Finding("ERROR", "wiki/index.md", 0, "index-missing",
                        "There is no index. That is the current-state surface.")]
    text = index.read_text(encoding="utf-8", errors="replace")
    linked = {m.group(1).strip().lower() for m in WIKILINK_RE.finditer(text)}
    return [
        Finding("WARN", rel(p), 0, "page-unindexed",
                "Not linked from wiki/index.md. Orphan pages are invisible to a cold start.")
        for p in pages
        if p.name not in ("index.md", "schema.md")
        and not is_template(p)
        and p.stem.lower() not in linked
    ]


def check_relative_dates(page: Path, text: str) -> list[Finding]:
    out: list[Finding] = []
    for lineno, line in enumerate(_strip_frontmatter(text).splitlines(), 1):
        low = line.lower()
        for word in RELATIVE_DATE_WORDS:
            if word in low:
                out.append(Finding("INFO", rel(page), lineno, "relative-date",
                                   f'"{word}" is worthless in three months. Use an '
                                   "absolute date."))
                break
    return out


def check_archive_index() -> list[Finding]:
    """Archive-over-delete only works if the archive can be found again."""
    archive = WIKI / "raw" / "archive"
    if not archive.exists():
        return []
    docs = sorted(p for p in archive.glob("*.md") if p.name != "ARCHIVE-INDEX.md")
    if not docs:
        return []

    idx = archive / "ARCHIVE-INDEX.md"
    if not idx.exists():
        return [Finding("WARN", "wiki/raw/archive/ARCHIVE-INDEX.md", 0, "archive-unindexed",
                        f"{len(docs)} archived docs and no index. Preserved is not the "
                        "same as findable.")]
    text = idx.read_text(encoding="utf-8", errors="replace")
    return [
        Finding("WARN", rel(d), 0, "archive-unlisted",
                "Archived but absent from ARCHIVE-INDEX.md -- reachable only by grep.")
        for d in docs if d.name not in text
    ]


# --- driver ------------------------------------------------------------------

def run() -> list[Finding]:
    pages = wiki_pages()
    today = dt.date.today()
    findings: list[Finding] = []

    for page in pages:
        text = page.read_text(encoding="utf-8", errors="replace")
        findings += check_code_tags(page, text)
        findings += check_date_tags(page, text, today)
        findings += check_frontmatter(page, text)
        findings += check_status_blocks(page, text)
        findings += check_relative_dates(page, text)
        if not is_template(page):
            findings += check_untagged_page(page, text)
            findings += check_unverified_page(page, text, today)
        if page.name == "index.md" and page.parent == WIKI:
            findings += check_index_banner(text)

    findings += check_wikilinks(pages)
    findings += check_indexed(pages)
    findings += check_archive_index()
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--strict", action="store_true",
                    help="fail on warnings as well as errors")
    ap.add_argument("--quiet", action="store_true", help="suppress INFO findings")
    args = ap.parse_args()

    if not WIKI.is_dir():
        print(f"No wiki at {WIKI}", file=sys.stderr)
        return 2

    findings = run()
    if args.quiet:
        findings = [f for f in findings if f.severity != "INFO"]

    pages = wiki_pages()
    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.page, f.line))

    counts = {s: sum(1 for f in findings if f.severity == s)
              for s in ("ERROR", "WARN", "INFO")}

    print(f"verify_wiki: {len(pages)} pages checked\n")
    if findings:
        current = None
        for f in findings:
            if f.severity != current:
                current = f.severity
                print(f"{current}")
            print(f.render())
        print()
    print(f"  {counts['ERROR']} error(s)  {counts['WARN']} warning(s)  "
          f"{counts['INFO']} note(s)")

    if counts["ERROR"] or (args.strict and counts["WARN"]):
        return 1
    if not findings:
        print("  clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
