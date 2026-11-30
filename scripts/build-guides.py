#!/usr/bin/env python3
"""Render the guide pages and sitemap.xml from content/guides.json.

Python 3 standard library only. The generated HTML is committed, so hosting stays
buildless; run this only after editing content/guides.json or BASE_URL:

    python3 scripts/build-guides.py
    python3 scripts/check-site.py

Running it twice produces identical files.
"""
from html import escape, unescape
from pathlib import Path
import json
import re
from video_walkthrough import render_walkthroughs

# The one place the public origin lives. For a custom domain, change this line
# (no trailing slash) and run the script again.
BASE_URL = 'https://peterjiajunzhang.github.io/StatusBarStudioCom'

APP_NAME = 'Status Bar Studio'
APP_ID = '6801398367'
# Campaign provider token copied from the owner's other site. It has NOT been
# confirmed for this app in App Store Connect; see README (2026-11-15).
CAMPAIGN_PT = '128765534'
SOCIAL_IMAGE = 'assets/release-1.2/social-poster.png'
SOCIAL_IMAGE_SIZE = (1200, 514)
STYLE_VERSION = '1.2.0'
GUIDE_STYLE_VERSION = '20261115'

ROOT = Path(__file__).resolve().parent.parent
CONTENT = json.loads((ROOT / 'content/guides.json').read_text(encoding='utf-8'))
LOCALES = CONTENT['locales']
GUIDES = CONTENT['guides']
DEFAULT_LOCALE = 'en'
EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
             'August', 'September', 'October', 'November', 'December']
written = []


# ---------- URLs ----------

def abs_url(path=''):
    return BASE_URL + '/' + path


def guide_path(locale, slug=''):
    prefix = LOCALES[locale]['dir']
    return (prefix + '/' if prefix else '') + 'guides/' + (slug + '/' if slug else '')


def rel(page, target=''):
    """Relative link from a generated page to a site path, so the same HTML works
    under the github.io project sub-path and at the root of a custom domain."""
    return '../' * page['path'].count('/') + target


def campaign(page):
    return 'website_guide_%s_%s' % (page['campaign'], CONTENT['campaignDate'])


def store_url(ct):
    return 'https://apps.apple.com/app/apple-store/id%s?pt=%s&ct=%s&mt=8' % (APP_ID, CAMPAIGN_PT, ct)


def mac_store_url(ct):
    return 'https://apps.apple.com/app/id%s?platform=mac&pt=%s&ct=%s' % (APP_ID, CAMPAIGN_PT, ct)


# ---------- small text helpers ----------

def attr(value):
    return escape(value, quote=True)


def display_date(iso, locale):
    year, month, day = (int(part) for part in iso.split('-'))
    if locale == 'zh-hans':
        return '%d 年 %d 月 %d 日' % (year, month, day)
    return '%s %d, %d' % (EN_MONTHS[month - 1], day, year)


def link_target(target, page):
    name, _, fragment = target.partition('#')
    fragment = '#' + fragment if fragment else ''
    if name == 'home':
        return rel(page) + fragment, False
    if name == 'guides':
        return rel(page, guide_path(page['locale'])), False
    if name == 'video':
        return rel(page, 'watch/zh-cn/' if page['locale'] == 'zh-hans' else 'watch/'), False
    if name == 'privacy':
        return rel(page, 'privacy/'), False
    if name.startswith('guide:'):
        slug = name[len('guide:'):]
        assert any(guide['slug'] == slug for guide in GUIDES), 'Unknown guide link: ' + target
        return rel(page, guide_path(page['locale'], slug)), False
    if name == 'app':
        return store_url(campaign(page)), True
    if name == 'mac':
        return mac_store_url(campaign(page)), True
    raise ValueError('Unknown link target %r on %s' % (target, page['path']))


def inline(text, page):
    """Escape text, then apply the three inline marks the content file may use:
    `code`, **strong** and [label](target)."""
    out = escape(text, quote=False)
    out = re.sub(r'`([^`]+)`', r'<code>\1</code>', out)
    out = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', out)

    def replace(match):
        href, external = link_target(match.group(2), page)
        extra = ' rel="noopener"' if external else ''
        return '<a href="%s"%s>%s</a>' % (attr(href), extra, match.group(1))

    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', replace, out)


def json_ld(value):
    body = json.dumps(value, ensure_ascii=False).replace('</', '<\\/')
    return '<script type="application/ld+json">' + body + '</script>'


# ---------- page parts ----------

