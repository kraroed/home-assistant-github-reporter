> **Authoritative live status — 2026-12-29:** Public reporter repository `main` is at `aab32bb8155d9da2d051c7001c1cb26f85ee8dad`. Exact-head push CI [52445250456](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52445250456) completed successfully: HACS validation, Home Assistant validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4 all passed. PRs #1–#7 are merged. The user-confirmed Marketplace installation, configuration, local schema-v1 report generation, and one explicitly authorized manual upload to private `kraroed/home-assistant-reports` are complete; the uploaded report was independently verified against its GitHub blob SHA and commit. That one-time upload approval is consumed: **no further upload, retry, test write, or private report-repository change is authorized without fresh explicit approval**. No HA runtime changes/restart, release, catalog submission, or PR merge is authorized. The only active source-expansion work is a **proposal, not implementation**: opt-in aggregate `entity_health_summary` for schema v2. The proposed hard cap is 20,000 states, with count-only preflight before enumeration; this is a design limit only, not implemented or benchmark-validated. Schema v1 and its Core-metadata-only behavior remain unchanged. Historical status entries below are retained as an audit trail and are superseded wherever they conflict with this checkpoint.

> **Verified end-to-end live upload — 2026-12-29 (latest; supersedes older no-upload statements below):** The user explicitly approved one real report upload from Home Assistant. Marketplace installation and private destination configuration were already user-confirmed. The user generated schema-v1 report `108cc0dd-5e00-4120-92c1-3100c979bab4` at `2026-12-29T03:46:52Z` on HA Core `2026.12.3`, reporter `0.1.0`; its only source was `core_metadata` (collected), with `omissions: []`. The user invoked `github_reporter.upload_report` once for `kraroed/home-assistant-reports`, branch `main`, creating `home-assistant-reports/v1/2026/12/29/108cc0dd-5e00-4120-92c1-3100c979bab4.json`. HA returned content SHA `ffecfecadcb432561ad5202536309c80a4b7f32c` and commit `80f64635bf5b990d808f58e31d6579cb74504b53`. Independent GitHub retrieval confirmed the exact file bytes/blob SHA and commit diff. This verifies the complete Marketplace install → configuration → local generation → manual upload → independent GitHub verification flow, including actual token Contents write access. It does **not** validate broad diagnostic collection: schema v1 still contains only Core metadata. The one-time upload approval has been used; **no further upload is authorized without fresh explicit approval**. No further Home Assistant changes/restart, release, catalog submission, PR merge, or private-repository changes are authorized. Live reporter repository: public `main` head `b2422260d2e1e144bbcf08ea3f0e48cac7327ba3`; PRs #1–#7 merged. Exact-head CI run [52444121666](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52444121666) passed all four jobs: Home Assistant validation, HA Core 2026.11.0 tests, HA Core 2026.12.4 tests, and HACS validation.

> **Live Home Assistant validation — 2026-12-29:** The user confirmed Marketplace installation and successful configuration of the integration with private destination `kraroed/home-assistant-reports`, branch `main`, and report directory `home-assistant-reports`. The user successfully invoked `github_reporter.generate_report`; the returned report had ID `108cc0dd-5e00-4120-92c1-3100c979bab4`, generated_at `2026-12-29T03:46:52Z`, Home Assistant Core `2026.12.3`, reporter `0.1.0`, schema version `1`, `core_metadata` status `collected`, and no omissions. The user also confirmed that `github_reporter.upload_report` is visible in Developer Tools → Actions and that its config-entry selector and JSON report input fields appear. This validates the mobile service interface only; no upload was executed, no token write-scope probe was performed, and no real report was published. A real upload still requires separate explicit user approval. Live GitHub state: PRs #1–#7 are merged; current `main` head is `4c4665aa59e3a6da7bb77cf3b80daee967198406`; exact-head CI run [52443610515](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52443610515) passed all four jobs (Home Assistant validation, HA Core 2026.11.0 tests, HA Core 2026.12.4 tests, HACS validation). Documentation-only updates after this head require their own exact-head CI evidence. **Mandatory response handoff:** every project response must end with a suggested chat title and a complete, standalone, copy-ready `Refresh memory — ...` prompt in a WritingBlock; never omit the prompt or substitute the title.

