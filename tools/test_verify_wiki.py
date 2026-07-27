"""Tests for verify_wiki.py.

Every test here breaks something on purpose and asserts the checker notices. A checker
that only ever reports "clean" is indistinguishable from a checker that does nothing --
these are what tell the two apart.

    ./.venv/Scripts/python.exe -m pytest tools/test_verify_wiki.py -q
"""

from __future__ import annotations

import datetime as dt
import subprocess
import textwrap

import pytest

import verify_wiki as vw


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    """A throwaway repo with a minimal valid wiki, pointed at by the module globals."""
    (tmp_path / "wiki").mkdir()
    monkeypatch.setattr(vw, "REPO", tmp_path)
    monkeypatch.setattr(vw, "WIKI", tmp_path / "wiki")
    return tmp_path


def page(wiki_root, name: str, body: str) -> None:
    p = wiki_root / "wiki" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(body).lstrip(), encoding="utf-8")


def index(wiki_root, links: str = "") -> None:
    page(wiki_root, "index.md", f"""
        ---
        title: Index
        updated: 2026-07-27 - a status line
        ---

        # Index

        ## How to use this wiki

        {links}
        """)


def codes(findings) -> list[str]:
    return [f.code for f in findings]


# --- the drift detector -------------------------------------------------------

def test_code_tag_missing_file_is_an_error(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing
        The reconciler runs on boot `[code:src/gone.py]`.
        """)
    assert "code-tag-missing" in codes(vw.run())


def test_code_tag_resolving_file_is_clean(wiki):
    index(wiki, "[[Thing]]")
    (wiki / "src").mkdir()
    (wiki / "src" / "here.py").write_text("a\nb\nc\n", encoding="utf-8")
    page(wiki, "Thing.md", """
        # Thing
        The reconciler runs on boot `[code:src/here.py]`.
        """)
    assert "code-tag-missing" not in codes(vw.run())


def test_code_tag_line_beyond_eof_is_an_error(wiki):
    """The file shrank under the claim -- the quiet way a citation goes wrong."""
    index(wiki, "[[Thing]]")
    (wiki / "src").mkdir()
    (wiki / "src" / "small.py").write_text("one\ntwo\n", encoding="utf-8")
    page(wiki, "Thing.md", """
        # Thing
        The guard is here `[code:src/small.py:99]`.
        """)
    assert "code-tag-line-gone" in codes(vw.run())


def test_code_tag_line_within_file_is_clean(wiki):
    index(wiki, "[[Thing]]")
    (wiki / "src").mkdir()
    (wiki / "src" / "small.py").write_text("one\ntwo\nthree\n", encoding="utf-8")
    page(wiki, "Thing.md", """
        # Thing
        The guard is here `[code:src/small.py:2]`.
        """)
    assert "code-tag-line-gone" not in codes(vw.run())


def test_malformed_code_tag_is_an_error(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing
        Broken `[code:has spaces:and:colons:everywhere@zz]`.
        """)
    assert "code-tag-malformed" in codes(vw.run())


def test_sha_pin_flags_a_file_that_changed_since(wiki):
    """The headline check: a claim pinned to a commit, and the file moved on."""
    run = lambda *a: subprocess.run(a, cwd=wiki, capture_output=True, text=True, check=True)
    try:
        run("git", "init", "-q")
        run("git", "config", "user.email", "t@t.t")
        run("git", "config", "user.name", "t")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git unavailable")

    src = wiki / "app.py"
    src.write_text("original\n", encoding="utf-8")
    run("git", "add", "app.py")
    run("git", "commit", "-q", "-m", "one")
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=wiki,
                         capture_output=True, text=True, check=True).stdout.strip()

    src.write_text("changed underneath the claim\n", encoding="utf-8")
    run("git", "add", "app.py")
    run("git", "commit", "-q", "-m", "two")

    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", f"""
        # Thing
        It still behaves the old way `[code:app.py:1@{sha}]`.
        """)
    assert "code-tag-stale" in codes(vw.run())


def test_sha_pin_at_head_is_clean(wiki):
    run = lambda *a: subprocess.run(a, cwd=wiki, capture_output=True, text=True, check=True)
    try:
        run("git", "init", "-q")
        run("git", "config", "user.email", "t@t.t")
        run("git", "config", "user.name", "t")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git unavailable")

    (wiki / "app.py").write_text("stable\n", encoding="utf-8")
    run("git", "add", "app.py")
    run("git", "commit", "-q", "-m", "one")
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=wiki,
                         capture_output=True, text=True, check=True).stdout.strip()

    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", f"""
        # Thing
        Verified against this commit `[code:app.py:1@{sha}]`.
        """)
    assert "code-tag-stale" not in codes(vw.run())


# --- documentation is not a claim ---------------------------------------------
# The checker failed on its own documentation the first time it ran against a wiki that
# explained the tag convention to a reader. These pin the fix.

def test_placeholder_tags_are_documentation_not_claims(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing

        Tag load-bearing claims: `[code:path@sha]`, `[obs:date]`, `[dec:date]`, `[inf]`.
        The uppercase forms `[code:PATH:LINE]` and `[obs:YYYY-MM-DD]` mean the same shape.
        """)
    found = codes(vw.run())
    assert "code-tag-malformed" not in found
    assert "date-tag-malformed" not in found