def device_table(page):
    ui = LOCALES[page['locale']]['ui']
    rows = ''.join(
        '\n            <tr><td>%s</td><td>%s</td></tr>' % (escape(item['size']), escape(item[page['locale']]))
        for item in CONTENT['devices'])
    return ('        <div class="guide-table"><table><caption>%s</caption><thead><tr><th scope="col">%s</th>'
            '<th scope="col">%s</th></tr></thead><tbody>%s\n          </tbody></table></div>\n') % (
        escape(ui['devicesCaption']), escape(ui['devicesSize']), escape(ui['devicesModels']), rows)


def render_block(block, page):
    pad = '        '
    if 'p' in block:
        return '%s<p>%s</p>\n' % (pad, inline(block['p'], page))
    for tag in ('ol', 'ul'):
        if tag in block:
            items = ''.join('\n%s  <li>%s</li>' % (pad, inline(item, page)) for item in block[tag])
            return '%s<%s>%s\n%s</%s>\n' % (pad, tag, items, pad, tag)
    if 'code' in block:
        return '%s<pre><code>%s</code></pre>\n' % (pad, escape(block['code'], quote=False))
    if 'figure' in block:
        figure = block['figure']
        assert figure['src'].startswith('assets/'), 'Guides reuse existing assets only.'
        assert (ROOT / figure['src']).is_file(), 'Missing asset: ' + figure['src']
        kind = ' is-phone' if figure['kind'] == 'phone' else ''
        return ('%s<figure class="guide-figure%s"><img src="%s" width="%d" height="%d" loading="lazy" '
                'decoding="async" alt="%s"><figcaption>%s</figcaption></figure>\n') % (
            pad, kind, attr(rel(page, figure['src'])), figure['width'], figure['height'],
            attr(figure['alt']), inline(figure['caption'], page))
    if 'devices' in block:
        return device_table(page)
    raise ValueError('Unknown block: %r' % block)


def head(page, title, description, og_type, structured):
    locale = LOCALES[page['locale']]
    url = abs_url(page['path'])
    lines = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="description" content="%s">' % attr(description),
        '<meta name="theme-color" content="#f7f8ff">',
        '<meta property="og:type" content="%s">' % og_type,
        '<meta property="og:site_name" content="%s">' % APP_NAME,
        '<meta property="og:locale" content="%s">' % locale['ogLocale'],
    ]
    lines += ['<meta property="og:locale:alternate" content="%s">' % other['ogLocale']
              for key, other in LOCALES.items() if key != page['locale']]
    lines += [
        '<meta property="og:title" content="%s">' % attr(title),
        '<meta property="og:description" content="%s">' % attr(description),
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="%s">' % abs_url(SOCIAL_IMAGE),
        '<meta property="og:image:width" content="%d">' % SOCIAL_IMAGE_SIZE[0],
        '<meta property="og:image:height" content="%d">' % SOCIAL_IMAGE_SIZE[1],
        '<link rel="canonical" href="%s">' % url,
    ]
    lines += ['<link rel="alternate" hreflang="%s" href="%s">' % (other['tag'], abs_url(page['alternates'][key]))
              for key, other in LOCALES.items()]
    lines += [
        '<link rel="alternate" hreflang="x-default" href="%s">' % abs_url(page['alternates'][DEFAULT_LOCALE]),
        '<link rel="icon" href="%s">' % rel(page, 'assets/favicon.png'),
        '<title>%s</title>' % escape(title, quote=False),
        '<link rel="stylesheet" href="%s?v=%s">' % (rel(page, 'styles.css'), STYLE_VERSION),
        '<link rel="stylesheet" href="%s?v=%s">' % (rel(page, 'guides.css'), GUIDE_STYLE_VERSION),
        json_ld(structured),
    ]
    return '  <head>\n' + ''.join('    %s\n' % line for line in lines) + '  </head>\n'


