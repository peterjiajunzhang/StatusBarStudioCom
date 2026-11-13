# Status Bar Studio website

Public site: https://peterjiajunzhang.github.io/StatusBarStudioCom/

## Current content — 1.2.0, November 12, 2026

The iOS and native Mac versions were read back from App Store Connect as
`READY_FOR_SALE` / `READY_FOR_DISTRIBUTION`, both downloadable. Website product
copy is based on those live English descriptions and the approved 1.2.0 media.
This is an English website; the app itself supports eight languages.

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
