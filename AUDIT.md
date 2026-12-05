# v0.9 release candidate audit

Date: 2026-12-05. Scope: static source and generated outputs from v0.8, release hardening, selected technical references, and automated regression. This is a targeted audit, not a line-by-line independent engineering or legal verification of every RF record.

## Findings and disposition

| Finding | Disposition |
|---|---|
| Navigation differed between generated page families and historical footer versions were inconsistent. | Normalized in an idempotent release postprocessor. |
| No unified full-text search across the reference library. | Indexed all 321 content pages, with category, ranking, frequency lookup and pagination; index loaded only by search page. |
| Initial explorer entry count was stale before JavaScript ran. | Generated from the current catalogue. |
| No skip link, active page indication or toggle state; clipboard fallback lacked an accessible name. | Added landmarks, skip link, current-page state, focus styling and labels. Full accessibility conformance audit not performed. |
| No release-specific sitemap, canonical URLs or deployment workflow. | Added staging and workflow; generated absolute URLs only with deployment base URL. |
| No service worker or install manifest. | Added scope-limited versioned precache and manifest. Simulated worker tests passed; actual install not verified. |
| Existing technical catalogue has incomplete national allocations and historical authorization limits. | Retained explicit caveats; do not treat records as current transmission permissions. |
| Complete 23 cm RNSS national restrictions, active repeater inventory, Romanian AIP and exhaustive maritime channels not verified. | Open content-quality issues. No invented records. |

## Selected current source checks

- ANCOM national spectrum page lists Decision 111/2024 and amendment 688/2025: https://www.ancom.ro/reglementare-ro/spectru-radio-ro/tnabf-3/. Full annex and footnotes not audited; current Romanian amateur restrictions still require a complete source review.
- ANCOM amateur service portal: https://www.ancom.ro/category/autorizare-ro/radioamatori/ .
- ITU-R P.525-5 (11/2024), free-space attenuation: https://www.itu.int/rec/R-REC-P.525-5-202411-I/en . The FSPL implementation uses the ideal free-space expression 20 log10(4πd/λ). No terrain model or hardware calibration.
- ITU-R P.526-16 (2025), diffraction: https://www.itu.int/rec/R-REC-P.526-16-202511-I/en . Existing single knife-edge model remains an approximation, not an implementation of the complete recommendation. Full standard not re-audited here.
- GitHub Pages workflow guidance: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site .
- Google sitemap guidance: https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap .
- Service worker secure-context behavior: https://developer.mozilla.org/en-US/docs/Web/API/ServiceWorker .

## Verification

- 111 inherited unit tests passed (25 Python, 14 LoRa, 36 RF engineering, 36 DSP).
- 32 new automated checks passed: 7 release/staging tests, 14 search tests, 11 simulated service worker tests (Node VM, fake CacheStorage and lifecycle events).
- 8 Chromium smoke suites passed using inlined real local assets, including selected mobile layouts.
- Catalogue record and segment validation, local HTML links, JavaScript syntax, generated sitemap and cache inventory checks passed.
- Local HTTP navigation was attempted but blocked with `ERR_BLOCKED_BY_ADMINISTRATOR`. Actual service-worker installation, browser cache persistence, real URL navigation, clipboard permissions, real deployment, automated SEO indexing and exhaustive accessibility testing remain unverified.
- No RF hardware measurements or protocol interoperability tests.

## Production release gates

1. Create/configure GitHub repository and Pages workflow; verify the live URL and a successful deployment.
2. Test nested page routing, search query restore, explorer shared URLs, clipboard, service worker installation/update and offline access in real Chrome/Firefox and mobile browsers.
3. Resolve critical content issues or clearly label incomplete datasets on production site. Full TNABF import, amendments and footnotes require official source review. No claims of comprehensive legal coverage.
4. Review data licensing and choose a code license before accepting public contributions. No license for third-party standards or source documents is implied.
