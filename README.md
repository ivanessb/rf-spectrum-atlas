# RF Spectrum Atlas

English-language static RF reference for Romania / ITU Region 1. v1.0-rc.1 curated catalogue; not a complete national allocation database or legal advice.

## Run locally
Open `index.html` in a browser. No npm, server, external fonts, API keys or CDN required. For HTTP testing: `python -m http.server 8000` and open http://localhost:8000.

## GitHub Pages
Use **GitHub Actions** as the publishing source. See [DEPLOY.md](DEPLOY.md) for the current deployment and acceptance procedure. Historical release notes below describe their original implementation, not the current release instructions.

## Data and maintenance
`tools/build.py` holds the initial curated data and `tools/expanded.py` adds the v0.2 source-checked subsets and regenerates detail pages, JSON, CSV and source directory. Use Python 3; no dependencies. `assets/explorer.js` handles filters and the interactive log spectrum. `assets/calculators.js` contains calculator logic. Add entries with unique IDs, integer Hz boundaries, scope, status and source IDs. Separate legal allocations from IARU recommendations and software/community examples. Do not mark an entry as independently verified without documented review. The 8 physical frequency classifications cover the full requested range; service rows are not exhaustive. Military coverage is public allocation context only. Current source and licence conditions must be independently reviewed before transmitting. 

## Known limitations
v0.2: most non-amateur entries are illustrative ranges, not exact assignment tables. No local repeater inventory, exhaustive TNABF footnotes, full country comparison, PWA, or complete microwave mode plans. Some source links are directories instead of direct sections. Current legal verification is incomplete. Search requires explicit unit for frequency lookup (e.g. 145.500 MHz); otherwise matches text. Broad range matches do not establish actual occupancy. Calculators are ideal estimates.

## Verification
`python tools/build.py` followed by `python tools/national.py` regenerates both layers. `python tools/validate.py` validates data, physical spectrum coverage and relative page links. JavaScript syntax checked with Node. Chromium smoke test (`python tools/browser_test.py`, optional Playwright and Chromium dependencies) passed category and scope filtering, range selection, frequency lookup, detail link target and segment charts with inlined local assets. URL restoration, clipboard, and real page navigation are not verified in this environment. Direct file/localhost navigation was blocked by the test environment; deployment is not tested.

## v0.2 changes
126 detail pages, 93 structured segments, 22 sources. Expanded HF/LF/MF operating recommendations from IARU 2020, VHF reference corrections, 11 separately indexed EU non-specific SRD rows, geographic scope filter and shareable filter URLs. EU harmonisation is not a national transmission authorization. Remaining inherited national privileges and 70 cm segments need independent audit.

## v0.3 — National allocation layer (partial)

126 inherited technical pages, 7 new national reference detail pages, and a national table explorer. The 7 records are **4 allocation excerpts and 3 application summaries**. No full TNABF coverage is claimed. ANCOM 111/2024 annex (354 pages) was accessible only as an initial text excerpt; full download and screenshot retrieval failed. Decision 688/2025 was read through a legal-text mirror. No visual verification of the full annex or footnotes was possible. Current source completeness remains unverified.

Open `national.html` for the separate regulatory table, coverage gaps, frequency lookup, primary/secondary filtering, use status, source links and exports. Band pages link to the national lookup at their centre frequency; this does not assert authorization or coverage of the whole band. The full technical catalogue remains distinct.

### Import workflow

Populate `data/national.csv` with manually reviewed, normalized rows from the official annex (or a validated EFIS export). This is a CSV schema, not a PDF extraction tool. Register each source in `data/national_sources.json`; preserve exact integer-Hz boundaries, document/page locator, effective date if established, and review status. Use `allocation` only for actual national service allocations, `application` for application summaries. Keep government status independent of military use. Replace superseded rows rather than introducing overlapping allocation intervals. `Unknown` indicates missing evidence. The validator rejects duplicate IDs, overlapping allocation intervals, non-integer frequencies, missing sources and invalid classifications. Run `python tools/national.py`, `python tools/test_national.py`, `python tools/validate.py`. Do not change the dataset completeness flag until the full current annex, amendments and footnotes are audited.

