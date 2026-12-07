#!/usr/bin/env python3
"""Asset Rama article audit. Run from the repo root:  python3 scripts/audit_articles.py

Runs the checks the hourly/weekly review used to repeat by hand, over every
file in articles/:

  1. tag balance (every opened non-void tag is closed in order)
  2. every internal href/src resolves to a real file
  3. <title> present, 15-75 characters
  4. <meta name="description"> present, at most 160 characters, and identical to
     og:description and twitter:description (one fact, three places)
  5. <link rel="canonical"> present and pointing at this exact file
  6. og:title present and identical to <title>
  7. exactly one <h1>
  8. every application/ld+json block parses, and an Article block carries
     headline, datePublished, dateModified, author and mainEntityOfPage
  9. a breadcrumb back to ../lessons.html

Exit code 0 = all clear, 1 = at least one failure. No network access, no writes.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / 'articles'
SITE = 'https://lemberam15.github.io/assetrama'
VOID = {'br', 'img', 'meta', 'link', 'input', 'hr', 'source', 'area', 'base',
        'col', 'embed', 'param', 'track', 'wbr'}
MAX_DESC = 160
MIN_TITLE, MAX_TITLE = 15, 75

fails, notes = [], []


class Balance(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.err = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        elif any(t == tag for t, _ in self.stack):
            self.err.append('line %d: </%s> closes a still-open <%s>'
                            % (self.getpos()[0], tag, self.stack[-1][0]))
            while self.stack and self.stack.pop()[0] != tag:
                pass
        else:
            self.err.append('line %d: stray </%s>' % (self.getpos()[0], tag))


def check_tags(p, text):
    b = Balance()
    b.feed(text)
    rel = p.relative_to(ROOT)
    for e in b.err:
        fails.append('%s: %s' % (rel, e))
    for t, line in b.stack:
        fails.append('%s: <%s> opened at line %d never closed' % (rel, t, line))


LINK = re.compile(r'(?:href|src)="([^"]+)"')


def check_links(p, text):
    for raw in LINK.findall(text):
        u = raw.strip()
        if not u or u.startswith(('#', 'mailto:', 'tel:', 'data:', 'javascript:')):
            continue
        rootrel = False
        if u.startswith(SITE):
            u = u[len(SITE):].lstrip('/') or 'index.html'
            rootrel = True
        elif urlparse(u).scheme or u.startswith('//'):
            continue
        u = unquote(u.split('#')[0].split('?')[0])
        if not u:
            continue
        target = ((ROOT if rootrel else p.parent) / u).resolve()
        if not target.exists():
            fails.append('%s: dead link %s' % (p.relative_to(ROOT), raw))


def meta(text, attr, name):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(name)), text)
    return m.group(1) if m else None


def check_head(p, text):
    rel = p.relative_to(ROOT)
    title = re.search(r'<title>(.*?)</title>', text, re.S)
    title = title.group(1).strip() if title else None
    if not title:
        fails.append('%s: no <title>' % rel)
    elif not (MIN_TITLE <= len(title) <= MAX_TITLE):
        fails.append('%s: <title> is %d chars, want %d-%d'
                     % (rel, len(title), MIN_TITLE, MAX_TITLE))

    desc = meta(text, 'name', 'description')
    if not desc:
        fails.append('%s: no meta description' % rel)
    else:
        if len(desc) > MAX_DESC:
            fails.append('%s: meta description is %d chars, over %d'
                         % (rel, len(desc), MAX_DESC))
        for key in ('og:description', 'twitter:description'):
            other = meta(text, 'property', key) or meta(text, 'name', key)
            if other is not None and other != desc:
                fails.append('%s: %s differs from the meta description' % (rel, key))

    og_title = meta(text, 'property', 'og:title')
    if not og_title:
        fails.append('%s: no og:title' % rel)
    elif title and og_title != title:
        fails.append('%s: og:title differs from <title>' % rel)

    canon = re.search(r'<link rel="canonical" href="([^"]+)"', text)
    want = '%s/%s' % (SITE, p.relative_to(ROOT).as_posix())
    if not canon:
        fails.append('%s: no canonical' % rel)
    elif canon.group(1) != want:
        fails.append('%s: canonical is %s, want %s' % (rel, canon.group(1), want))

    h1 = len(re.findall(r'<h1[ >]', text))
    if h1 != 1:
        fails.append('%s: %d <h1> tags, want exactly 1' % (rel, h1))

    if '../lessons.html' not in text:
        fails.append('%s: no breadcrumb link back to ../lessons.html' % rel)


LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def check_jsonld(p, text):
    rel = p.relative_to(ROOT)
    blocks = LD.findall(text)
    if not blocks:
        fails.append('%s: no JSON-LD' % rel)
        return
    types = []
    for raw in blocks:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            fails.append('%s: JSON-LD does not parse (%s)' % (rel, e))
            continue
        types.append(data.get('@type'))
        if data.get('@type') == 'Article':
            for key in ('headline', 'datePublished', 'dateModified',
                        'author', 'mainEntityOfPage'):
                if not data.get(key):
                    fails.append('%s: Article JSON-LD has no %s' % (rel, key))
    for need in ('Article', 'BreadcrumbList'):
        if need not in types:
            fails.append('%s: no %s JSON-LD' % (rel, need))


def main():
    pages = sorted(ART.glob('*.html'))
    if not pages:
        print('no articles found under %s' % ART)
        return 1
    for p in pages:
        text = p.read_text(encoding='utf-8')
        check_tags(p, text)
        check_links(p, text)
        check_head(p, text)
        check_jsonld(p, text)
    print('  articles checked: %d' % len(pages))
    for n in notes:
        print('  ' + n)
    if fails:
        print('\nFAIL — %d problem(s):' % len(fails))
        for f in fails:
            print('  - ' + f)
        return 1
    print('\nPASS — tag balance, links, titles, descriptions, canonicals, '
          'og tags, h1 and JSON-LD all clean.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
