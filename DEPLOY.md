# Publish RF Spectrum Atlas (v1.0-rc.1)

**Status: publication candidate, not an already deployed website.** Read RELEASE_STATUS.md and AUDIT.md. Confirm permission to publish the code and reused data. A public repository is not automatically an open-source license.

## GitHub setup

1. Create a new personal repository named `rf-spectrum-atlas`. Do not overwrite another project. For a first public release use a public repository only after confirming publication rights.
2. Extract the source archive; enter the inner `rf-spectrum-atlas-v10` directory. If the repository is empty, the following commands initialize and upload the project. Replace `YOUR-OWNER` with the actual GitHub login. These commands do not overwrite existing history.

```sh
git init -b main
git add .
git commit -m "Prepare RF Spectrum Atlas v1.0-rc.1"
git remote add origin https://github.com/YOUR-OWNER/rf-spectrum-atlas.git
git push -u origin main
```

If a repository already has a README or other commits, clone it first and copy the project into the clone after checking conflicts. Do not force-push. Check that the hidden `.github/workflows/pages.yml` and `.nojekyll` files were included.

3. In **Settings → Pages → Build and deployment**, select **GitHub Actions**. Open Actions and run the workflow manually if necessary. The first push may fail at the Pages configuration step if Pages has not been configured yet.
4. CI validates source files and runs real HTTP navigation and service-worker tests. Deployment requires validation to succeed. The publishing job stages only the public site, obtains the actual URL from GitHub Pages and generates canonical URLs, sitemap and robots.txt. No guessed hostname is embedded.
5. Open the URL returned by the successful `github-pages` deployment; no URL is assumed live before this step.

Official instructions: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## Live acceptance checklist

- [ ] Workflow validation and deployment both pass on the same commit.
- [ ] Home page and a nested detail page respond over HTTPS with correct assets.
- [ ] Global search and Explorer filter links restore after reload and direct navigation.
- [ ] Calculator results and SDR plots render, and CSV export works.
- [ ] Search and nested detail pages remain available offline after worker activation.
- [ ] Cache upgrade works after a subsequent deployment; close existing tabs to activate the waiting version.
- [ ] Chrome, Firefox and mobile smoke tests pass, including keyboard navigation and clipboard fallback.
- [ ] Canonical and sitemap URLs match the actual live URL; no example.invalid URL is present.
- [ ] Incomplete regulatory data and source limitations remain clearly labelled.
- [ ] Code/data publication rights and license decision recorded by owner.

Only after completion consider tagging `v1.0.0`. A successful software deployment is not certification of RF data or permission to transmit.