def header(page, on_index):
    locale = LOCALES[page['locale']]
    ui = locale['ui']
    current = ' aria-current="page"' if on_index else ''
    switches = ''.join(
        '\n        <a href="%s" lang="%s" hreflang="%s">%s</a>' % (
            rel(page, page['alternates'][key]), other['tag'], other['tag'], escape(other['name']))
        for key, other in LOCALES.items() if key != page['locale'])
    return (
        '    <a class="skip-link" href="#main-content">%s</a>\n'
        '    <header class="site-header guide-header">\n'
        '      <a class="brand" href="%s" aria-label="%s"><img src="%s" width="32" height="32" alt="">'
        '<span>%s</span></a>\n'
        '      <nav class="guide-nav" aria-label="%s">\n'
        '        <a href="%s"%s>%s</a>%s\n'
        '        <a class="nav-cta" href="%s" rel="noopener">%s <span aria-hidden="true">↗</span></a>\n'
        '      </nav>\n'
        '    </header>\n') % (
        escape(ui['skip']), rel(page), attr(ui['homeAria']), rel(page, 'assets/app-icon.webp'), APP_NAME,
        attr(ui['navAria']), rel(page, guide_path(page['locale'])), current, escape(ui['guides']), switches,
        attr(store_url(campaign(page))), escape(ui['getApp']))


def breadcrumb(page, title=None):
    ui = LOCALES[page['locale']]['ui']
    parts = ['<a href="%s">%s</a>' % (rel(page), escape(ui['home']))]
    if title is None:
        parts.append('<span aria-current="page">%s</span>' % escape(ui['guides']))
    else:
        parts.append('<a href="%s">%s</a>' % (rel(page, guide_path(page['locale'])), escape(ui['guides'])))
        parts.append('<span aria-current="page">%s</span>' % escape(title, quote=False))
    return '      <nav class="breadcrumb" aria-label="%s">%s</nav>\n' % (
        attr(ui['breadcrumbAria']), ' <span aria-hidden="true">›</span> '.join(parts))


def breadcrumb_ld(page, title=None):
    ui = LOCALES[page['locale']]['ui']
    items = [(ui['home'], abs_url()), (ui['guides'], abs_url(guide_path(page['locale'])))]
    if title is not None:
        items.append((title, abs_url(page['path'])))
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': position, 'name': name, 'item': item}
        for position, (name, item) in enumerate(items, 1)]}


def call_to_action(page):
    ui = LOCALES[page['locale']]['ui']
    ct = campaign(page)
    return (
        '      <section class="guide-cta" aria-labelledby="cta-title">\n'
        '        <h2 id="cta-title">%s</h2>\n'
        '        <p>%s</p>\n'
        '        <div class="guide-cta-actions">\n'
        '          <a class="button button-primary" href="%s" rel="noopener">%s <span aria-hidden="true">↗</span></a>\n'
        '          <a class="text-link" href="%s" rel="noopener">%s <span aria-hidden="true">↗</span></a>\n'
        '        </div>\n'
        '      </section>\n') % (
        escape(ui['ctaTitle']), inline(ui['ctaText'], page), attr(store_url(ct)), escape(ui['download']),
        attr(mac_store_url(ct)), escape(ui['downloadMac']))


def footer(page):
    ui = LOCALES[page['locale']]['ui']
    year = CONTENT['modified'][:4]
    return (
        '    <footer class="site-footer section-shell">\n'
        '      <a class="brand" href="%s"><img src="%s" width="28" height="28" alt=""><span>%s</span></a>\n'
        '      <div class="footer-links"><a href="%s">%s</a><a href="%s">%s</a><a href="%s">%s</a>'
        '<a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/" rel="noopener">%s</a>'
        '<span>© %s %s</span></div>\n'
        '    </footer>\n') % (
        rel(page), rel(page, 'assets/app-icon.webp'), APP_NAME,
        rel(page), escape(ui['homeFooter']), rel(page, guide_path(page['locale'])), escape(ui['guides']),
        rel(page, 'privacy/'), escape(ui['privacy']), escape(ui['terms']), year, APP_NAME)


def document(page, head_html, main_html, on_index):
    return ('<!doctype html>\n<html lang="%s">\n%s  <body>\n%s%s%s  </body>\n</html>\n') % (
        LOCALES[page['locale']]['tag'], head_html, header(page, on_index), main_html, footer(page))


# ---------- pages ----------

def organization():
    return {'@type': 'Organization', 'name': APP_NAME, 'url': abs_url(),
            'logo': abs_url('assets/app-icon.webp')}


