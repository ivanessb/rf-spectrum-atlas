# RF Spectrum Atlas — v1.0-rc.1

Date: 2026-12-05

**Disposition: publication candidate; production verification incomplete.** No repository creation, commit, push or live deployment was performed. The connected GitHub integration did not expose a matching installed repository or repository creation/Pages configuration actions.

## Changes since v0.9

- Explicit homepage coverage notice: continuous physical range does not imply a complete allocation database.
- Cache identity includes service-worker template and content hashes. Precache uses network reload rather than relying on an old HTTP cache. Registration requests fresh worker code and reports waiting updates.
- Reject staging directories inside the source tree. Check every generated HTML page, index, sitemap and worker for idempotent staging.
- Added three release tests; strengthened worker tests and added byte-for-byte reconstruction verification.
- CI includes mandatory real HTTP project-subpath navigation, shared filter restoration, clipboard, nested page links, search state, service-worker activation and offline access.
- Reconciled deployment instructions and added a live acceptance checklist.

## Local verification

| Gate | Result |
|---|---|
| Python tests (amateur, national, services, release) | 35/35 PASS |
| JS tests (LoRa, RF, DSP, search, simulated worker) | 111/111 PASS |
| Total automated unit/simulation tests | 146/146 PASS |
| Reproducible reconstruction | 356 generated files byte-identical |
| Catalogue validation, local HTML links, JS syntax | PASS |
| Chromium inlined-asset browser suites | 8/8 PASS |
| Real HTTP and offline gate | BLOCKED: ERR_BLOCKED_BY_ADMINISTRATOR on first navigation |
| Actual PWA activation, persistence, update, clipboard | NOT VERIFIED in real hosted context |
| GitHub Actions remote execution and deployment | NOT RUN |
| Live site and public URL | NOT VERIFIED |

## Content limitations

322 HTML pages, 321 indexed content pages, 221 technical catalogue records, 27 RF calculators, 18 synthetic signal models, and 7 national reference records. Complete TNABF coverage, current 23 cm RNSS restrictions, active repeater inventory, exhaustive maritime channels, and Romanian AIP are not imported/audited. Prior technical source checks are selective; no new regulatory data audit is claimed in this release. No physical RF measurements. No full accessibility certification. Code licensing and rights to reuse third-party material remain owner decisions; this package does not grant a license to third-party standards. See AUDIT.md and DEPLOY.md.
