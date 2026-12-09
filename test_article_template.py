# -*- coding: utf-8 -*-
"""
Checks for the generated article page (site_builder.render_article): it uses
the metis-website article chrome, credits the firm rather than a person, and
never prints a personal name, email address or location. No API key needed --
pure string logic.

Run:  python test_article_template.py
"""

import json
import re

import site_builder
import content_publisher

ENTRY = {
    "id": "a-test-essay", "slug": "a-test-essay",
    "title": "A Test Essay", "dek": "A dek with <angle> & ampersand.",
    "pillar": "Team Dynamics & Culture Engineering", "topic": "teams",
    "format": "essay", "read_time": "5 min read", "published_date": "2026-08-02",
    "body_html": "<p>First paragraph.</p>\n        <p>Second.</p>",
}
ENTRY_SLUG = ENTRY["slug"]


def test_firm_byline():
    assert site_builder.BYLINE_NAME == "Metis Advisory Group"
    html = site_builder.render_article(ENTRY)
    assert '<div class="n">Metis Advisory Group</div>' in html, "byline must be the firm"
    for banned in ("Mansoor", "Dr. John", "PsyD", "Founding Partner", "drjohnmansoor"):
        assert banned not in html, "article must not name an individual: %r" % banned
    print("[OK] byline: credited to Metis Advisory Group, no personal name")


def test_no_contact_details():
    html = site_builder.render_article(ENTRY)
    # The only mailto is the reader's own share link, which has no address.
    for m in re.finditer(r'mailto:([^"?]*)', html):
        assert m.group(1) == "", "no email address may appear on the page"
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", html), "no email address may appear on the page"
    for banned in ("Phoenix", "Arizona", "Press &amp; partnerships"):
        assert banned not in html, "no location or press details: %r" % banned
    print("[OK] contact: no email address, location or press details")


def test_site_chrome_hooks():
    html = site_builder.render_article(ENTRY)
    for needle in ('href="../site/site.css"', 'href="../site/article.css"',
                   'src="../site/motion.js"', 'src="../site/insights-feed.js"',
                   'src="../site/article.js"', 'class="read-progress"',
                   'href="../businesses.html"', 'href="../individuals.html"',
                   'data-feed="related"', 'data-topics="teams"', 'data-exclude="a-test-essay"',
                   'href="../insights.html#topic=teams">Teams &amp; Culture</a>',
                   '<time datetime="2026-08-02">Aug 2, 2026</time>',
                   'href="https://www.metisag.com/insights/a-test-essay"'):
        assert needle in html, "missing site hook: %s" % needle
    assert "%%" not in html, "every template token must be filled"
    assert "<p>First paragraph.</p>" in html, "body must be inserted as-is"
    print("[OK] chrome: shared styles, scripts, feed hooks and canonical URL present")


def test_escaping_and_json_ld():
    hostile = dict(ENTRY, title="Close </script><b>x</b>", dek='Quote " and <tag>')
    html = site_builder.render_article(hostile)
    assert "<b>x</b>" not in html, "title must be escaped"
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert ld, "JSON-LD block must be present and must not be closed early"
    data = json.loads(ld.group(1))
    assert data["headline"] == hostile["title"], "JSON-LD must round-trip the title"
    assert data["author"]["@type"] == "Organization", "JSON-LD author is the firm"
    print("[OK] escaping: title/dek escaped, JSON-LD intact and firm-authored")


def test_degrades_without_slug_or_topic():
    html = site_builder.render_article(
        {"title": "T", "dek": "D", "pillar": "P", "format": "field_note",
         "read_time": "2 min read", "published_date": "2026-10-19", "body_html": "<p>x</p>"})
    assert ">Field note<" in html and "This field note comes out of" in html
    assert 'data-exclude="t"' in html, "slug falls back to the slugified title"
    assert "%%" not in html
    print("[OK] fallback: renders without slug or topic")


