# Marketplace readiness

**Status:** prepared for review; not installable yet.

This document distinguishes installation through Home Assistant Marketplace's **Add from link** flow from inclusion in the general Marketplace catalog.

## Install through Add from link

The current Home Assistant Marketplace documentation requires a custom repository to be public on GitHub, include a root `hacs.json`, and use the folder structure for its content type. A user then opens **Settings → Marketplace → Add from link**, supplies the full GitHub repository URL (or `owner/repository`), and adds the repository. A custom repository does not need to be listed in the general catalog.

For this repository, the following are true on PR #7's feature branch:

- Root `README.md` exists.
- Root `hacs.json` exists and declares the display name.
- Root `info.md` exists.
- Exactly one integration directory exists under `custom_components/`: `github_reporter`.
- `custom_components/github_reporter/manifest.json` exists and declares the domain, name, documentation URL, issue tracker, code owner, and version.
- The integration code and required files are contained in that integration directory.

The following gates remain:

1. **Repository visibility:** it is currently private. Marketplace cannot add a private repository.
2. **Default branch:** the current `main` branch contains only the original README. The integration and HACS metadata currently exist on the stacked feature branch `design/manual-github-report-upload`. They must reach the repository's default branch before a normal Add from link installation can use them.
3. **Brand assets:** no Home Assistant brand asset directory/icon is present in the feature-branch tree. HACS integration publishing guidance requires brand assets; prepare an approved icon and complete the applicable Home Assistant Brands submission/validation.
4. **Repository metadata:** the GitHub repository currently has no description and no topics. HACS general publishing guidance expects both.
5. **HACS validation:** the workflow defines `hacs/action`, but its job is deliberately skipped while the repository is private. It has not passed. Run it against the public candidate and resolve every finding before claiming HACS validation.
6. **Home Assistant validation:** hassfest and the Python matrix have passed on PR #7's latest exact head, but these checks do not establish Marketplace installation or live Home Assistant behavior.

No repository visibility, default-branch, release, branding, or live Home Assistant change is made by this readiness document.

## General Marketplace catalog inclusion

Catalog inclusion is a separate, optional step. HACS's catalog guidance requires the repository to be addable as a custom repository, public, and to pass the HACS Action without ignored checks and Home Assistant hassfest. It also requires a full GitHub Release (not merely a tag), followed by a pull request to the appropriate directory in `hacs/default`. Review timing is controlled by the catalog maintainers.

A full GitHub release is not required merely to add a custom repository by link: HACS integration guidance says that, without releases, HACS uses the default branch. Releases are preferred because they provide versioned install/update choices.

## Safe sequence

1. Finish the stacked implementation/documentation review and exact-head CI.
2. Prepare brand assets and repository description/topics.
3. Obtain explicit approval for the required GitHub distribution changes, including making the repository public and integrating the reviewed code into the default branch. Do not merge any existing draft PR without approval.
4. Run HACS Action on the public candidate and resolve all findings; rerun hassfest and the supported Python test matrix on the candidate default branch.
5. Add the repository to Home Assistant Marketplace using **Add from link** and install it.
6. Only after installation is available, ask the user to inspect the mobile Actions editor. Do not execute `github_reporter.upload_report`.
7. Treat a catalog submission and full release as a separate later decision requiring approval.

## References

- [Home Assistant Marketplace: Custom repositories](https://www.home-assistant.io/integrations/marketplace)
- [HACS: General publishing requirements](https://www.hacs.dev/docs/publish/start/)
- [HACS: Integration requirements](https://hacs.dev/docs/publish/integration/)
- [HACS: GitHub Action](https://www.hacs.dev/docs/publish/action/)
- [HACS: Include default repositories](https://www.hacs.dev/docs/publish/include/)