def render_guide(guide, locale_key):
    copy = guide['locales'][locale_key]
    ui = LOCALES[locale_key]['ui']
    page = {
        'locale': locale_key,
        'path': guide_path(locale_key, guide['slug']),
        'campaign': guide['campaign'],
        'alternates': {key: guide_path(key, guide['slug']) for key in LOCALES},
    }
    url = abs_url(page['path'])
    structured = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', '@id': url + '#article', 'headline': copy['title'],
         'description': copy['description'], 'inLanguage': LOCALES[locale_key]['tag'],
         'mainEntityOfPage': url, 'image': abs_url(SOCIAL_IMAGE),
         'datePublished': CONTENT['published'], 'dateModified': CONTENT['modified'],
         'author': organization(), 'publisher': organization(),
         'about': {'@type': 'SoftwareApplication', '@id': abs_url('#app'), 'name': APP_NAME, 'url': abs_url()}},
        breadcrumb_ld(page, copy['title'])]}

    sections = ''
    for section in copy['sections']:
        sections += '        <h2>%s</h2>\n' % inline(section['heading'], page)
        sections += ''.join(render_block(block, page) for block in section['blocks'])

    related = ''.join(
        '\n          <li><a href="%s">%s</a></li>' % (
            rel(page, guide_path(locale_key, other['slug'])), escape(other['locales'][locale_key]['title'], quote=False))
        for other in GUIDES if other['slug'] != guide['slug'])

    main = (
        '    <main id="main-content" class="legal-page guide-page section-shell">\n'
        '%s'
        '      <p class="eyebrow">%s</p>\n'
        '      <h1>%s</h1>\n'
        '      <p class="legal-updated">%s</p>\n'
        '      <div class="guide-answer"><p>%s</p></div>\n'
        '      <div class="legal-content guide-content">\n%s      </div>\n'
        '%s'
        '      <nav class="guide-related" aria-labelledby="related-title">\n'
        '        <h2 id="related-title">%s</h2>\n'
        '        <ul>%s\n        </ul>\n'
        '      </nav>\n'
        '      <a class="back-link" href="%s">%s</a>\n'
        '    </main>\n') % (
        breadcrumb(page, copy['title']), escape(ui['eyebrow']), escape(copy['title'], quote=False),
        escape(ui['updated'].replace('{date}', display_date(CONTENT['modified'], locale_key))),
        inline(copy['answer'], page), sections, call_to_action(page), escape(ui['related']), related,
        rel(page), escape(ui['backHome']))
    write(page['path'], document(page, head(page, copy['metaTitle'], copy['description'], 'article', structured),
                                 main, on_index=False))
    return page


def render_index(locale_key):
    copy = CONTENT['index'][locale_key]
    page = {
        'locale': locale_key,
        'path': guide_path(locale_key),
        'campaign': 'index',
        'alternates': {key: guide_path(key) for key in LOCALES},
    }
    url = abs_url(page['path'])
    structured = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': copy['h1'],
         'description': copy['description'], 'inLanguage': LOCALES[locale_key]['tag'],
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [
             {'@type': 'ListItem', 'position': position, 'name': guide['locales'][locale_key]['title'],
              'url': abs_url(guide_path(locale_key, guide['slug']))}
             for position, guide in enumerate(GUIDES, 1)]}},
        breadcrumb_ld(page)]}
    cards = ''.join(
        '        <a class="guide-card" href="%s"><h2>%s</h2><p>%s</p></a>\n' % (
            rel(page, guide_path(locale_key, guide['slug'])),
            escape(guide['locales'][locale_key]['title'], quote=False),
            escape(guide['locales'][locale_key]['card'], quote=False))
        for guide in GUIDES)
    main = (
        '    <main id="main-content" class="legal-page guide-page section-shell">\n'
        '%s'
        '      <p class="eyebrow">%s</p>\n'
        '      <h1>%s</h1>\n'
        '      <div class="guide-answer"><p>%s</p></div>\n'
        '      <div class="guide-list">\n%s      </div>\n'
        '%s'
        '      <a class="back-link" href="%s">%s</a>\n'
        '    </main>\n') % (
        breadcrumb(page), escape(LOCALES[locale_key]['ui']['eyebrow']), escape(copy['h1'], quote=False),
        inline(copy['lede'], page), cards, call_to_action(page), rel(page),
        escape(LOCALES[locale_key]['ui']['backHome']))
    write(page['path'], document(page, head(page, copy['metaTitle'], copy['description'], 'website', structured),
                                 main, on_index=True))
    return page


def write(path, text):
    target = ROOT / path / 'index.html' if path.endswith('/') else ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists() or target.read_text(encoding='utf-8') != text:
        target.write_text(text, encoding='utf-8')
    written.append(path)


# ---------- hand-written pages: keep their absolute URLs on BASE_URL ----------