### Verification

9 unit tests passed for the national data layer. Chromium inlined-asset smoke tests passed for record filtering, 3.76 GHz half-open boundary, unknown frequency, priority, mobile viewport width and detail rendering. Full PDF transcription, visual source review, actual URL navigation and GitHub Pages deployment remain unverified.

## v0.4 — Amateur radio (partial)
165 frequency records, 167 operating segments, 43 historical Romanian authorization rows, 182 theoretical repeater channel pairs and 16 mode primers. Run `python tools/amateur_hub.py` after the national generator. Current 23 cm RNSS restrictions, active repeater inventory and complete HF/microwave re-audit remain unresolved.

## v0.5 — Public radio services (partial)
212 technical catalogue entries, 241 HTML pages and 46 source references. New `services.html` directory with 58 service records: aviation, maritime, governmental context and emergency/safety. Selected 15 international maritime VHF channel rows, six MF/HF DSC/voice pairs, NAVTEX, AIS, VDES, VOR, ILS, DME and VDL references. Duplex legs are indexed separately; broad service spans are not channel assignments. No operational military or emergency-network assignments are collected. Sources were checked through accessible public text/search extracts on 2026-12-05; some complete source tables could not be opened. No exhaustive RR Appendix 18 or national assignment audit is claimed. Local Romanian AIP, inland-waterway channel plans and complete TNABF are not imported.

Rebuild in order from repository root:

```sh
python tools/build.py
python tools/national.py
python tools/amateur_hub.py
python tools/services_hub.py
python tools/validate.py
python tools/test_national.py
python tools/test_amateur.py
python tools/test_services.py
```

Optional browser smoke tests (Playwright and Chromium): `python tools/browser_test.py`, `python tools/browser_amateur.py`, `python tools/browser_national.py`, `python tools/browser_services.py`. All four passed with inlined local assets; 25 unit tests passed; all JavaScript files passed Node syntax checks. Actual GitHub Pages deployment and live navigation remain unverified. Service exports: `assets/marine-channels.csv`, `assets/gmdss-channels.csv`, `assets/marine-channels.json`. The national regulatory dataset remains partial (4 allocation excerpts and 3 application summaries).


## v0.6 — LoRa & mesh engineering

275 HTML pages (221 frequency catalogue entries, 24 new engineering primers, one new hub), 64 source references. New `lora.html` includes searchable articles, three documented community/software profiles, five transceiver comparison rows and a protocol comparison. Eight LoRaWAN EU433/EU868 channel centres were indexed from RP002-1.0.5 tables 3 and 8; the 2.4 GHz technology entry is not an allocation. Exports: `assets/lora-profiles.csv` and `assets/lora-profiles.json`.

The SX1261/2 airtime model follows Rev. 1.1 §6.1.4 (page 41, visually inspected), including the SF5/6 branch and selectable LDRO for SF7–12. The current product datasheet directory is linked; its latest full PDF was not audited. The default 32-byte, eight-symbol, CRC-on explicit-header example is illustrative, not a firmware frame guarantee. Nominal bandwidth fit includes TX ppm tolerance but does not measure emissions or establish regulatory compliance. The national ANCOM annex 24 frequency excerpt was accessible; the full current annex was not retrieved. The EU row and Romanian community recommendation are explicitly distinguished. No physical RF or firmware interoperability test was performed.

Rebuild: run `python tools/build.py`, `python tools/national.py`, `python tools/amateur_hub.py`, `python tools/services_hub.py`, `python tools/lora_hub.py`, and `python tools/validate.py` in order. Run `python tools/test_national.py`, `python tools/test_amateur.py`, `python tools/test_services.py` and `node tools/test_lora.js`. All 25 Python and 14 JavaScript unit tests passed; the previous four browser smoke suites and `python tools/browser_lora.py` passed with inlined local assets. JavaScript syntax checked. Actual deployment and physical tests remain unverified. Inherited TNABF coverage and source-audit limitations remain partial.

