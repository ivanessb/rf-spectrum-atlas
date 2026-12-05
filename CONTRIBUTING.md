# Contributing to RF Spectrum Atlas

Use English for technical content. Keep contributions small and reviewable. Do not paste full copyrighted standards or operational government/military assignments. Link to authoritative public sources and describe only the relevant data. The project is a technical reference, not permission to transmit.

## Frequency data

Store frequencies as integer Hz. Record geographic scope, service, allocation versus operating recommendation versus convention, document/version, exact page/section, effective date if known, and source URL. Keep power units and measurement reference (ERP, EIRP, PEP) explicit. Separate channel centres from occupied bandwidth and separate duplex legs. Do not interpret undocumented gaps as unused spectrum. National data requires verification against the applicable legal text and footnotes.

## Engineering changes

Add pure calculation tests using reference values and boundary cases. Explain units, assumptions, input domain, numerical limits and physical-model limitations. Protocol-inspired synthetic IQ examples are not standards-compliant encoders unless validated as such.

## Pull requests

Include the reason for change, evidence links and exact document locators, test output, known limitations and screenshots for UI changes. Rebuild generated pages in README order and run the complete validation suite. Do not silently change the meaning of legal labels. Do not contribute third-party material without the necessary rights. Code licensing should be confirmed by the repository owner before public contributions.
