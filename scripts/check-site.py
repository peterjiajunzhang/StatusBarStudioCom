#!/usr/bin/env python3
"""Static checks for every committed HTML page. Standard library only.

    python3 scripts/check-site.py

Checks: local links, fragments and asset references resolve; no remote scripts,
styles or images; one <h1>, a title, a description and a canonical per page;
JSON-LD parses; hreflang alternates are reciprocal; sitemap.xml lists exactly the
pages that exist; App Store links carry campaign parameters (privacy/ is exempt
because that page is not edited by this work). Exits non-zero on any failure.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = re.search(r"^BASE_URL = '([^']+)'", (ROOT / 'scripts/build-guides.py').read_text(encoding='utf-8'),
                     re.M).group(1)
CAMPAIGN_EXEMPT = {'privacy/index.html'}
VIDEO_LANGUAGES = set(json.loads((ROOT / 'content/status-bar-video.json').read_text(encoding='utf-8'))['versions'])
errors = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.ids, self.h1, self.titles = [], set(), 0, []
        self.description = self.canonical = self.lang = None
        self.alternates, self.json_ld, self.missing_alt, self.remote = {}, [], 0, []
        self._capture = None
        self._buffer = ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self._capture, self._buffer = 'title', ''
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._capture, self._buffer = 'ld', ''
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'):
            self.alternates[a['hreflang']] = a.get('href')
        if tag == 'img' and 'alt' not in a:
            self.missing_alt += 1
        for name in ('href', 'src', 'poster'):
            if name in a and not (tag == 'link' and a.get('rel') in ('canonical', 'alternate')):
                self.refs.append((tag, a[name]))
                if a[name].startswith(('http:', 'https:', '//')) and tag in ('script', 'img', 'source', 'track', 'video', 'link', 'iframe'):
                    self.remote.append(a[name])

    def handle_data(self, data):
        if self._capture:
            self._buffer += data

    def handle_endtag(self, tag):
        if tag == 'title' and self._capture == 'title':
            self.titles.append(self._buffer.strip())
            self._capture = None
        if tag == 'script' and self._capture == 'ld':
            self.json_ld.append(self._buffer)
            self._capture = None


def fail(message):
    errors.append(message)


files = sorted(p for p in ROOT.rglob('*.html') if '.git' not in p.parts)
pages = {}
for file in files:
    page = Page()
    page.feed(file.read_text(encoding='utf-8'))
    pages[file] = page


def site_path(file):
    relative = file.relative_to(ROOT).as_posix()
    return relative[:-len('index.html')] if relative.endswith('index.html') else relative


local_refs = store_links = ld_blocks = 0
campaigns = {}
print('%-58s %-7s %5s %5s %2s %3s' % ('page', 'lang', 'title', 'desc', 'h1', 'ld'))
for file, page in pages.items():
    name = file.relative_to(ROOT).as_posix()
    title = page.titles[0] if page.titles else ''
    print('%-58s %-7s %5d %5d %2d %3d' % (name, page.lang, len(title), len(page.description or ''), page.h1,
                                         len(page.json_ld)))
    if len(page.titles) != 1 or not title:
        fail('%s: needs exactly one non-empty <title>' % name)
    if not page.description:
        fail('%s: missing meta description' % name)
    elif len(page.description) > 160:
        fail('%s: description is %d characters' % (name, len(page.description)))
    if page.h1 != 1:
        fail('%s: has %d <h1>' % (name, page.h1))
    if not page.lang:
        fail('%s: missing lang' % name)
    if page.canonical != BASE_URL + '/' + site_path(file):
        fail('%s: canonical %r does not match BASE_URL + path' % (name, page.canonical))
    if page.missing_alt:
        fail('%s: %d <img> without alt' % (name, page.missing_alt))
    for url in page.remote:
        fail('%s: remote resource %s' % (name, url))
    for block in page.json_ld:
        ld_blocks += 1
        try:
            json.loads(block)
        except ValueError as error:
            fail('%s: JSON-LD does not parse: %s' % (name, error))
    for tag, ref in page.refs:
        parts = urlsplit(ref)
        if parts.scheme in ('http', 'https'):
            if parts.netloc == 'apps.apple.com':
                store_links += 1
                query = parse_qs(parts.query)
                if name in CAMPAIGN_EXEMPT:
                    continue
                if not query.get('pt') or not query.get('ct'):
                    fail('%s: App Store link without campaign parameters: %s' % (name, ref))
                else:
                    campaigns.setdefault(query['ct'][0], set()).add(name)
            continue
        if parts.scheme:
            fail('%s: unexpected scheme in %s' % (name, ref))
            continue
        local_refs += 1
        target = (file.parent / parts.path).resolve() if parts.path else file
        if target.is_dir():
            target = target / 'index.html'
        if ROOT not in target.parents or not target.is_file():
            fail('%s: broken reference %s' % (name, ref))
        elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
            fail('%s: missing fragment %s' % (name, ref))

for file, page in pages.items():
    name = file.relative_to(ROOT).as_posix()
    if not page.alternates:
        continue
    expected = {'en', 'zh-Hans', 'x-default'}
    if name.startswith('watch/'):
        expected = VIDEO_LANGUAGES | {'x-default'}
    if set(page.alternates) != expected:
        fail('%s: hreflang set is %s' % (name, sorted(page.alternates)))
    if page.canonical not in page.alternates.values():
        fail('%s: hreflang alternates do not include the page itself' % name)
    by_canonical = {other.canonical: other for other in pages.values()}
    for tag, href in page.alternates.items():
        other = by_canonical.get(href)
        if other is None:
            fail('%s: hreflang %s points at a page that does not exist: %s' % (name, tag, href))
        elif other.alternates != page.alternates:
            fail('%s: hreflang %s is not reciprocal' % (name, tag))

namespace = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs = [node.text for node in ET.parse(ROOT / 'sitemap.xml').getroot().findall('s:url/s:loc', namespace)]
canonicals = sorted(page.canonical or '' for page in pages.values())
if sorted(locs) != canonicals:
    fail('sitemap.xml URLs differ from page canonicals: %s' % sorted(set(locs) ^ set(canonicals)))

print()
print('BASE_URL            %s' % BASE_URL)
print('HTML pages          %d' % len(pages))
print('sitemap URLs        %d' % len(locs))
print('local references    %d (links, fragments, assets) checked' % local_refs)
print('JSON-LD blocks      %d parsed' % ld_blocks)
print('App Store links     %d' % store_links)
for ct in sorted(campaigns):
    print('  ct=%-36s %d page(s)' % (ct, len(campaigns[ct])))
if errors:
    print('\nFAILED (%d)' % len(errors))
    for message in errors:
        print('  - ' + message)
    sys.exit(1)
print('\nOK: all checks passed')