> **Current live status — 2026-12-29 (supersedes contradictory historical status below):** All seven stacked PRs (#1–#7) are merged into the public default branch `main`. Integrated implementation head: `794945eb1e6690f652507804bb9b0e49a00be15a`. Exact-head post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed all four jobs: Home Assistant validation, Python tests on HA Core 2026.11.0, Python tests on HA Core 2026.12.4, and HACS validation. The integration is available through Home Assistant Marketplace → **Add from link**; the user has reported installing it. No full catalog submission, GitHub release, or real report upload has occurred. The config flow intentionally accepts **private GitHub repositories only**. The user has no existing private Home Assistant repository and has been advised to create a dedicated private repository named `home-assistant-reports`; creation is not yet confirmed. Once created, configure the integration with that repository, then proceed to mobile service-editor validation of the destination selector and JSON report input. Do not invoke `github_reporter.upload_report`. The user may run `github_reporter.generate_report` locally; that service does not upload or persist data. No Home Assistant configuration change or restart is authorized on the user's behalf.

> **Final default-branch CI passed — 2026-12-29:** The final integrated `main` head is `794945eb1e6690f652507804bb9b0e49a00be15a`. Post-merge push workflow [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) completed successfully against that exact commit. All four jobs passed: Home Assistant validation; Python tests on HA Core 2026.11.0; Python tests on HA Core 2026.12.4; and HACS validation. This supersedes earlier statements in this document that final-main CI was queued/in progress, that HACS had not passed, or that Marketplace distribution was blocked by GitHub license recognition. No release/catalog submission, Home Assistant installation/configuration change, or real GitHub report upload has occurred.

> **Default-branch integration checkpoint — 2026-12-29:** PR #1–#6 have now been merged into `main` in dependency order after confirming their exact implementation heads had successful CI runs. Merge commits: #1 `5dede1ded27cdb8ea025bf1f957c6e5685ee6121`; #2 `57244353b61d92319a78d96426fa7faab585834d`; #3 `bfc7ef7efbbfc443cdefbf774a4c78329f8d4734`; #4 `66698fcdb8e4435c7d499be952a3e4b0cfb324d0`; #5 `27f5c4a3caeb916aea3be82c88baed728f5238b7`; #6 `2682d9c8bf54d2271e7c642fc5ec5f07c6a834f0`. GitHub now recognizes the root MIT license on `main` (`license.key=mit`). PR #7 has been retargeted to `main` and marked ready for review; it remains open and unmerged. Its latest exact-head run before this retarget, `52423680409` on `c9f7c127457ac10e393c891568cda0a1180958b0`, passed Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4), but HACS failed solely because GitHub did not yet recognize the license on the default branch. A fresh HACS run on a new PR #7 merge ref is still required; do not claim HACS passed until it does. PR #7's documentation is being reconciled to this state. No Home Assistant installation/configuration change, release/catalog submission, or real GitHub report upload has occurred. Historical statements below that say PRs #1–#7 are all open/draft/unmerged or that `main` lacks the integration/license are superseded by this checkpoint.

> **Repository metadata update — 2026-12-28:** GitHub API now confirms the repository description is set to `Privacy-first Home Assistant integration for generating and manually publishing schema-validated diagnostic reports to GitHub` and topics are set to `diagnostics`, `github`, `home-assistant`, `home-assistant-custom-component`, `home-assistant-integration`, `privacy`, and `reporting`. The latest HACS job from run `52422975263` still reported missing description/topics, so that run is stale or otherwise inconsistent with the current repository metadata and must not be treated as a fresh validation of the settings. Its log did confirm the brand validation completed successfully. A new HACS run is required. GitHub license metadata remains null; the default branch still lacks the LICENSE file. PR #7 branch head before this documentation update: `f7b131360d9c0502d79df7ceb9de6aac72bf0764`.

> **Brand asset milestone — 2026-12-28:** Added original local integration icons to PR #7 at `custom_components/github_reporter/brand/icon.png` (256×256 transparent PNG) and `icon@2x.png` (512×512 transparent PNG), commit `965c6c6292ce0833000aba0d7aa1e0f7c8264106`. These are project-specific report/document artwork and do not use Home Assistant branding. CI run [52422915209](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52422915209) was queued for this exact head at last check; no pass is claimed yet. HACS still needs a rerun to confirm the brand check is resolved. Repository description and topics remain unset. The MIT `LICENSE` exists on the PR branch, but GitHub's license metadata is null because default `main` still contains only the original README; do not treat license detection as fixed until default-branch distribution is approved and validated. PRs #1–#7 remain open, draft, and unmerged.

> **Public-repository HACS validation — 2026-12-28:** GitHub confirms the repository is public. PR #7 head `3f9076a1e7ce04d5e1a25ceea43cc7e77436a61e` completed run [52422499882](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52422499882). Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed. HACS validation ran and failed 4 of 10 checks: repository description missing, GitHub license metadata not recognized, valid topics missing, and integration brand assets missing at `custom_components/github_reporter/brand/icon.png`. It warned that manifest categories are absent, but that warning did not count as a failed check. The `LICENSE` file contains the MIT text, but GitHub's repository API still reports `license: null`; investigate GitHub license detection before changing the license. PRs #1–#7 remain open, draft, and unmerged. Default `main` still contains only the original README. No Marketplace installation or live HA validation has occurred.

> **Public repository update — 2026-12-28:** GitHub now reports this repository as public. PR #7 head `4e6ae7f85a25fe6b1bf21c6284fef30a71195864` completed CI run [52416765401](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416765401): Home Assistant validation and both Python test legs passed; HACS validation was skipped and is not counted as passed. The default `main` branch still contains only the original README, while the integration and HACS metadata remain on the stacked PR #7 branch. PRs #1–#7 remain open, draft, and unmerged. Marketplace installation is not yet available.

> **Latest exact-head CI — 2026-12-28:** PR #7 head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3`, run [52416191683](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416191683), completed successfully. Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed; HACS validation was skipped because the repository was private at the time of that historical CI run. PRs #1–#7 remain open, draft, and unmerged. No Marketplace installation or live Home Assistant validation has occurred. Subsequent documentation-only commits have advanced the branch beyond the validated head; no workflow run is currently associated with the latest documentation-only head.

> **Latest exact-head CI reconciliation — 2026-12-28:** PR #7 head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`, run [52412006324](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52412006324), completed successfully. Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed. HACS validation was skipped because the repository is private; it did not pass. This run validates the complete Marketplace-readiness documentation head. The repository remains private, its default `main` branch still lacks the integration tree, and PRs #1–#7 remain open, draft, and unmerged. No visibility change, merge, release, HA installation, or real report upload occurred.

> **Live reconciliation — 2026-12-28:** PR #7 head `3ffbf53442f3f7bc868b24f74120a564f9a04dda` passed exact-head CI run [52412006324](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52412006324): Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4) passed; HACS was skipped in that historical run. PRs #1–#7 were individually verified open, draft, and unmerged. The repository is public; the default `main` branch contains only `README.md`, while the complete integration tree is on PR #7's stacked feature branch. Marketplace installation is therefore blocked by visibility and default-branch content. No release, merge, visibility change, live HA installation, or real upload has occurred.

> **Current update — 2026-12-28:** Corrected PR #7 head `12c0768d2a7ce7ea0418adf853a3ea9118058b26` passed exact-head CI run [52403756343](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52403756343): Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4) passed; HACS was skipped because the repository is private. This validates the malformed-201 fixture correction, malformed-response verification path, and redirect suppression. PRs #1–#7 remain open, draft, and unmerged. No live HA change or real GitHub report write has occurred.

# Current project status



**Last reconciled:** 2026-12-28 against live GitHub repository, PR, branch, tree, and Actions data. Latest PR #7 exact-head CI: run `52416191683` passed on `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3`.

## Product boundary
This repository is a standalone Home Assistant-specific reporting integration. It is not a generic reporting platform. RustGIS and unrelated software projects are explicitly out of scope. Health Manager may be considered as an optional Home Assistant source adapter later, but is not a dependency.

Repository: https://github.com/kraroed/home-assistant-github-reporter  
Visibility: public; default branch: `main`.

## Pull request stack
PRs #1–#7 remain **open, draft, and unmerged**. PR #6 is stacked on PR #5. Preserve the stack; do not merge or release without explicit approval.

| PR | Branch | Last known head | Purpose |
|---|---|---|---|
| [#1](https://github.com/kraroed/home-assistant-github-reporter/pull/1) | `docs/project-handbook` | `b1039baa6e80f23f288aafaf249c2100c1abb585` | Project handbook and scope |
| [#2](https://github.com/kraroed/home-assistant-github-reporter/pull/2) | `feature/integration-foundation` | `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` | Config flow and private GitHub destination foundation |
| [#3](https://github.com/kraroed/home-assistant-github-reporter/pull/3) | `docs/report-schema-v1` | `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e` | Strict report schema v1 contract |
| [#4](https://github.com/kraroed/home-assistant-github-reporter/pull/4) | `feature/report-v1-validator` | `8b5cad2dc04df078960a9085b57f56fdcf3c74f3` | Runtime validator and deterministic serializer |
| [#5](https://github.com/kraroed/home-assistant-github-reporter/pull/5) | `feature/core-metadata-report-builder` | `f7239778b1d8f311b8a4639fc86e2304c834e6d3` | Typed metadata builder, adapter, official test harness and compatibility matrix |
| [#6](https://github.com/kraroed/home-assistant-github-reporter/pull/6) | `feature/manual-local-report-service` | `8bfb65b39b2eab3394e315a3b10b0ad51da81e3d` | Explicit local-only report-generation service |
| [#7](https://github.com/kraroed/home-assistant-github-reporter/pull/7) | `design/manual-github-report-upload` | documentation-only commits after validated head | Manual GitHub upload implementation and tests |

## Marketplace readiness

- PR #7 feature branch contains root `README.md`, `hacs.json`, `info.md`, one integration under `custom_components/github_reporter`, and a manifest with required identity/version fields.
- The repository's `main` branch currently contains only `README.md`; the feature branch is not the default branch. All PRs #1–#7 remain open/draft/unmerged by project rule.
- Repository visibility is private; Marketplace requires a public GitHub repository. Repository description and topics are currently empty. No Home Assistant brand asset directory/icon is present.
- The HACS workflow is configured but conditionally skipped for private repositories. HACS validation has not passed.
- The exact safe sequence and distinction between Add from link and catalog inclusion are documented in `docs/MARKETPLACE_READINESS.md`.
- Do not change visibility, merge/release, or ask for mobile validation until the required distribution gates are explicitly approved and completed.

## Implemented
- Explicit `github_reporter.generate_report` response service on PR #6. It is invoked manually, returns a validated JSON-native schema-v1 report, and does not upload or persist it.
- Initial `github_reporter.upload_report` service on PR #7. It accepts only a supplied report and one selected loaded destination; requires authenticated administrator context; validates and serializes before network access; and uses a single create-only PUT plus at most one exact-byte verification GET.
- Home Assistant integration scaffold, private-repository config flow, token masking/storage, destination options, and read-only GitHub repository validation.
- Strict JSON schema v1 contract and matching runtime validator.
- Deterministic compact UTF-8 serializer, duplicate-key rejection, fixed allowlists, and 256 KiB payload ceiling.
- Pure typed Core metadata report factory and narrow HA adapter that reads only Core and integration version strings.
- Official version-matched `pytest-homeassistant` test harness and minimum/current compatibility matrix.
- CI pins `habluetooth` to the exact Core Bluetooth manifest version for each matrix leg.

The repository metadata `permissions.push` check proves account-level repository access, not the fine-grained token's Contents: write scope. The first future upload must verify the actual token permission safely.

## Exact-head CI evidence
- PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b`, run `52381703725`: Python tests and Home Assistant validation passed.
- PR #3 head `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e`, run `52382455049`: Python tests and Home Assistant validation passed.
- PR #4 head `8b5cad2dc04df078960a9085b57f56fdcf3c74f3`, run `52384461440`: Python tests and Home Assistant validation passed.
- PR #5 exact head `f7239778b1d8f311b8a4639fc86e2304c834e6d3`, run `52389135692`: HA 2026.11.0 tests, HA 2026.12.4 tests, and Home Assistant validation passed; HACS was skipped because the repository is private.
- PR #7 latest completed exact-head CI run `52412006324` validated head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`; the current branch head is `c5a914b165661f48cd6fbd17ab0f6ed57e615a30` and contains only subsequent documentation reconciliation commits, with no workflow run associated yet: Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4) passed; HACS was skipped because the repository is private.
- HACS was skipped because the repository is private; it was not passed.

## Scope and safety boundary
- No broad HA data collection; schema v1 permits only `core_metadata`.
- The local-only `github_reporter.generate_report` response service is implemented on draft PR #6. Run `52390079083` on head `68fe6848edfbf0ce99e19bbccdf113abee2a7e21` passed Home Assistant validation but both Python matrix legs failed in the multi-entry lifecycle test: Home Assistant had already loaded the second entry when both were added before the first setup. The test was corrected to add the second entry after the first setup. Corrected code commit `6ab6eb35a451faa592940d87c155e329cdfa6383` is followed by documentation reconciliation. Exact-head run `52391077992` is in progress on documentation head `c2ad03729756d3474f4cae070d8988d8ece39f67`; both HA test matrix legs and Home Assistant validation remain required.
- No scheduler, automatic triggers, upload retries, report history, entities, or dashboard. The manual upload service is implemented but has not been used for a real write.
- No startup/setup/reload report generation or upload.
- No live HA installation or runtime validation has been performed.
- No HA configuration, devices, or user data have been modified.

## Supported runtime
Supported minimum: Home Assistant Core **2026.11.0** and Python **3.14.2 or newer**. The second tested Core version is **2026.12.4**. PR #5 exact-head CI passed both version-matched official `pytest-homeassistant` legs. PR #6's corrected implementation exact-head run `52391237345` passed; later docs-only commits are not covered by that run. Python setup uses selector `3.14`; setup-python selects an available patch satisfying the Core minimum. Each test leg explicitly installs the `habluetooth` version pinned by that Core release's Bluetooth manifest: 7.1.2 for 2026.11.0 and 7.2.1 for 2026.12.4.

## Next work
1. Prepare an approved Home Assistant brand icon and complete the applicable brand registration/validation.
2. Review and prepare repository description/topics.
3. Obtain explicit approval for the public visibility and default-branch integration steps required for Marketplace installation; preserve the existing draft PR state until approved.
4. Run HACS Action on the public candidate and resolve every finding; rerun the supported CI gates on the candidate default branch.
5. Only after Marketplace installation is available, validate destination labels and JSON-object paste behavior in the user's mobile Home Assistant service editor without invoking upload.
6. Keep live HA installation/configuration and real GitHub report writes behind separate explicit approval.

## Open decisions beyond the next slice
- GitHub Contents write behavior, conflict/rate-limit policy, and upload verification.
- Future source additions and their individual privacy contracts.
- Whether any text-bearing format is justified after JSON-only behavior is proven.
- Retention/idempotency policy if local history is later introduced.
- HACS public Marketplace eligibility and branding.


## Manual GitHub upload design phase
- Historical design phase: PR #7 initially added `docs/MANUAL_GITHUB_UPLOAD_DESIGN.md`; it has since been approved and implemented as a separate manual uploader. The design document is retained as decision history. Latest source review confirms Core config-entry selector availability and documents admin-helper context-free semantics. The current exact-head CI is tracked in PR #7; HACS is skipped because the repository is private.
- Proposed workflow keeps `generate_report` local-only and introduces a distinct `upload_report` action that accepts and revalidates a supplied schema-v1 report.
- The implemented config-entry selector and JSON-native object input passed Home Assistant validation and mocked service tests. Actual mobile selector/editor usability remains unvalidated; see the implementation section below.
- PR #7 is stacked on PR #6. Keep PRs #1–#7 open, draft, and unmerged.


> **PR #7 exact-head CI closure — 2026-12-28:** Head `c76a4b0fd68a9446f01f18f6768a3f63005aaeef`, run `52400837276`: overall workflow conclusion success. Home Assistant validation and both Python test matrix legs passed; HACS was skipped because the repository is private.

> **Upload design clarification — 2026-12-28:** The initial success response omits a browser URL and returns only fixed repository/path/commit metadata. The 256 KiB ceiling applies to canonical UTF-8 serialization of the already-parsed JSON-native service object and must be enforced before any HTTP request; it is not a claim that the integration can reject raw request bytes before Home Assistant parses them.


## Manual GitHub report upload implementation — 2026-12-28

- [x] User explicitly approved implementation of the PR #7 uploader and automated tests.
- [x] Keep `generate_report` local-only; add a separate `upload_report` service that accepts a supplied report.
- [x] Add a config-entry selector filtered to `github_reporter` and JSON-native object input.
- [x] Require a non-empty authenticated user context in addition to Home Assistant's admin-service wrapper.
- [x] Resolve the selected entry and revalidate integration domain, loaded state, owner, repository, token, branch, and report directory before network access.
- [x] Reuse the strict schema-v1 validator/serializer and enforce the 262,144-byte canonical payload ceiling before HTTP.
- [x] Add one create-only Contents API PUT with no `sha`, fixed API host, shared HA aiohttp session, and bounded timeout.
- [x] Add at most one verification GET for ambiguous outcomes; compare exact bytes; never retry PUT automatically.
- [x] Add mocked tests for create-only success, idempotency, byte conflict, unexpected 200, timeout, server error, missing file, invalid report/destination, unloaded destination, and missing user context.
- [x] Extend tests for authenticated administrator success, non-admin rejection, and malformed owner/repository/token/branch/report-directory settings.
- [x] Pass exact-head CI for uploader implementation head `5866c6d36f314c10c4ef19e9d1b32e392c0848e4`, run `52402635771`: both HA Core test legs and Home Assistant validation passed; HACS was skipped because the repository is private.
- [x] Pass documentation-inclusive exact-head CI on `e4677b38b860294365ab2b96f84679c3f11f7884`, run `52402924667`: both HA Core test legs and Home Assistant validation passed; HACS was skipped because the repository is private.
- [x] Harden ambiguous create response handling: malformed 201 JSON now triggers one verification GET; disable redirects for PUT and verification GET.
- [x] Add a regression test for malformed 201 JSON and verify redirects are disabled.
- [ ] Pass exact-head CI for the latest transport-hardening code and regression test.
- [ ] Validate the service selectors and report paste workflow in the user's mobile HA frontend.
- [ ] Obtain separate explicit approval before any live report upload. No upload has occurred.


## Marketplace readiness reconciliation — 2026-12-28

See [docs/MARKETPLACE_READINESS.md](docs/MARKETPLACE_READINESS.md) for official requirements and the approval-gated sequence. The current repository state cannot yet be installed from Marketplace: it is private, and the default branch has only the original README. The feature branch contains the integration and basic HACS metadata, but no brand assets are present and repository description/topics are empty. HACS Action has not passed; the CI job is skipped for private repositories. Add from link requires public repository access and a suitable default-branch integration tree; catalog inclusion additionally requires a full release and a separate `hacs/default` pull request.


## Documentation-only follow-up after exact-head CI — 2026-12-28

The completed run [52412006324](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52412006324) passed on code/documentation head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`. Subsequent README, CURRENT_STATUS, and TASK_CHECKLIST reconciliation commits advanced PR #7 to `c5a914b165661f48cd6fbd17ab0f6ed57e615a30`. The new head contains documentation-only changes; no workflow run is currently associated with it, so do not describe `c5a914b165661f48cd6fbd17ab0f6ed57e615a30` as exact-head CI-passed. The validated implementation remains unchanged. PRs #1–#7 remain open, draft, and unmerged.


## Marketplace branding clarification — 2026-12-28

Current Home Assistant guidance (Core 2026.3+) places custom integration icons/logos inside `custom_components/github_reporter/brand/`; a separate Home Assistant Brands repository submission is no longer the normal custom-integration path. The current publishing guide shows this folder as part of the custom integration tree and says Marketplace pre-install imagery is sourced from the latest release of catalog integrations. Minimum practical asset set: transparent/trimmed `icon.png` (256×256) and `icon@2x.png` (512×512); optional logo and dark-mode variants. Do not use Home Assistant's own brand assets. Sources: https://contributors.home-assistant.io/marketplace/guides/integrations/ and https://contributors.home-assistant.io/blog/2026/02/24/brands-proxy-api/.

Suggested GitHub repository description (not applied): **Privacy-first Home Assistant integration for generating and manually publishing schema-validated diagnostic reports to GitHub.**

Suggested topics (not applied): `home-assistant`, `home-assistant-integration`, `home-assistant-custom-component`, `github`, `diagnostics`, `reporting`, `privacy`.


## Exact-head CI closure — 2026-12-28

The latest observed PR #7 head `e435449e9eb936534d92ed1c42a7c51393e8d350` passed exact-head workflow run [52414075838](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52414075838). Job conclusions: Home Assistant validation — success; Python tests (HA Core 2026.11.0) — success; Python tests (HA Core 2026.12.4) — success; HACS validation — skipped because the repository is private. All PRs #1–#7 were individually rechecked as open, draft, and unmerged. This confirms automated checks for this exact head only; it does not change Marketplace blockers or establish live HA behavior.


## PR #7 exact-head CI closure — 2026-12-28 (latest)

- [x] Verify current PR #7 head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3` against workflow run [52416191683](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416191683).
- [x] Home Assistant validation passed.
- [x] Python tests passed on HA Core 2026.11.0 and 2026.12.4.
- [x] Record HACS validation as skipped because the repository is private; it did not pass.
- [x] Recheck PRs #1–#7: all remain open, draft, and unmerged.
- [ ] Continue Marketplace preparation. Repository visibility, default-branch content, brand assets, repository metadata, and HACS validation remain blockers; do not change visibility, merge, release, or request mobile validation until Marketplace installation is available.


## Documentation-only head after exact-head CI — 2026-12-28

The exact-head run `52416191683` passed on `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3`. The follow-up documentation commits reconciled README, CURRENT_STATUS, and TASK_CHECKLIST and advanced the branch. No workflow run is currently associated with the latest documentation-only head. Do not describe `c5136f5508c2ba7fe376947ecd2bfe34f316ab22` as exact-head CI-passed.


## Fresh HACS validation — 2026-12-29

Workflow run [52423479153](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52423479153) ran on PR #7 head `72e58a304603fd64bdc94d25be1374cb34a3b6f4`. HACS completed with 1/10 checks failed: repository description, topics, and local brand validation passed; only license recognition failed because GitHub still reports no recognized license on the default branch. Manifest categories generated a warning, not a failure. Earlier missing-description/topics/brand results are superseded. Home Assistant validation and HA 2026.12.4 tests passed; HA 2026.11.0 tests were still running when this note was prepared. Overall exact-head CI is therefore pending, not passed. See `docs/MARKETPLACE_READINESS.md` for detail.