def homepage_app_ld(text):
    description = unescape(re.search(r'<meta name="description" content="([^"]*)">', text).group(1))
    value = {
        '@context': 'https://schema.org',
        '@type': 'SoftwareApplication',
        '@id': abs_url('#app'),
        'name': APP_NAME,
        'description': description,
        'applicationCategory': 'UtilitiesApplication',
        'operatingSystem': ['iOS', 'macOS'],
        'url': abs_url(),
        'image': abs_url(SOCIAL_IMAGE),
        'downloadUrl': 'https://apps.apple.com/app/id' + APP_ID,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    }
    body = json.dumps(value, ensure_ascii=False, indent=2).replace('</', '<\\/')
    body = '\n'.join('    ' + line for line in body.split('\n'))
    return '<script type="application/ld+json">\n' + body + '\n    </script>'


def sync_static_page(file_path, site_path, app_ld=False):
    """Point canonical/Open Graph URLs of a hand-written page at BASE_URL. With the
    current BASE_URL this leaves the file byte-identical; it exists so a domain move
    is one constant plus a rebuild. Nothing else in these pages is touched."""
    target = ROOT / file_path
    text = target.read_text(encoding='utf-8')
    url = abs_url(site_path)
    new = re.sub(r'(<link rel="canonical" href=")[^"]*(">)', lambda m: m.group(1) + url + m.group(2), text)
    new = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + url + m.group(2), new)
    new = re.sub(r'(<meta property="og:image" content=")[^"]*?(/assets/[^"]*">)',
                 lambda m: m.group(1) + BASE_URL + m.group(2), new)
    if app_ld:
        block = homepage_app_ld(new)
        pattern = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)
        if pattern.search(new):
            new = pattern.sub(lambda m: block, new, count=1)
        else:
            new = new.replace('  </head>', '    ' + block + '\n  </head>', 1)
    if new != text:
        target.write_text(new, encoding='utf-8')


# ---------- sitemap ----------

def build_sitemap(pages, videos):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for static in CONTENT['staticPages']:
        out.append('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (abs_url(static['path']), static['lastmod']))
    for page in pages:
        out.append('  <url>')
        out.append('    <loc>%s</loc>' % abs_url(page['path']))
        out.append('    <lastmod>%s</lastmod>' % CONTENT['modified'])
        for key, other in LOCALES.items():
            out.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (
                other['tag'], abs_url(page['alternates'][key])))
        out.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % abs_url(
            page['alternates'][DEFAULT_LOCALE]))
        out.append('  </url>')
    for video in videos:
        out.append('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (abs_url(video['path']), video['date']))
    out.append('</urlset>')
    write('sitemap.xml', '\n'.join(out) + '\n')


def validate():
    assert not BASE_URL.endswith('/'), 'BASE_URL has no trailing slash.'
    assert CONTENT['published'] <= CONTENT['modified']
    assert DEFAULT_LOCALE in LOCALES
    slugs = [guide['slug'] for guide in GUIDES]
    assert len(slugs) == len(set(slugs)), 'Guide slugs must be unique.'
    for guide in GUIDES:
        assert re.fullmatch(r'[a-z0-9_]+', guide['campaign']), 'Campaign slug: lowercase letters, digits, underscore.'
        assert len(campaign({'campaign': guide['campaign']})) <= 40, 'Campaign tokens are limited to 40 characters.'
        assert set(guide['locales']) == set(LOCALES), guide['slug'] + ' needs every language.'
        for copy in guide['locales'].values():
            assert all(copy.get(key) for key in ('title', 'metaTitle', 'description', 'card', 'answer', 'sections'))
    for item in CONTENT['devices']:
        assert all(item.get(key) for key in ['size'] + list(LOCALES))
    assert set(CONTENT['index']) == set(LOCALES)


def main():
    validate()
    pages = []
    for locale_key in LOCALES:
        pages.append(render_index(locale_key))
        pages += [render_guide(guide, locale_key) for guide in GUIDES]
    sync_static_page('index.html', '', app_ld=True)
    sync_static_page('privacy/index.html', 'privacy/')
    videos = render_walkthroughs(ROOT, BASE_URL, CAMPAIGN_PT)
    build_sitemap(pages, videos)
    print('Rendered %d guide pages (%d guides x %d languages + %d indexes); sitemap lists %d URLs. BASE_URL=%s' % (
        len(pages), len(GUIDES), len(LOCALES), len(LOCALES), len(pages) + len(CONTENT['staticPages']) + len(videos), BASE_URL))


if __name__ == '__main__':
    main()
