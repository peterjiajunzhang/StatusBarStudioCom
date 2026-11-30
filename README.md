# Status Bar Studio website

Public site: https://peterjiajunzhang.github.io/StatusBarStudioCom/

## Current content — 1.2.0, November 12, 2026

The iOS and native Mac versions were read back from App Store Connect as
`READY_FOR_SALE` / `READY_FOR_DISTRIBUTION`, both downloadable. Website product
copy is based on those live English descriptions and the approved 1.2.0 media.
The homepage is in English. The narrated walkthrough and the app support eight languages.

- Duo inner/outer displays and portrait/landscape screenshot layouts; keep-original
  and review behavior for absent/uncertain status bars.
- Native Mac import, comparison, zoom, color sampling, batch-folder export.
- iOS 26/27 style matching on supported profiles; no claim that every iPhone uses iOS 27.
- Free White/Black single-image preset; original-size PNG export and original-file protection.
- Pro styles, custom time/battery, up-to-50 batches, item locks/exclusions, and local workspaces.
- Same-account Pro restoration across iPhone and Mac; images and workspaces do not auto-sync.
- Annual/Monthly/Lifetime options without hardcoded prices or Lifetime offer-code promotion.
- Eight iPhone and six Mac store screenshots, two native Duo pages, and the approved
  24-second product movie with captions. Media can be opened at full size.

## Sources and scope

`media-provenance.json` records original and website SHA256s, source campaign paths,
and the resize/encoding operations. Native screens were reused, never redrawn.
The product movie is the exact approved R24 English web preview; it was not rerendered.
The iPhone/Mac source PNG checksums matched the retained ASC screenshot inventory;
the two Duo source PNGs matched the frozen R31 source gates.

The website and public 1.2.0 app do not collect analytics. The separate experimental
manual-analytics branch is not part of this release or this website deployment.
The privacy page describes the currently released behavior. Any future collection
requires its own verification, authorization, and matching privacy-policy update.

## Development and deployment

Buildless HTML/CSS/JavaScript; no package install, runtime dependency, remote fonts,
external player, cookies, local storage, or tracking script.

```sh
python3 -m http.server 50016 --bind 127.0.0.1
node --check script.js
git diff --check
```

GitHub Pages publishes the root of `main`; `.nojekyll` is retained. Preserve that
hosting target and the public URLs. Validate assets, local links, screenshot tabs,
keyboard navigation, mobile menu, video playback, desktop/mobile layout, and the
privacy page before pushing. Check the Pages build and compare the live assets
with the committed bytes after deployment. Deployment evidence is retained in the
app repository's ignored `build/website-sync-20261112/` directory and summarized in
its current handoff/docs index.

The replaced August artwork remains in Git history; unused copies were removed
from the published tree. The current app icon was resized only, without changing
its artwork.

## Search guides — November 15, 2026

Four how-to guides, in English and Simplified Chinese, plus one guides index per
language (10 generated pages). The homepage and privacy page remain English only.

| Guide | English | 简体中文 |
| --- | --- | --- |
| Clean 9:41 status bar on an existing screenshot | `guides/clean-status-bar-iphone-screenshot/` | `zh-hans/guides/clean-status-bar-iphone-screenshot/` |
| Change the time and battery shown | `guides/change-time-battery-in-screenshot/` | `zh-hans/guides/change-time-battery-in-screenshot/` |
| Many screenshots at once, iPhone or Mac | `guides/clean-many-screenshots-at-once/` | `zh-hans/guides/clean-many-screenshots-at-once/` |
| Why Apple screenshots show 9:41 | `guides/why-9-41/` | `zh-hans/guides/why-9-41/` |

- `content/guides.json` is the only place guide copy lives: locale strings, the
  supported-size table, each guide's title, description, answer and sections, the
  dates, and the sitemap dates of the two hand-written pages.
- `scripts/build-guides.py` (Python 3 standard library) renders the guide pages and
  `sitemap.xml`, and writes the homepage `SoftwareApplication` JSON-LD. The HTML is
  committed, so hosting stays buildless. A second run changes nothing.
- `scripts/check-site.py` checks every HTML page: local links, fragments and assets,
  one `<h1>`, title, description, canonical, JSON-LD, hreflang reciprocity, sitemap
  count, and campaign parameters on App Store links.
- `guides.css` holds the article layout and is loaded by guide pages only. Guide
  pages load no JavaScript.

```sh
python3 scripts/build-guides.py
python3 scripts/check-site.py
```

Content rules for guides: product facts come only from the approved App Store
descriptions and this site's existing copy and media; no prices; no competitor names;
free alternatives (Simulator `simctl status_bar`, QuickTime recording, retaking the
screenshot) are stated plainly; images are existing files under `assets/`, referenced
as they are. The Chinese pages reuse the English-interface media and say so.

### Moving to a custom domain

`BASE_URL` at the top of `scripts/build-guides.py` is the single origin constant.
Change that one line (no trailing slash) and rebuild: guide canonicals, hreflang,
Open Graph URLs, JSON-LD and `sitemap.xml` follow, and the script also rewrites the
canonical, `og:url` and `og:image` of `index.html` and `privacy/index.html`. With the
current value those two files are left byte-identical. Page-to-page links are
relative, so they work both under the github.io project path and at a domain root.
Not covered by the constant: the `CNAME` file, DNS, the privacy URL stored in App
Store Connect, and the sentence on the privacy page that names GitHub Pages.

### Open items

- **Campaign provider token is unverified.** Download links now use App Store campaign
  links (`pt=128765534`, `ct=website_home_20261115` on the homepage,
  `ct=website_guide_<slug>_20261115` on guides). The `pt` value was copied from the
  owner's other site and has not been confirmed for this app in App Store Connect
  (Analytics → Campaigns). Until it is confirmed, do not assume website downloads are
  attributed. The value lives in `CAMPAIGN_PT` in the build script and in the five
  homepage links.
- The Mac link keeps `?platform=mac` and appends the same `pt`/`ct`. Whether Apple
  attributes a campaign on that URL form has not been tested.
- The privacy page was not edited and still carries an untagged App Store link. Its
  sentence “This website has no forms, cookies, analytics, advertising, remote fonts,
  or third-party tracking scripts.” is still literally true (the site sets, stores and
  sends nothing), but it does not mention that download links now carry a campaign
  label that Apple reports back in aggregate. Proposed replacement, pending owner
  approval, together with a new “Last updated” date: “This website has no forms,
  cookies, analytics scripts, advertising, remote fonts, or third-party tracking
  scripts. App Store links on this website include a campaign label naming the page
  they are on (for example, “website_home”), so that Apple can show us aggregate
  counts of App Store visits and downloads that came from this website. The label
  contains no information about you.”
- `robots.txt` and `llms.txt` are deferred until the site has its own domain. Crawlers
  read `robots.txt` only at the host root, and this site lives at the
  `/StatusBarStudioCom/` project path of `peterjiajunzhang.github.io`, so a file here
  would have no effect. For the same reason `sitemap.xml` has to be submitted by hand
  in Search Console or Bing Webmaster Tools; it cannot be announced through robots.txt.
- Nothing in this section has been published. Indexing, rankings and downloads are
  not claimed.

## Narrated status-bar walkthrough

The homepage and the English and Simplified Chinese single-screenshot guides link to the 28-second walkthrough. The English page is at `watch/`, and Mandarin Chinese is at `watch/zh-cn/`. Every language has a direct static page, an original narrated MP4 and poster, and a matching optional WebVTT caption track. The language switch works without JavaScript. Edit localized copy in `content/status-bar-video.json` and run the existing build and site check.