def test_tags_inside_a_code_fence_are_examples(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing

        Here is how you write one:

        ```markdown
        The guard is armed at boot `[code:totally/made/up.rs:9999]` as of `[obs:1999-01-01]`.
        ```
        """)
    found = codes(vw.run())
    assert "code-tag-missing" not in found
    assert "page-unverified" not in found


def test_a_real_tag_outside_a_fence_still_fires(wiki):
    """The control: fence-skipping must not disable the checker generally."""
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing

        ```markdown
        example `[code:not/real.py]`
        ```

        But this one is a real claim `[code:also/not/real.py]`.
        """)
    assert "code-tag-missing" in codes(vw.run())


# --- date tags ----------------------------------------------------------------

def test_relative_date_in_a_tag_is_an_error(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing
        Measured then `[obs:last Tuesday]`.
        """)
    assert "date-tag-malformed" in codes(vw.run())


def test_future_date_tag_is_an_error(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing
        Measured `[obs:2099-01-01]`.
        """)
    assert "date-tag-future" in codes(vw.run())


# --- honesty ------------------------------------------------------------------

def test_long_page_with_no_tags_is_flagged(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", "# Thing\n\n" + ("assertion of fact " * 60))
    assert "page-untagged" in codes(vw.run())


def test_short_page_with_no_tags_is_not_flagged(wiki):
    """A stub is not a drift risk. Don't cry wolf on it."""
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", "# Thing\n\nNot written yet.")
    assert "page-untagged" not in codes(vw.run())


def test_page_whose_newest_claim_is_ancient_is_flagged(wiki):
    """The Luna case: heavily read, never re-checked, and looking fine."""
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing
        These constraints are non-negotiable `[obs:2020-01-01]`.
        """)
    assert "page-unverified" in codes(vw.run())


def test_recently_verified_page_is_clean(wiki):
    index(wiki, "[[Thing]]")
    today = dt.date.today().isoformat()
    page(wiki, "Thing.md", f"""
        # Thing
        Measured this morning `[obs:{today}]`.
        """)
    assert "page-unverified" not in codes(vw.run())


def test_sha_pinned_page_never_goes_unverified(wiki):
    """A pinned claim is re-checked on every run, so it needs no date."""
    index(wiki, "[[Thing]]")
    (wiki / "app.py").write_text("x\n", encoding="utf-8")
    page(wiki, "Thing.md", """
        # Thing
        Old note `[obs:2020-01-01]`, but the claim is pinned `[code:app.py@abc1234]`.
        """)
    assert "page-unverified" not in codes(vw.run())


def test_page_of_pure_inference_is_noted_not_failed(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", "# Thing\n\n" + ("a guess `[inf]` " * 60))
    found = [f for f in vw.run() if f.code == "page-all-inference"]
    assert found and found[0].severity == "INFO"


# --- structure ----------------------------------------------------------------

def test_stacked_dated_banners_are_flagged(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing

        > Status 2026-07-01 - one thing is true.
        > Status 2026-07-14 - actually another thing is true.

        ## Body
        """)
    assert "banner-stack" in codes(vw.run())


def test_single_dated_banner_is_clean(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        # Thing

        > Status 2026-07-27 - the only claim about now.

        ## Body
        """)
    assert "banner-stack" not in codes(vw.run())


def test_frontmatter_updated_as_a_changelog_is_flagged(wiki):
    index(wiki, "[[Thing]]")
    page(wiki, "Thing.md", """
        ---
        title: Thing
        updated: 2026-07-27 - did a thing
          and then another thing
          and a third thing
        ---

        # Thing
        """)
    assert "frontmatter-changelog" in codes(vw.run())


def test_orphan_page_is_flagged(wiki):
    index(wiki, "")
    page(wiki, "Orphan.md", "# Orphan\n\nNobody links here.")
    assert "page-unindexed" in codes(vw.run())


def test_templates_are_exempt_from_content_checks(wiki):
    """Templates assert nothing; flagging them trains you to ignore the output."""
    index(wiki, "")
    page(wiki, "templates/client.md", "# Client\n\n" + ("placeholder prose " * 60)
         + "\n\nSee [[Project-Name]].")
    found = codes(vw.run())
    assert "page-untagged" not in found
    assert "page-unindexed" not in found
    assert "link-unresolved" not in found


def test_archive_without_an_index_is_flagged(wiki):
    index(wiki, "")
    arch = wiki / "wiki" / "raw" / "archive"
    arch.mkdir(parents=True)
    (arch / "session-2026-07-01-thing.md").write_text("# old", encoding="utf-8")
    assert "archive-unindexed" in codes(vw.run())


def test_archived_doc_missing_from_the_index_is_flagged(wiki):
    index(wiki, "")
    arch = wiki / "wiki" / "raw" / "archive"
    arch.mkdir(parents=True)
    (arch / "listed.md").write_text("# a", encoding="utf-8")
    (arch / "unlisted.md").write_text("# b", encoding="utf-8")
    (arch / "ARCHIVE-INDEX.md").write_text("- listed.md - a thing", encoding="utf-8")
    found = [f for f in vw.run() if f.code == "archive-unlisted"]
    assert len(found) == 1 and "unlisted" in found[0].page


def test_a_correct_wiki_reports_nothing(wiki):
    """The control. Without this, every test above could pass on a checker that
    flags everything unconditionally."""
    index(wiki, "[[Thing]]")
    (wiki / "src").mkdir()
    (wiki / "src" / "real.py").write_text("x\ny\n", encoding="utf-8")
    page(wiki, "Thing.md", """
        ---
        title: Thing
        updated: 2026-07-27 - one line
        ---

        # Thing

        > Status 2026-07-27 - the single current-state line.

        ## Body

        The guard is wired at boot `[code:src/real.py:2]` and was measured
        `[obs:2026-07-27]`. Pricing it higher is a judgement call `[inf]`.
        """)
    assert vw.run() == []
