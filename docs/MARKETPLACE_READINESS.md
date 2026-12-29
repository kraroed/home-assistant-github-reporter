> **Current live status — 2026-12-29 (supersedes contradictory historical status below):** All seven stacked PRs (#1–#7) are merged into the public default branch `main`. Integrated implementation head: `794945eb1e6690f652507804bb9b0e49a00be15a`. Exact-head post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed all four jobs: Home Assistant validation, Python tests on HA Core 2026.11.0, Python tests on HA Core 2026.12.4, and HACS validation. The integration is available through Home Assistant Marketplace → **Add from link**; the user has reported installing it. No full catalog submission, GitHub release, or real report upload has occurred. The config flow intentionally accepts **private GitHub repositories only**. The user has no existing private Home Assistant repository and has been advised to create a dedicated private repository named `home-assistant-reports`; creation is not yet confirmed. Once created, configure the integration with that repository, then proceed to mobile service-editor validation of the destination selector and JSON report input. Do not invoke `github_reporter.upload_report`. The user may run `github_reporter.generate_report` locally; that service does not upload or persist data. No Home Assistant configuration change or restart is authorized on the user's behalf.

> **Final default-branch CI passed — 2026-12-29:** The final integrated `main` head is `794945eb1e6690f652507804bb9b0e49a00be15a`. Post-merge push workflow [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) completed successfully against that exact commit. All four jobs passed: Home Assistant validation; Python tests on HA Core 2026.11.0; Python tests on HA Core 2026.12.4; and HACS validation. This supersedes earlier statements in this document that final-main CI was queued/in progress, that HACS had not passed, or that Marketplace distribution was blocked by GitHub license recognition. No release/catalog submission, Home Assistant installation/configuration change, or real GitHub report upload has occurred.

> **Default-branch integration checkpoint — 2026-12-29:** PR #1–#6 have now been merged into `main` in dependency order after confirming their exact implementation heads had successful CI runs. Merge commits: #1 `5dede1ded27cdb8ea025bf1f957c6e5685ee6121`; #2 `57244353b61d92319a78d96426fa7faab585834d`; #3 `bfc7ef7efbbfc443cdefbf774a4c78329f8d4734`; #4 `66698fcdb8e4435c7d499be952a3e4b0cfb324d0`; #5 `27f5c4a3caeb916aea3be82c88baed728f5238b7`; #6 `2682d9c8bf54d2271e7c642fc5ec5f07c6a834f0`. GitHub now recognizes the root MIT license on `main` (`license.key=mit`). PR #7 has been retargeted to `main` and marked ready for review; it remains open and unmerged. Its latest exact-head run before this retarget, `52423680409` on `c9f7c127457ac10e393c891568cda0a1180958b0`, passed Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4), but HACS failed solely because GitHub did not yet recognize the license on the default branch. A fresh HACS run on a new PR #7 merge ref is still required; do not claim HACS passed until it does. PR #7's documentation is being reconciled to this state. No Home Assistant installation/configuration change, release/catalog submission, or real GitHub report upload has occurred. Historical statements below that say PRs #1–#7 are all open/draft/unmerged or that `main` lacks the integration/license are superseded by this checkpoint.

## Repository description and topics confirmed — 2026-12-28

GitHub's repository API now confirms the description is populated and the following topics are present: `diagnostics`, `github`, `home-assistant`, `home-assistant-custom-component`, `home-assistant-integration`, `privacy`, and `reporting`.

The HACS job in run `52422975263` nevertheless reported missing description and topics. Its log appears to reflect an earlier metadata state; the run is not accepted as fresh validation after the settings change. The same run confirmed the brand validation completed successfully. Trigger and inspect a new HACS validation run before marking these checks passed.

GitHub still reports `license:null`. The MIT LICENSE file exists on the feature branch, while default `main` does not yet include it. License recognition therefore remains a default-branch distribution blocker, not a missing-license-file-on-feature-branch issue.

## Brand assets added — 2026-12-28

The PR #7 feature branch now contains original local brand assets:

- `custom_components/github_reporter/brand/icon.png` — 256×256 transparent PNG.
- `custom_components/github_reporter/brand/icon@2x.png` — 512×512 transparent PNG.

Added in commit `965c6c6292ce0833000aba0d7aa1e0f7c8264106`. The artwork uses generic report/document/upload motifs and does not copy Home Assistant branding. HACS validation must confirm that the brand check now passes; run [52422915209](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52422915209) was queued on that exact commit at last check.

The GitHub repository description and topics are still empty. The existing root MIT `LICENSE` file is present on the feature branch, but GitHub's repository metadata reports no recognized license because the default branch `main` still contains only the initial README. The license check therefore remains blocked until an approved default-branch distribution path includes the license.

## Latest public HACS validation — 2026-12-28

Repository visibility is confirmed public. PR #7 head `3f9076a1e7ce04d5e1a25ceea43cc7e77436a61e` completed workflow run [52422499882](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52422499882). Home Assistant validation and both Python test legs passed; HACS validation executed and failed 4/10 checks:

- **Description:** repository description is empty.
- **License:** GitHub's repository API reports `license: null`, although the branch contains a root `LICENSE` file with the MIT License text. This needs investigation; do not replace the license text blindly.
- **Topics:** no valid repository topics are configured.
- **Brands:** `custom_components/github_reporter/brand/icon.png` is missing and the integration is not listed in the Home Assistant brands repository.

The HACS action also warned that `manifest.json` has no `categories`; that warning was not one of the four failed validations. Add supported categories as a quality improvement after confirming the current Home Assistant category vocabulary.

Suggested GitHub description: `Privacy-first Home Assistant integration for generating and manually publishing schema-validated diagnostic reports to GitHub.`

Suggested topics: `home-assistant`, `home-assistant-integration`, `home-assistant-custom-component`, `github`, `diagnostics`, `reporting`, `privacy`.

The connected GitHub actions available in this session can read repository metadata and create/update repository files, but do not expose repository-description/topic settings or binary asset upload. Those two metadata settings and the PNG brand assets therefore remain unapplied. No PR was merged and default `main` remains unchanged.

---

# Marketplace readiness

**Status:** repository is public; not installable yet because the integration is not on the default branch and remaining readiness gates are open.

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

1. **Repository visibility:** complete. GitHub now confirms the repository is public.
2. **Default branch:** the current `main` branch contains only the original README. The integration and HACS metadata currently exist on the stacked feature branch `design/manual-github-report-upload`. They must reach the repository's default branch before a normal Add from link installation can use them.
3. **Brand assets:** no local brand asset directory/icon is present in the feature-branch tree. For custom integrations on Home Assistant 2026.3 and later, brand images belong inside `custom_components/github_reporter/brand/`; a separate pull request to the Home Assistant Brands repository is no longer the normal path. Add at least `icon.png`; use a transparent, trimmed PNG at 256×256 pixels and provide `icon@2x.png` at 512×512 for high-DPI. Optional `logo.png`, `dark_icon.png`, `dark_logo.png`, and corresponding @2x variants are supported. Do not use Home Assistant's own logo or branding. The Marketplace brand site displays pre-install images from the latest release of catalog integrations, so a release will matter for catalog presentation even though Add from link itself can install from the default branch.
4. **Repository metadata:** the GitHub repository currently has no description and no topics. HACS general publishing guidance expects both.
5. **HACS validation:** the workflow defines `hacs/action`. The first CI run after the visibility change, [52416765401](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416765401), still reported the HACS job as skipped. It has not passed. Trigger a fresh PR workflow with the repository public, then resolve every finding before claiming HACS validation.
6. **Home Assistant validation:** hassfest and the Python matrix have passed on PR #7's latest exact head, but these checks do not establish Marketplace installation or live Home Assistant behavior.

Repository visibility was changed to public by the repository owner. No default-branch, release, branding, or live Home Assistant change is made by this readiness document.

## General Marketplace catalog inclusion

Catalog inclusion is a separate, optional step. HACS's catalog guidance requires the repository to be addable as a custom repository, public, and to pass the HACS Action without ignored checks and Home Assistant hassfest. It also requires a full GitHub Release (not merely a tag), followed by a pull request to the appropriate directory in `hacs/default`. Review timing is controlled by the catalog maintainers.

A full GitHub release is not required merely to add a custom repository by link: HACS integration guidance says that, without releases, HACS uses the default branch. Releases are preferred because they provide versioned install/update choices.

## Safe sequence

1. Finish the stacked implementation/documentation review and exact-head CI.
2. Add local custom-integration brand assets under `custom_components/github_reporter/brand/` and prepare repository description/topics.
3. Repository visibility is now public. Obtain separate explicit approval before integrating the reviewed code into the default branch. Do not merge any existing draft PR without approval.
4. Run HACS Action on the public candidate and resolve all findings; rerun hassfest and the supported Python test matrix on the candidate default branch.
5. Add the repository to Home Assistant Marketplace using **Add from link** and install it.
6. Only after installation is available, ask the user to inspect the mobile Actions editor. Do not execute `github_reporter.upload_report`.
7. Treat a catalog submission and full release as a separate later decision requiring approval.

## References

- [Home Assistant Marketplace: Custom repositories](https://www.home-assistant.io/integrations/marketplace)
- [HACS: General publishing requirements](https://www.hacs.dev/docs/publish/start/)
- [Home Assistant: Custom integration brand images (2026.3+)](https://contributors.home-assistant.io/blog/2026/02/24/brands-proxy-api/)
- [Home Assistant: Marketplace custom integration publishing guide](https://contributors.home-assistant.io/marketplace/guides/integrations/)
- [Home Assistant: Brand image file requirements](https://github.com/home-assistant/brands)
- [HACS: Integration requirements](https://hacs.dev/docs/publish/integration/)
- [HACS: GitHub Action](https://www.hacs.dev/docs/publish/action/)
- [HACS: Include default repositories](https://www.hacs.dev/docs/publish/include/)


## Live HACS reconciliation — 2026-12-29

PR #7 head `72e58a304603fd64bdc94d25be1374cb34a3b6f4` triggered workflow run [52423479153](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52423479153). The fresh HACS job completed and reported **1/10 checks failed**, not the earlier four-check result:

- Repository description: passed.
- Repository topics: passed.
- Local integration brand validation: passed.
- License: failed because GitHub reports that the repository has no recognized license.
- Manifest categories: warning only; not counted as a failed check.

This isolates the remaining HACS failure to license recognition. The root MIT `LICENSE` file is present on the feature branch, but the repository's default branch `main` does not contain it, so GitHub's license metadata remains null. Do not change the default branch or merge the stacked PRs without explicit approval. The earlier HACS logs that reported missing description/topics/brand are superseded by this fresh run.

Run 52423479153 also completed Home Assistant validation successfully and the HA 2026.12.4 Python test leg successfully. The HA 2026.11.0 Python leg was still in progress at the time of this note; do not claim the workflow passed until that leg and the overall run complete successfully.
