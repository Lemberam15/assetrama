#!/usr/bin/env python3
"""Asset Rama — one source of truth for page dates.

Closes two items in IMPROVEMENT_LOG.md:
  * [17/11/2026] sitemap `lastmod` was hand-typed and kept drifting.
  * [18/12/2026] every article's JSON-LD `dateModified` equalled `datePublished`
    and no article showed a visible review date.

How it works
------------
`scripts/lastmod.json` maps a page path to the date it last changed.
  * In a clone with real history the date is read from git
    (`git log -1 --format=%cs -- <path>`), so it is a fact, not a guess.
  * In a shallow clone git returns nothing for older files; those entries are
    left as they are. Seed or repair them with
    `python3 scripts/build_dates.py --seed <file>`, where <file> holds one
    `<path> <YYYY-MM-DD>` pair per line (the GitHub commits API gives this).

It then rewrites, idempotently:
  * sitemap.xml — refreshes every `lastmod`, appends any page missing from it
  * articles/*.html — `dateModified` in the Article JSON-LD, plus a visible
    "Updated D Mon YYYY" line under the byline when the date is later than
    `datePublished`
  * calculator pages — `dateModified` in the WebApplication JSON-LD where present

Run from the repo root. Exit code 0 = wrote changes (or none), 1 = problem.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://lemberam15.github.io/assetrama'
CACHE = ROOT / 'scripts' / 'lastmod.json'
SITEMAP = ROOT / 'sitemap.xml'
TODAY = __import__('datetime').date.today().isoformat()
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def pages():
    out = [p.relative_to(ROOT).as_posix() for p in ROOT.glob('*.html')]
    out += [p.relative_to(ROOT).as_posix() for p in ROOT.glob('articles/*.html')]
    return sorted(p for p in out if not Path(p).name.startswith('google'))


def is_shallow():
    r = subprocess.run(['git', 'rev-parse', '--is-shallow-repository'],
                       cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() == 'true'


SHALLOW = is_shallow()


def grafts():
    """Commit hashes that a shallow clone treats as roots."""
    f = ROOT / '.git' / 'shallow'
    return set(f.read_text().split()) if f.exists() else set()


GRAFTS = grafts()


def git_date(path):
    # A shallow clone grafts every older file onto the boundary commit, so
    # `git log -- <path>` reports that commit's date for all of them. Only
    # trust a commit that is inside the clone, i.e. not a graft point.
    try:
        r = subprocess.run(['git', 'log', '-1', '--format=%H %cs', '--', path],
                           cwd=ROOT, capture_output=True, text=True, timeout=20)
        bits = r.stdout.strip().split()
        if len(bits) != 2 or bits[0] in GRAFTS:
            return None
        return bits[1] if re.fullmatch(r'\d{4}-\d{2}-\d{2}', bits[1]) else None
    except Exception:
        return None


def pretty(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)


def main():
    seed = None
    if '--seed' in sys.argv:
        seed = Path(sys.argv[sys.argv.index('--seed') + 1])

    if SHALLOW:
        print('note: shallow clone — commits beyond the graft are ignored; '
              'seed older pages with --seed')
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if seed:
        for line in seed.read_text().splitlines():
            bits = line.split()
            if len(bits) == 2 and re.fullmatch(r'\d{4}-\d{2}-\d{2}', bits[1][:10]):
                cache[bits[0]] = bits[1][:10]

    changed = 0
    for p in pages():
        d = git_date(p)
        if d and cache.get(p) != d:
            cache[p] = d
            changed += 1
        cache.setdefault(p, TODAY)
    CACHE.write_text(json.dumps(dict(sorted(cache.items())), indent=1) + '\n')
    print('lastmod cache: %d pages, %d refreshed from git' % (len(cache), changed))

    # ------------------------------------------------------------ sitemap
    xml = SITEMAP.read_text()
    entries = re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]*)</lastmod>'
                         r'<changefreq>([^<]*)</changefreq><priority>([^<]*)</priority></url>', xml)
    if not entries:
        sys.exit('sitemap: could not parse any <url> entries')
    seen, out = set(), []
    for loc, _old, freq, pri in entries:
        rel = loc.replace(SITE + '/', '')
        if rel == '':
            rel = 'index.html'
        if rel not in cache:
            out.append((loc, _old, freq, pri))
            continue
        seen.add(rel)
        out.append((loc, cache[rel], freq, pri))
    added = []
    for p in pages():
        if p in seen or p == '404.html':
            continue
        is_calc = p.count('/') == 0
        out.append(('%s/%s' % (SITE, p), cache[p], 'weekly', '0.9' if is_calc else '0.8'))
        added.append(p)
    body = '\n'.join('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq>'
                     '<priority>%s</priority></url>' % e for e in out)
    new_xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + body + '\n</urlset>\n')
    SITEMAP.write_text(new_xml)
    print('sitemap: %d urls, %d added %s' % (len(out), len(added), added or ''))

    # ------------------------------------------------------------ articles
    stamped = 0
    for f in sorted(ROOT.glob('articles/*.html')):
        rel = f.relative_to(ROOT).as_posix()
        h = f.read_text()
        pub = re.search(r'"datePublished": "(\d{4}-\d{2}-\d{2})"', h)
        if not pub:
            continue
        published = pub.group(1)
        target = cache.get(rel, TODAY)
        orig = h
        h = re.sub(r'"dateModified": "\d{4}-\d{2}-\d{2}"', '"dateModified": "%s"' % target, h, count=1)
        if target != published:
            line = '<span>Updated <time datetime="%s">%s</time></span>' % (target, pretty(target))
            m = re.search(r'<div class="art-meta">(.*?)</div>', h, re.S)
            if m:
                block = m.group(1)
                if 'Updated <time' in block:
                    block2 = re.sub(r'<span>Updated <time datetime="[^"]*">[^<]*</time></span>', line, block)
                else:
                    block2 = re.sub(r'(<span>\d+ min read</span>)', r'\1' + line, block, count=1)
                h = h[:m.start(1)] + block2 + h[m.end(1):]
        if h != orig:
            f.write_text(h)
            stamped += 1
    print('articles: %d stamped' % stamped)

    # ------------------------------------------------------------ calculators
    calc = 0
    for f in sorted(ROOT.glob('*.html')):
        rel = f.name
        h = f.read_text()
        if '"WebApplication"' not in h or '"dateModified"' not in h:
            continue
        new = re.sub(r'("dateModified": ")\d{4}-\d{2}-\d{2}(")', r'\g<1>%s\g<2>' % cache.get(rel, TODAY), h, count=1)
        if new != h:
            f.write_text(new)
            calc += 1
    print('calculators: %d WebApplication dateModified refreshed' % calc)


if __name__ == '__main__':
    main()