## v0.7 — Advanced RF Engineering Toolbox

302 HTML pages, including 27 standalone calculator pages and the shared calculator directory. The existing 221 frequency catalogue entries and LoRa laboratory are preserved. The 27 models (19 additional relative to the original eight) are grouped into six categories. Ten supplementary engineering references appear in the toolbox and Sources page, separately from the 64 inherited catalogue source records.

`assets/rf-math.js` is the pure numeric engine, `assets/calculators.js` is its UI adapter, `tools/rf_tools_data.py` contains model labels, equations, assumptions and references, and `tools/rf_tools_hub.py` generates the directory and individual pages. All models run offline in the browser; external documentation links and clipboard access depend on the browser environment. Every calculator has editable inputs, live outputs, reset, copy, formula and scope notes. Search and category filters are independent and combinable.

The RF propagation tools are ideal estimates, not coverage predictions. The Yagi geometry tool only scales an existing validated design, not antenna gain or original geometry synthesis. The LC tool calculates ideal resonance, not a practical filter response. The L-match and matched Pi/T pads are ideal single-frequency circuits. Cable attenuation is a user-provided datasheet value at the chosen frequency; no cable-specific database is included. No VNA, spectrum analyzer or RF hardware measurements have been performed. Source pages and accessible extracts were reviewed; not every formula was independently checked against a complete primary standard. Previous legal and catalogue coverage gaps remain.

Rebuild after all v0.6 generators (in the documented order):

```sh
python tools/rf_tools_hub.py
python tools/validate.py
node tools/test_rf_math.js
python tools/browser_rf_tools.py
```

Verification in this release: 36 new numeric tests, including one per model, circuit termination/attenuation checks, ideal reflection boundaries, invalid inputs and selected overflow cases. Existing 25 Python and 14 LoRa JS tests also passed (75 total). All six Chromium suites passed with inlined local assets, including default outputs, category and search filters, invalid input handling, reset, standalone calculator rendering and mobile width. JS syntax and local HTML links passed. Clipboard success, real file/HTTP navigation and GitHub Pages deployment remain unverified. Full-domain numerical accuracy is not claimed for extreme floating-point inputs outside practical RF conditions.

## v0.8 — SDR Signal Identification Encyclopedia

321 HTML pages, including 18 new signal pages and the SDR directory. The 221 frequency records, 27 RF calculators and LoRa lab remain intact. Eleven supplementary signal references support the new articles. These are references, not an audit of every protocol revision. All examples are original synthetic complex-baseband records, generated locally; no real received communications, station IDs, external dependencies or radio hardware access.

Open `sdr.html` to explore AM, FM, USB, LSB, CW, FSK, smoothed FSK, BPSK, QPSK, 16-QAM, OFDM, CSS and six protocol-inspired examples (FT8, RTTY, APRS, DMR, AIS, ADS-B). Each page explains visual clues, model scope, look-alikes and related spectrum entries. The lab supports selectable FFT size, window, SNR, carrier offset, reproducible seed/reset and downloadable I/Q CSV. The DSP engine implements a radix-2 complex FFT, periodic Hann or rectangular window and averaged coherent-gain-normalized bin power; STFT hop is N/2 (N/8 for CSS). It is not a calibrated PSD or dBm meter. Noise is referenced to the clean record's mean power. IQ scatter uses equal axis scaling and crops samples outside ±2. SNR, sampling rates and time span refer to synthetic records. No demodulation, live SDR input, symbol decoding or protocol conformance is claimed. GFSK-like examples use a raised-cosine frequency transition surrogate rather than Gaussian filtering. APRS depicts audio tones, not an RF FM waveform. DMR/AIS/FT8/ADS-B/CSS examples lack real packet framing and synchronization; the DMR standard reference is an older edition.