def test_publisher_stores_firm_byline():
    import os
    import tempfile
    with tempfile.TemporaryDirectory() as site_dir:
        # Keep the publish-history write-back inside the temp dir so the test
        # never touches the repo's real memory/content_history.json.
        saved = content_publisher.CONTENT_HISTORY_PATH
        content_publisher.CONTENT_HISTORY_PATH = os.path.join(site_dir, "history.json")
        try:
            content_publisher.promote_to_site(
                "A body paragraph.\n\nAnother.", "essay", "Team Dynamics & Culture Engineering",
                title="Stored Byline", dek="D", site_dir=site_dir)
        finally:
            content_publisher.CONTENT_HISTORY_PATH = saved
        with open(site_dir + "/content/insights-data.json", encoding="utf-8") as f:
            data = json.load(f)
        assert data["featured"]["byline_name"] == "Metis Advisory Group"
        with open(site_dir + "/insights/stored-byline.html", encoding="utf-8") as f:
            assert "Mansoor" not in f.read()
    print("[OK] publish: data entry and article page carry the firm byline")


def test_essay_cta_links_the_call():
    # t115: the end-of-essay block promises a free call, so it must link to it.
    html = site_builder.render_article(ENTRY)
    cta = html.split('<section class="art-cta">', 1)[1].split("</section>", 1)[0]
    tagged = site_builder.BOOKING_URL + "?utm_source=metisag&amp;utm_content=" + ENTRY_SLUG
    assert 'href="%s"' % tagged in cta, "essay CTA must link the booking call, tagged with its page"
    assert "Book a free call" in cta
    for old in ("Book a call", "Book a free conversation"):
        assert old not in html, "one label for the discovery call: %r" % old
    print("[OK] essay CTA: links the booking call with the site-wide label")


def test_cta_self_check_line_above_button():
    html = site_builder.render_article(ENTRY)
    cta = html[html.index('<section class="art-cta">'):]
    check = cta.index('class="art-cta-check"')
    book = cta.index('class="art-cta-book"')
    assert check < book, "the self-check line sits above the booking button"
    line = cta[check:book]
    assert 'href="../self-check.html?pillar=teams">Leadership self-check</a>' in line,         "links with the topic key, not the pillar display name"
    assert "including Team Dynamics &amp; Culture Engineering, the one this essay sits under" in line
    assert 'href="%s?utm_source=metisag&amp;utm_content=%s"' % (
        site_builder.BOOKING_URL, ENTRY_SLUG) in cta[book:]
    assert "Book a free call" in cta[book:], "the button keeps its label"
    bare = site_builder.render_article(dict(ENTRY, pillar=""))
    assert "two for each pillar. It takes" in bare, "no dangling clause without a pillar"
    plain = site_builder.render_article(dict(ENTRY, topic=""))
    assert 'href="../self-check.html">Leadership self-check</a>' in plain,         "no topic: plain self-check link"
    print("[OK] essay CTA: self-check line with the pillar, above the booking button")


def test_every_booking_link_tagged_with_page():
    # t425: each booking link carries utm_source=metisag and the page slug, so
    # Calendly shows which essay sent a booking. Labels stay as they are.
    from voice_profile import append_cta
    body = site_builder.paragraphs_html(append_cta("The body."))
    html = site_builder.render_article(dict(ENTRY, body_html=body))
    base = site_builder.BOOKING_URL
    tagged = 'href="%s?utm_source=metisag&amp;utm_content=%s"' % (base, ENTRY_SLUG)
    assert 'href="%s"' % base not in html, "no untagged booking link left"
    assert html.count(tagged) == 5, "header x2, essay CTA, footer, body CTA"
    assert html.count("Book a free call") == 4, "labels unchanged"
    print("[OK] booking links: all tagged with utm_source=metisag and the page slug")


if __name__ == "__main__":
    test_firm_byline()
    test_no_contact_details()
    test_site_chrome_hooks()
    test_escaping_and_json_ld()
    test_degrades_without_slug_or_topic()
    test_publisher_stores_firm_byline()
    test_essay_cta_links_the_call()
    test_cta_self_check_line_above_button()
    test_every_booking_link_tagged_with_page()
    print("\nAll article-template tests passed.")
