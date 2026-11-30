"""Render the localized, self-hosted 28-second product walkthrough."""
from html import escape
from pathlib import Path
import json
import posixpath
from urllib.parse import urlencode


def render_walkthroughs(root: Path, base: str, campaign_provider: str) -> list:
    content = json.loads((root / 'content/status-bar-video.json').read_text(encoding='utf-8'))
    versions = content['versions']
    pages = []
    for code, item in versions.items():
        path = item['page']
        prefix = '../' * path.count('/')
        canonical = base + '/' + path
        media = 'assets/walkthrough/' + code.lower() + '/'
        title = escape(item['title'])
        description = escape(item['summary'], quote=True)
        alternates = {lang: base + '/' + other['page'] for lang, other in versions.items()}
        alternates['x-default'] = base + '/' + versions['en-US']['page']
        alternate_html = '\n'.join(f'    <link rel="alternate" hreflang="{lang}" href="{url}">' for lang, url in alternates.items())
        choices = []
        for lang, other in versions.items():
            label = escape(other['name'])
            if lang == code:
                choices.append(f'<span aria-current="page" lang="{lang}">{label}</span>')
            else:
                href = posixpath.relpath(other['page'], path).rstrip('/') + '/'
                choices.append(f'<a href="{href}" lang="{lang}" hreflang="{lang}">{label}</a>')
        campaign = urlencode({'pt': campaign_provider, 'ct': 'website_video_statusbar'})
        iphone = escape(item['store']['iphone'] + '&' + campaign, quote=True)
        mac = escape(item['store']['mac'] + '&' + campaign, quote=True)
        schema = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': item['title'],
                  'description': item['summary'], 'inLanguage': code, 'duration': 'PT28S',
                  'thumbnailUrl': base + '/' + media + 'cover.jpg', 'contentUrl': base + '/' + media + 'film.mp4',
                  'uploadDate': content['date'], 'url': canonical}
        page = f'''<!doctype html>
<html lang="{code}">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title} — Status Bar Studio</title>
    <meta name="description" content="{description}">
    <meta property="og:type" content="video.other">
    <meta property="og:title" content="{title}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{base}/{media}cover.jpg">
    <meta property="og:description" content="{description}">
    <link rel="canonical" href="{canonical}">
{alternate_html}
    <link rel="icon" href="{prefix}assets/favicon.png">
    <link rel="stylesheet" href="{prefix}styles.css?v=1.2.0">
    <link rel="stylesheet" href="{prefix}walkthrough.css">
    <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  </head>
  <body>
    <header class="site-header"><a class="brand" href="{prefix}"><img src="{prefix}assets/app-icon.webp" width="32" height="32" alt=""><span>Status Bar Studio</span></a></header>
    <main class="watch-page section-shell">
      <h1>{title}</h1>
      <details class="watch-language">
        <summary>{escape(item['languageLabel'])} · <bdi>{escape(item['name'])}</bdi></summary>
        <nav aria-label="{escape(item['languageLabel'])}">{''.join(choices)}</nav>
      </details>
      <video width="1920" height="1080" controls playsinline preload="none" poster="{prefix}{media}cover.jpg" aria-label="{title}">
        <source src="{prefix}{media}film.mp4" type="video/mp4">
        <track kind="captions" src="{prefix}{media}captions.vtt" srclang="{code}" label="{escape(item['name'])}" default>
        <a href="{prefix}{media}film.mp4">{escape(item['downloadLabel'])}</a>
      </video>
      <p class="watch-description">{escape(item['summary'])}</p>
      <div class="watch-downloads"><a class="button button-primary" href="{iphone}">{escape(item['iphoneLabel'])}</a><a class="button watch-mac" href="{mac}">{escape(item['macLabel'])}</a></div>
    </main>
  </body>
</html>
'''
        destination = root / path / 'index.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(page, encoding='utf-8')
        pages.append({'path': path, 'date': content['date']})
    return pages