Rebuild after all v0.7 generators: `python tools/sdr_hub.py`; run `python tools/validate.py`, `node --test tools/test_sdr.js` and `python tools/browser_sdr.py`. New 36 DSP tests and inherited 75 tests passed (111 total). All seven browser suites passed with inlined assets, including 18 mode selections, filters, reset, FFT change, seed change, CSV download and mobile layout. Direct file navigation was attempted and blocked by browser policy; actual file/HTTP navigation and GitHub Pages deployment remain unverified. Inherited source audit and TNABF coverage gaps remain.

## v0.9 — Release candidate hardening (2026-12-05)

322 HTML pages, including 321 indexed content pages and the new global search page. 221 frequency catalogue records, 27 RF calculators and 18 synthetic signal models are retained. The source tree is still dependency-free for normal browsing and generation. Global text search ranks titles, matches all query terms, supports section filters and paginates results. Queries with an explicit frequency unit search band-page interval metadata only. Search indexes static main content, not dynamic calculator outputs or live data; text search is not a legal frequency-allocation lookup. Search and frequency filters use different controls.

### Run locally

Extract the archive and open `index.html`. For HTTP features, from the project directory run `python -m http.server 8000` and open `http://localhost:8000/`. Service workers require HTTPS or a supported localhost context, and do not work in the file-only mode. The service worker precaches a versioned snapshot of all 356 listed local resources, with cache names scoped to this site. It does not cache external references. Cached information can be stale or evicted. Close existing tabs to allow a waiting worker to activate; reconnect to retrieve new versions. Installation and actual browser offline behavior have not been verified here.

### Rebuild and validate

Run the following generators in order (the global search page and release assets are maintained source files):

```sh
python tools/build.py
python tools/national.py
python tools/amateur_hub.py
python tools/services_hub.py
python tools/lora_hub.py
python tools/rf_tools_hub.py
python tools/sdr_hub.py
python tools/release.py
python tools/validate.py
```

Run all `tools/test_*.py` with Python and `tools/test_*.js` with Node.js. The browser test scripts require Playwright and Chromium (`chromium` on PATH); they inline the actual local assets to run in restricted environments. Use `tools/browser_release.py` for the global search smoke test. Browser screenshots are test outputs, not deployment assets.

### Deploy using GitHub Pages

1. Create a public repository and upload the **contents** of this folder, including `.github/workflows/pages.yml` and `.nojekyll`, to its `main` branch.
2. In repository Settings → Pages → Build and deployment, select **GitHub Actions**. The workflow validates the source and stages only public site files. If necessary, manually trigger the workflow after configuring Pages.
3. The workflow obtains the real base URL from `actions/configure-pages`; canonical URLs, sitemap and robots.txt are generated in the deployment artifact. No unverified URL is baked into the local archive.
4. Check the Actions run, then open the deployment URL; verify search links, shared filters, clipboard, mobile navigation, manifest, worker activation and offline access after the first visit.

Manual packaging is also supported: `python tools/release.py --output /path/to/new/output --base-url https://YOUR-ACTUAL-PAGES-URL/`. Supply a real HTTPS URL with the project path and an output directory that does not exist. `example.invalid` is used exclusively by unit tests. Do not copy the full development tree to public web hosting.

### Audit and verification status

See `AUDIT.md` for the scoped technical audit, remaining regulatory gaps and production gates. This is a release candidate, not an exhaustive RF/legal certification. No GitHub deployment has been executed. The complete TNABF annex and active repeater inventory remain absent. See `CONTRIBUTING.md` for the evidence and regression process.

## v1.0-rc.1 — Publication candidate

The catalogue and 322 HTML pages are retained. The homepage now explicitly distinguishes physical frequency coverage from incomplete regulatory/service data. The cache version includes the worker template, precaching bypasses the HTTP cache, and the UI reports an awaiting worker update. CI includes a real HTTP/browser/offline gate before deployment. See DEPLOY.md and RELEASE_STATUS.md. Do not tag this as a verified production release until the live acceptance gates pass. No code/data license is granted by this package; confirm ownership and third-party data rights before publishing or accepting contributions.
