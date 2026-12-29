## Current verified checkpoint — 2026-12-29
- [x] Refresh live GitHub state: public `main` head `aab32bb8155d9da2d051c7001c1cb26f85ee8dad`; PRs #1–#7 merged.
- [x] Verify exact-head push CI [52445250456](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52445250456): HACS validation, Home Assistant validation, HA Core 2026.11.0 tests, and HA Core 2026.12.4 tests all passed.
- [x] Reconcile the verified Marketplace install, configured private destination, schema-v1 local generation, and one independently verified upload in the living docs. The upload's one-time approval is consumed; obtain fresh explicit approval before any further upload/retry/test write/private destination change.
- [x] Keep `entity_health_summary` clearly marked as proposed only; no provider, schema-v2 validator, service option, or runtime collection is implemented.
- [ ] Complete and review the schema-v2 contract and compatibility plan before coding.
- [ ] Validate the proposed 20,000-state cap with benchmarks and supported-HA-version tests before treating it as an implementation limit.
- [ ] Implement only after design review; preserve v1 validation/upload compatibility and add adversarial privacy/resource tests.
- [ ] Obtain separate user approval before any HA runtime change or live validation of a new source.

Historical checklist entries below are retained for traceability; earlier PR states, branch heads, and CI checkpoints are superseded by the verified checkpoint above.

## Next reporting source — design proposal only (2026-12-29)
- [x] Verify exact-head CI on documentation head `3489d973b46e8c8a1a3e84c34119807b55046835`: run [52444781688](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52444781688), all four jobs passed.
- [x] Review current source catalog, closed v1 schema, runtime validator, report builder, service contract, and security/privacy constraints.
- [x] Identify a narrow next candidate: per-report opt-in aggregate entity health counts, without entity/domain identifiers or values.
- [x] Document the proposal in `docs/ENTITY_HEALTH_SUMMARY_SOURCE.md` and link it from the source catalog.
- [ ] Design and review schema v2 while preserving v1 validation/upload compatibility.
- [ ] Confirm supported Home Assistant state-machine API behavior on HA Core 2026.11.0 and 2026.12.4.
- [ ] Implement opt-in service input (default false), source provider, strict v2 validator/schema, and adversarial tests only after the design is approved internally.
- [ ] Pass exact-head CI across both Core test versions, Home Assistant validation, and HACS.
- [ ] Obtain separate user-side live validation approval before changing Home Assistant or testing any new source in the user's installation.

> **Current live status — 2026-12-29 (supersedes contradictory historical status below):** All seven stacked PRs (#1–#7) are merged into the public default branch `main`. Integrated implementation head: `794945eb1e6690f652507804bb9b0e49a00be15a`. Exact-head post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed all four jobs: Home Assistant validation, Python tests on HA Core 2026.11.0, Python tests on HA Core 2026.12.4, and HACS validation. The integration is available through Home Assistant Marketplace → **Add from link**; the user has reported installing it. No full catalog submission, GitHub release, or real report upload has occurred. The config flow intentionally accepts **private GitHub repositories only**. The user has no existing private Home Assistant repository and has been advised to create a dedicated private repository named `home-assistant-reports`; creation is not yet confirmed. Once created, configure the integration with that repository, then proceed to mobile service-editor validation of the destination selector and JSON report input. Do not invoke `github_reporter.upload_report`. The user may run `github_reporter.generate_report` locally; that service does not upload or persist data. No Home Assistant configuration change or restart is authorized on the user's behalf.

> **Final default-branch CI passed — 2026-12-29:** The final integrated `main` head is `794945eb1e6690f652507804bb9b0e49a00be15a`. Post-merge push workflow [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) completed successfully against that exact commit. All four jobs passed: Home Assistant validation; Python tests on HA Core 2026.11.0; Python tests on HA Core 2026.12.4; and HACS validation. This supersedes earlier statements in this document that final-main CI was queued/in progress, that HACS had not passed, or that Marketplace distribution was blocked by GitHub license recognition. No release/catalog submission, Home Assistant installation/configuration change, or real GitHub report upload has occurred.

> **Default-branch integration checkpoint — 2026-12-29:** PR #1–#6 have now been merged into `main` in dependency order after confirming their exact implementation heads had successful CI runs. Merge commits: #1 `5dede1ded27cdb8ea025bf1f957c6e5685ee6121`; #2 `57244353b61d92319a78d96426fa7faab585834d`; #3 `bfc7ef7efbbfc443cdefbf774a4c78329f8d4734`; #4 `66698fcdb8e4435c7d499be952a3e4b0cfb324d0`; #5 `27f5c4a3caeb916aea3be82c88baed728f5238b7`; #6 `2682d9c8bf54d2271e7c642fc5ec5f07c6a834f0`. GitHub now recognizes the root MIT license on `main` (`license.key=mit`). PR #7 has been retargeted to `main` and marked ready for review; it remains open and unmerged. Its latest exact-head run before this retarget, `52423680409` on `c9f7c127457ac10e393c891568cda0a1180958b0`, passed Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4), but HACS failed solely because GitHub did not yet recognize the license on the default branch. A fresh HACS run on a new PR #7 merge ref is still required; do not claim HACS passed until it does. PR #7's documentation is being reconciled to this state. No Home Assistant installation/configuration change, release/catalog submission, or real GitHub report upload has occurred. Historical statements below that say PRs #1–#7 are all open/draft/unmerged or that `main` lacks the integration/license are superseded by this checkpoint.

## Repository metadata confirmation — 2026-12-28
- [x] Confirm GitHub repository description is now populated.
- [x] Confirm seven relevant GitHub topics are now populated.
- [x] Confirm HACS brand validation completed successfully on the icon-asset run.
- [ ] Obtain a fresh HACS validation run after description/topics were set; prior run `52422975263` still logged the earlier missing-metadata failures and is not accepted as validation of the updated settings.
- [ ] Resolve GitHub license metadata (`license:null`) through an approved default-branch distribution plan.

## Brand asset and CI follow-up — 2026-12-28
- [x] Create and add `custom_components/github_reporter/brand/icon.png` (256×256 transparent PNG).
- [x] Create and add `custom_components/github_reporter/brand/icon@2x.png` (512×512 transparent PNG).
- [x] Keep the artwork independent of Home Assistant's own logo/branding.
- [ ] Confirm the HACS brand validation check passes on a public-repository PR run.
- [ ] Set repository description and valid topics in GitHub repository settings; the connected GitHub actions do not expose these settings.
- [ ] Resolve GitHub license detection after an approved default-branch distribution path makes the existing MIT `LICENSE` visible on `main`.
- [ ] Reconcile exact-head CI after all documentation changes; run `52422915209` on icon commit `965c6c6292ce0833000aba0d7aa1e0f7c8264106` was queued at last check.

## Public HACS validation follow-up — 2026-12-28
- [x] Verify repository visibility is public.
- [x] Recheck PRs #1–#7: all open, draft, and unmerged.
- [x] Run HACS validation in public context on PR #7 head `3f9076a1e7ce04d5e1a25ceea43cc7e77436a61e` (run `52422499882`).
- [x] Confirm Home Assistant validation and Python test legs (Core 2026.11.0 and 2026.12.4) passed on that run.
- [ ] Resolve HACS failure: set a repository description.
- [ ] Resolve HACS failure: configure valid repository topics.
- [ ] Resolve HACS failure: make GitHub recognize the existing MIT `LICENSE` file (`license` API metadata currently null).
- [ ] Resolve HACS failure: add reviewed local brand assets at `custom_components/github_reporter/brand/icon.png` (and high-DPI `icon@2x.png`).
- [ ] Consider adding supported Home Assistant integration categories to `manifest.json`; HACS currently warns but does not fail this check.
- [ ] Re-run HACS and the full test/validation matrix after fixes.
- [ ] Obtain explicit approval before integrating the PR stack into default `main`; no PR merge is authorized by making the repository public.

## Public repository follow-up — 2026-12-28
- [x] Verify GitHub repository visibility is public.
- [x] Recheck PRs #1–#7: all remain open, draft, and unmerged.
- [x] Verify PR #7 current head `4e6ae7f85a25fe6b1bf21c6284fef30a71195864` completed run [52416765401](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416765401): Home Assistant validation and both Python test legs passed.
- [ ] Rerun the PR workflow in the public-repository context; HACS validation was skipped in run `52416765401` and is not passed.
- [ ] Add reviewed local brand assets and repository description/topics.
- [ ] Obtain explicit approval before integrating the PR stack into the default `main` branch; no PR merge is authorized by the visibility change.
- [ ] Re-run HACS, hassfest, and the supported Python matrix against the default-branch candidate before Marketplace installation.

# Task checklist

Update this checklist in the same work cycle as implementation, tests, CI, and live validation. Do not mark a task complete based on plans alone.

## Repository and handbook
- [x] Create standalone private GitHub repository.
- [x] Establish `main` as default branch.
- [ ] Merge initial living handbook after review.
- [x] Add MIT license file.
- [ ] Add contribution guidance and issue templates where useful.
- [x] Add HACS metadata and a single integration directory.
- [ ] Add custom-integration brand assets under `custom_components/github_reporter/brand/` (not a separate Brands-repository submission); validate PNG dimensions and transparency.

## Architecture and threat model
- [x] Confirm supported HA/Core/Python versions: minimum Core 2026.11.0 / Python >=3.14.2; additionally tested Core 2026.12.4.
- [x] Select provisional fine-grained PAT authentication and document token scope.
- [x] Define one-config-entry-per-private-repository destination model.
- [x] Specify versioned report schema v1 and stable schema identifier.
- [x] Specify explicit top-level, source, and omission-reason allowlists for v1.
- [x] Specify field bounds, strict unknown-field rejection, and 256 KiB serialized payload cap.
- [x] Specify privacy exclusions and adversarial schema/serialization test cases.
- [x] Implement and execute schema validation and strict serialization tests (independent JSON Schema test suite; latest corrective CI pending).
- [ ] Define redaction behavior for future text-bearing sources and test it.
- [x] Add initial GitHub owner/repository and path validation.
- [ ] Define API rate-limit, retry/backoff, idempotency, and upload-history behavior.
- [ ] Define runtime unload and future event-listener lifecycle.

## Integration foundation
- [x] Create custom integration scaffold and manifest.
- [x] Add initial config flow and options flow.
- [x] Add password-masked token entry and config-entry credential storage.
- [x] Validate private repository visibility and account-level push access without writing.
- [x] Ensure startup does not contact GitHub or upload data.
- [ ] Add token reauthentication/reconfiguration when runtime operations need it.
- [ ] Add integration diagnostics with secrets redacted.
- [ ] Add services/entities only where they improve usability.

## Reporting engine
- [x] Document schema-versioned JSON envelope v1.
- [x] Implement strict version-1 runtime validator from the checked-in JSON Schema contract.
- [ ] Implement bounded collection interface and provider contracts.
- [ ] Implement redaction before serialization for any future text-bearing provider.
- [x] Implement deterministic UTF-8 JSON serialization.
- [x] Implement 256 KiB payload cap and bounded omission metadata.
- [ ] Implement deterministic paths and idempotent upload.
- [ ] Verify uploaded content without exposing credentials.
- [ ] Implement local delivery history and retention.

## Home Assistant data providers
- [x] Specify Core metadata as the sole initial report source.
- [x] Implement isolated Core/integration version metadata adapter; no broader Core data collection.
- [ ] Config-entry/integration setup summaries (separate privacy review first).
- [ ] Entity availability aggregates and explicit allowlisted metadata.
- [ ] Automation/script status summaries.
- [ ] Device/service summaries.
- [ ] Backup/recorder signals through supported interfaces.
- [ ] Startup/restart/recovery events.
- [ ] Optional Health Manager adapter, independently testable.

## Quality and release
- [x] Add 24 initial unit/config-flow tests for the integration foundation.
- [x] Add CI workflow for Python tests, hassfest, and conditional HACS validation.
- [x] Pass Python tests and hassfest on PR #2 exact head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` (run `52381703725`).
- [x] Record HACS as skipped while repository is private; do not describe it as passed.
- [x] Add executable schema validation, serializer, boundary, and adversarial privacy tests (corrective exact-head CI pending).
- [ ] Run HACS validation after the repository becomes public; do not change repository visibility just to satisfy CI.
- [ ] Install on user's HA OS and validate initial disabled/no-upload behavior.
- [ ] Validate private test-repository report upload after implementation and explicit approval.
- [ ] Prepare release notes and exact tag/manifest version check.
- [ ] Obtain explicit approval before merge and release.


## Report schema v1 implementation update
- [x] Add isolated strict runtime validator for report schema v1.
- [x] Add duplicate JSON object-key rejection when parsing report JSON.
- [x] Add deterministic UTF-8 JSON serializer with non-finite numbers rejected.
- [x] Enforce final serialized payload byte ceiling.
- [x] Add validator tests for allowlists, enums, UUID/timestamp rules, duplicates, count bounds, and payload boundary.
- [x] Add tests confirming the checked-in JSON Schema artifact is parseable and has closed-object/version constraints.
- [ ] Pass Python tests and Home Assistant validation on PR #4's latest exact head.
- [x] Reconcile implementation and tests with the JSON Schema using independent Draft 2020-12 conformance and format checks (corrective exact-head CI pending).
- [x] Implement typed Core metadata report factory and narrow HA metadata adapter; keep both separate from integration startup.
- [ ] Wire no automatic collection or upload; manual generation/upload remains a later milestone.


## PR #4 CI and schema parity follow-up
- [x] PR #4 exact-head workflow run `52383205414`: Python tests passed and Home Assistant validation passed.
- [x] Record HACS validation as skipped while repository remains private; not a pass.
- [x] Align runtime timestamp maximum length with the JSON Schema's 40-character bound.
- [x] Require integer type for `schema_version` in the JSON Schema, in addition to the constant value.
- [x] Add independent JSON Schema Draft 2020-12 meta-validation and format-aware contract tests using a test-only dependency.
- [ ] Pass CI on the new schema-parity commit's exact head.
- [ ] Implement and test the typed Core metadata report builder, still isolated from integration startup and all upload paths.


## PR #4 JSON Schema integer semantics correction
- [x] Diagnose run `52384057375`: one test incorrectly expected JSON Schema to reject numeric `1.0`.
- [x] Align runtime validator with Draft 2020-12 integer semantics for numeric value 1; continue rejecting booleans and non-integral values.
- [x] Test integral numeric version acceptance and non-integral version rejection in both schema and runtime validator.
- [x] Clarify schema contract and testing documentation.
- [ ] Pass CI on the correction's exact PR head.


## Latest exact-head CI gate
- [x] Diagnose prior run `52384057375`: schema test incorrectly expected JSON Schema to reject integral numeric `1.0`.
- [x] Align runtime behavior and tests with Draft 2020-12 integer semantics.
- [x] Reconcile current status and architecture documentation with implemented validator/serializer.
- [ ] Pass run `52384348811` on PR #4 head `677fc77a0df81de7d531e2492c140e37ad9ea58e`.
- [ ] After CI passes, implement the typed Core metadata provider and report factory in isolation; do not connect to setup, automatic collection, or upload.


## Typed Core metadata report builder — 2026-12-28
- [x] Pass PR #4 exact-head CI run `52384461440` on `8b5cad2dc04df078960a9085b57f56fdcf3c74f3`: Python tests and Home Assistant validation passed; HACS skipped because the repository is private.
- [x] Add a typed, pure Core metadata report factory that accepts only explicitly supplied version scalars.
- [x] Construct only the schema-v1 allowlisted fields and validate the document before returning it.
- [x] Normalize timezone-aware timestamps to UTC; reject naive timestamps.
- [x] Generate a fresh UUIDv4 by default and permit deterministic injection only for tests.
- [x] Add builder tests for exact output, timestamp handling, UUID handling, invalid versions, and fresh identifiers.
- [x] Pass Python tests and Home Assistant validation on PR #5 exact head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` in run `52385808696`.
- [x] Implement and unit-test the narrow HA runtime metadata adapter using Core `__version__` and loader-backed `Integration.version`; keep it disconnected from setup and upload.
- [ ] Perform a real HA installation/runtime test only after user approval; no upload without separate explicit approval.


## Home Assistant Core metadata runtime adapter — 2026-12-28
- [x] Confirm Home Assistant Core version source: `homeassistant.const.__version__`.
- [x] Confirm integration version source: `homeassistant.loader.async_get_integration(hass, DOMAIN)` and its manifest-backed `Integration.version`.
- [x] Add a narrow adapter that passes only those two scalar values to the typed report factory.
- [x] Test successful version sourcing and allowlisted output.
- [x] Test missing manifest version rejection and loader failure propagation.
- [x] Keep adapter disconnected from `async_setup_entry`, collection scheduling, GitHub transport, and uploads.
- [x] Pass Python tests and Home Assistant validation on PR #5 latest exact head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` in run `52385808696`.
- [ ] Perform live HA runtime verification only after user approval; do not upload data.


## PR #5 exact-head CI closure — 2026-12-28
- [x] Python tests passed on exact head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06`, run `52385808696`, job `162037589443`.
- [x] Home Assistant validation passed on the same exact head, job `162037589949`.
- [x] Record HACS validation as skipped because the repository is private; do not describe it as passed (job `162037592007`).
- [x] Reconcile current status, architecture, roadmap, testing guide, and README with the implemented adapter and exact-head result.
- [ ] Review/design an explicit local report-generation action with no startup or scheduled collection.
- [ ] Only after that design is reviewed, design a separate manual GitHub upload action and its least-privilege, privacy, idempotency, and failure tests.
- [ ] Live HA runtime verification and any report upload remain separate user-approved gates.


## Documentation follow-up CI gate
- [x] Reconcile the README and living project documentation with PR #5 implementation and prior CI evidence.
- [ ] Pass Python tests and Home Assistant validation on the new documentation-only PR #5 head; do not rely on run `52385808696`, which tested the earlier implementation head.


## Manual local report generation design — 2026-12-28
- [x] Specify an explicitly invoked local-only report-generation service response in `docs/MANUAL_REPORT_GENERATION.md`.
- [x] Specify no startup collection, scheduling, network, file persistence, credential reads, or upload.
- [ ] Decide and document minimum supported HA Core/Python versions.
- [ ] Verify service-response and authorization API contracts on supported versions.
- [ ] Implement and test the service only after those decisions; no live HA installation without user approval.
- [ ] Keep GitHub upload as a separate future design and approval gate.

## Documentation update CI gate
- [ ] Pass Python tests and Home Assistant validation on the new documentation/design head; the successful run `52386272374` tested the prior head `6c5481e4748d81c68aff887ebf827a0f77e86a42` only.


## Official HA test harness migration — 2026-12-28
- [x] Replace legacy `pytest-homeassistant-custom-component` dependency with version-selected official `pytest-homeassistant` in CI.
- [x] Change `MockConfigEntry` import to `pytest_homeassistant.common`.
- [x] Remove obsolete custom Bluetooth fixture override.
- [x] Remove redundant `enable_custom_integrations` fixture parameters from config-flow tests.
- [x] Add minimum HA 2026.11.0 and current HA 2026.12.4 matrix on Python 3.14.2.
- [x] Pass both version-matched Python test matrix legs and Home Assistant validation at PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d`, run `52388503976`.
- [x] Fix version-specific fixture dependency mismatch by pinning each Core release's manifest-matched `habluetooth` version (7.1.2 / 7.2.1).
- [x] Reconcile status, README, architecture, testing, and PR description after the matrix result.
- [ ] Obtain fresh exact-head CI after documentation updates.
- [ ] Only then implement the local report-generation action in a separate draft PR.

- [x] Correct setup-python selector from literal `3.14.2` to `3.14` after the Ubuntu 26.04 runner could not resolve that exact patch version.
- [x] Pass corrected exact-head minimum/current HA test matrix in run `52388503976` on head `8af0c855e35428ef0578d2bb679b35e7477b612d`.


## Local report-generation service (PR #6)
- [x] Add explicit `github_reporter.generate_report` service with `SupportsResponse.ONLY` and empty strict schema.
- [x] Use admin service helper and document context-free system-call semantics.
- [x] Return JSON-native response after shared validator/serializer and 256 KiB bound.
- [x] Register once across loaded config entries; unregister after final unload.
- [x] Add service documentation and focused tests for response, fresh IDs, extra fields, authorization, safe errors, no config-entry reads, and multi-entry lifecycle.
- [ ] Pass focused/full tests and Home Assistant validation on Core 2026.11.0 and 2026.12.4.
- [ ] Reconcile docs and record exact-head CI after any corrections.
- [ ] Live HA installation/invocation remains a separate approval gate.

- [x] Correct CI-discovered `AwesomeVersion` normalization in the metadata adapter.
- [x] Give lifecycle test entries distinct UUIDs.
- [ ] Verify both corrections in the new exact-head CI run.


## PR #6 lifecycle CI correction — 2026-12-28
- [x] Inspect failed exact-head run `52390079083` on `68fe6848edfbf0ce99e19bbccdf113abee2a7e21`.
- [x] Confirm Home Assistant validation passed; both HA 2026.11.0 and 2026.12.4 test legs failed only in `test_service_stays_registered_until_last_entry_unloads`.
- [x] Diagnose fixture ordering: adding both entries before setting up the first allows HA's initial integration setup to load both; the test then incorrectly attempts to set up an already-loaded second entry.
- [x] Correct test to add/setup the first entry before adding and setting up the second entry.
- [x] Commit correction as `6ab6eb35a451faa592940d87c155e329cdfa6383`.
- [ ] Pass exact-head CI run `52391077992` on reconciled head `c2ad03729756d3474f4cae070d8988d8ece39f67`, including both HA matrix legs and Home Assistant validation.
- [ ] Update PR #6 description and mark implementation validation complete only after exact-head CI passes.
- [ ] Live HA installation/invocation remains a separate explicit approval gate.


## PR #6 local report service — exact-head CI closure (2026-12-28)
- [x] Correct the multi-entry lifecycle test ordering after the initial exact-head failure.
- [x] Pass Home Assistant validation on PR #6 exact head `7b7179926204229faef159b19e79122967228c1f`, run `52391237345`.
- [x] Pass the complete Python test suite on HA Core 2026.11.0 on the same exact head and run.
- [x] Pass the complete Python test suite on HA Core 2026.12.4 on the same exact head and run.
- [x] Record HACS as skipped because the repository is private; it is not a passed check.
- [x] Reconcile README, current status, architecture, manual-generation, and local-service status notes with the completed exact-head run.
- [ ] Obtain fresh exact-head CI for any subsequent documentation-only commits.
- [ ] Live HA installation/invocation remains a separate explicit approval gate.
- [ ] Design GitHub upload as a separate manual action with its own least-privilege, privacy, conflict, verification, and failure contract; do not implement or upload until separately approved.


## Manual GitHub report upload — design phase (2026-12-28)
- [x] Keep local `github_reporter.generate_report` separate from all GitHub network delivery.
- [x] Add design-only proposal for a distinct `github_reporter.upload_report` action in `docs/MANUAL_GITHUB_UPLOAD_DESIGN.md`.
- [x] Specify supplied-report validation, configured-destination selection, least-privilege Contents: write, create-only paths, idempotent verification, bounded failures, privacy, and test gates.
- [x] Verify Core `ConfigEntrySelector` with integration filter on 2026.11.0 and 2026.12.4; frontend display still requires UI validation.
- [x] Verify `async_register_admin_service` behavior on both Core tags; missing user context bypasses the admin check, so handler must explicitly reject it.
- [x] Align upload input with a JSON-native object and existing strict validator/serializer instead of requiring pasted JSON text.
- [x] Confirm existing config-entry data/options and safe report-directory validation can be reused without config-flow changes.
- [ ] Review and approve the upload design before implementation.
- [ ] Obtain separate explicit approval before implementing upload or performing any live upload.


## Manual GitHub upload design review — 2026-12-28 follow-up
- [x] Pass PR #7 exact-head required CI run `52392477968` on earlier design head `7565d974938711c2eb558b486533492491ce178a`: HA validation and both Python matrix legs passed; HACS skipped because private.
- [x] Verify official Home Assistant frontend documentation for the config-entry selector and its integration filter.
- [x] Verify official object-selector behavior: without `fields`, it is a syntax-highlighted YAML editor; retain strict runtime report validation.
- [x] Inspect Core `Context` and admin-service wrapper semantics; document that missing `user_id` is not rejected by the helper and that `parent_id` is only a provisional direct-call discriminator.
- [x] Review official Contents API status codes and correct the design so it does not assume a single duplicate-path response or treat every 422 as an existing file.
- [x] Update design document and PR description with the findings and exact CI boundary.
- [x] Obtain exact-head CI for the current PR #7 branch head; run `52400837276` passed on `c76a4b0fd68a9446f01f18f6768a3f63005aaeef`.
- [ ] Verify multi-destination labels and paste/edit of a complete schema-v1 JSON object in the user's actual mobile HA service UI.
- [ ] Add automated service-context tests across Core 2026.11.0 and 2026.12.4 before choosing a `parent_id` guard.
- [ ] Add mocked Contents API response/timeout tests before implementation.
- [ ] Review and approve the upload design before any uploader implementation; obtain separate approval before a real upload.

## Upload action context propagation correction — 2026-12-28
- [x] Trace authenticated frontend service calls: `ActiveConnection.context()` creates a context with the logged-in user ID.
- [x] Trace frontend-started scripts: the WebSocket command passes that user context to `Script.async_run`.
- [x] Trace script service actions: Home Assistant reuses the script context when invoking child services.
- [x] Reject `parent_id is None` as a proposed UI-only guard; frontend-started scripts can retain the same user ID and null parent ID as direct service calls.
- [x] Correct the design contract to authenticated administrator context, not direct-service-UI-only; context-free and non-admin calls must be rejected.
- [ ] Test direct calls, frontend-started scripts, manual and triggered automations, and context-free calls across both supported Core versions.
- [ ] Re-run exact-head CI for the latest PR #7 documentation revision.

## Cross-version authorization and mocked upload test review — 2026-12-28
- [x] Recheck Core `Context`, frontend connection context, frontend script execution, script child-service propagation, and admin service wrapper against HA 2026.11.0 and 2026.12.4.
- [x] Confirm admin wrapper validates known/admin user only when `context.user_id` is present; explicit missing-user rejection belongs in the upload handler.
- [x] Reject `parent_id` as a direct-UI-only discriminator; authenticated frontend-started scripts preserve the user context.
- [x] Add explicit authorization test cases for administrator, non-admin, missing user, unknown user, frontend-started script, and trigger-originated automation.
- [x] Add mocked Contents API acceptance matrix covering 201, unexpected 200, 409/422, 5xx, timeout, verification GET, exact bytes, and no second PUT.
- [ ] Implement and pass the authorization tests on both supported Core versions after the design is approved.
- [ ] Implement and pass the mocked Contents API tests after the design is approved.
- [ ] Verify destination selector labels and report editor usability in the actual mobile HA UI.
- [ ] Obtain exact-head CI for the current PR #7 head before considering this documentation revision validated.

## Documentation consistency correction
- [x] Reconcile introductory access statement and test-plan language with the confirmed cross-version behavior: explicit non-empty user ID plus admin helper; no direct-UI-only claim.

## Selected destination validation review
- [x] Specify server-side config-entry lookup and fail-closed checks for existence, integration domain, and usable state.
- [x] Specify revalidation of stored owner/repository/token/branch/report-directory values before network access.
- [x] Add tests for unknown/foreign/unloaded entry IDs, malformed persisted settings, multiple destinations, payload destination injection, and duplicate repository setup.
- [ ] Implement and pass destination/config-entry tests after design approval.

## PR #7 current documentation head — exact-head CI closure (2026-12-28)
- [x] Confirm PR #7 remains open, draft, and unmerged at head `1a2a9ea2cb943138531bd1f1a73f2716006ad3a0`.
- [x] Pass Home Assistant validation on that exact head in run `52394226525` (job `162066208792`).
- [x] Pass the full Python test suite on HA Core 2026.11.0 (job `162066208878`) and 2026.12.4 (job `162066208516`) in the same run.
- [x] Record HACS validation as skipped because the repository is private (job `162066210900`); it is not a pass.
- [x] Reconcile README and CURRENT_STATUS with the exact-head CI result and current PR #7 head.
- [ ] Verify multi-destination selector labels and JSON-object editor/paste behavior in the actual mobile Home Assistant UI.
- [ ] After design approval, implement and test authenticated-context enforcement, selected config-entry validation, and the mocked Contents API response/timeout matrix on both supported Core versions.
- [ ] Obtain separate explicit approval before uploader implementation or any live GitHub write.


## PR #7 design clarification and exact-head CI closure — 2026-12-28
- [x] Complete exact-head CI run `52400504388` on `7158db5b67254fd4252f59fa905f0c2069366242`: HA validation and both supported Core Python test legs passed; HACS skipped because the repository is private.
- [x] Resolve initial success-response scope: omit browser URL; return only destination, branch, path, report ID, content SHA, and commit SHA when available.
- [x] Clarify that the 256 KiB bound is applied to canonical UTF-8 serialization of the parsed JSON-native service object before network access; do not claim raw input rejection before Home Assistant parsing.
- [ ] Verify destination selector labels and JSON-object editor/paste behavior in the actual mobile Home Assistant UI.
- [ ] Review and approve design before uploader implementation.
- [ ] After design approval, implement authorization/context, destination revalidation, and mocked Contents API tests across both supported Core versions.
- [ ] Obtain separate explicit approval before any real GitHub write.


## PR #7 final documentation revision — exact-head CI closure (2026-12-28)
- [x] Pass Home Assistant validation in exact-head run `52400837276` on `c76a4b0fd68a9446f01f18f6768a3f63005aaeef`.
- [x] Pass Python tests on HA Core 2026.11.0 and 2026.12.4 in the same run.
- [x] Record HACS as skipped because the repository is private; do not report it as passed.
- [x] Update PR #7 description with the exact-head CI result and preserve its design-only/open/draft/unmerged state.
- [x] Reconcile README and CURRENT_STATUS with the current PR #7 head and exact-head CI result.
- [ ] Verify multi-destination selector labels and JSON-object editor/paste behavior in the actual mobile Home Assistant UI.
- [ ] Obtain design approval before uploader implementation.
- [ ] After design approval, implement and test authenticated-context enforcement, selected config-entry validation, and mocked Contents API behavior on both supported Core versions.
- [ ] Obtain separate explicit approval before any real GitHub report write.


## PR #7 documentation reconciliation follow-up — 2026-12-28
- [x] Record exact-head CI run `52400837276` passed on documentation head `c76a4b0fd68a9446f01f18f6768a3f63005aaeef` (HA validation and both Python matrix legs passed; HACS skipped because private).
- [x] Reconcile README, CURRENT_STATUS, and PR description with the completed validation result.
- [ ] Obtain exact-head CI for the subsequent documentation-only branch head `d215d62a63bc2a7b6ca5fd555ae1768279804137`.


## Manual GitHub report upload implementation — 2026-12-28
- [x] Obtain explicit approval to implement the separate uploader on PR #7.
- [x] Keep `github_reporter.generate_report` local-only and independent from GitHub delivery.
- [x] Implement `github_reporter.upload_report` with a selected config-entry selector and JSON-native report object.
- [x] Require authenticated user context plus Home Assistant administrator authorization.
- [x] Re-resolve the selected config entry and validate loaded state, integration domain, owner, repository, token, branch, and report directory.
- [x] Validate and serialize the supplied report using the shared schema-v1 validator before any network request.
- [x] Add a single create-only Contents API PUT, fixed API host, shared aiohttp session, bounded timeout, and no `sha` field.
- [x] Add a maximum of one verification GET for ambiguous results and exact-byte comparison; no automatic retry.
- [x] Add service YAML and implementation documentation.
- [x] Add mocked transport tests for create success, exact-byte idempotency, conflicting bytes, unexpected 200, timeout, 5xx, 404 verification, 422 verification, invalid report, invalid destination, unloaded entry, and missing user context.
- [x] Add authenticated administrator success and non-admin rejection tests for the upload action.
- [x] Expand destination tests to cover malformed owner, repository, token, branch, and report-directory settings.
- [x] Add a wrong-integration config-entry rejection test.
- [x] Pass exact-head CI on documentation-inclusive head `e4677b38b860294365ab2b96f84679c3f11f7884`, run `52402924667`: both HA Core test legs and Home Assistant validation passed; HACS was skipped because the repository is private.
- [x] Harden malformed 201 response handling and disable HTTP redirects for the create and verification requests.
- [x] Add malformed-201 response verification regression test.
- [x] Pass exact-head CI for the transport-hardening commit and regression test: run `52403756343` on corrected head `12c0768d2a7ce7ea0418adf853a3ea9118058b26` passed HA validation and both Python test legs; HACS skipped because private.
- [ ] Perform mobile service-editor validation after CI, without invoking a real upload.
- [ ] Obtain separate explicit approval before any real GitHub report write. No real upload has occurred.

- [x] Correct initial validation findings before the passing run: fix escaped service constant/translation JSON and construct `Unauthorized` with the Home Assistant `Context` argument.

## Transport hardening follow-up — 2026-12-28
- [x] Treat unreadable/malformed JSON from a possible `201 Created` response as ambiguous and perform at most one exact-byte verification GET.
- [x] Disable HTTP redirects on the PUT and verification GET to keep request behavior pinned to the fixed API host.
- [x] Add a mocked regression test asserting malformed `201` response is verified once and neither request follows redirects.
- [x] Pass exact-head CI on corrected branch head `12c0768d2a7ce7ea0418adf853a3ea9118058b26`, run `52403756343`: HA validation and both Core test legs passed; HACS skipped because private.
- [ ] Validate mobile service-editor selector labels and JSON-object paste behavior after CI passes.


## PR #7 malformed-201 regression fixture correction — 2026-12-28
- [x] Inspect completed exact-head CI run `52403437030` on `4b7b578912354f642f93b9a5c3fe41ca335fcabd`.
- [x] Confirm Home Assistant validation passed and both Core 2026.11.0 / 2026.12.4 test legs failed only at test fixture construction: `_MalformedJsonResponse()` omitted required `status`; each leg otherwise reported 112 passed, 1 failed.
- [x] Correct the malformed-response fixture to instantiate `_MalformedJsonResponse(201)`.
- [x] Reconcile manual upload documentation, README, current status, and checklist with the failure and correction.
- [x] Pass new exact-head CI for the corrected fixture: run `52403756343` passed on head `12c0768d2a7ce7ea0418adf853a3ea9118058b26`.
- [ ] After CI passes, proceed to user-side mobile HA service-editor validation without invoking upload.
- [ ] Real GitHub report upload remains a separate explicit approval gate.


## PR #7 corrected transport hardening CI result — 2026-12-28
- [x] Verify exact-head run [52403756343](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52403756343) for corrected head `12c0768d2a7ce7ea0418adf853a3ea9118058b26`.
- [x] Home Assistant validation passed.
- [x] Python tests passed on HA Core 2026.11.0 and 2026.12.4.
- [x] HACS skipped because the repository is private (not counted as passed).
- [ ] Perform user-side mobile service-editor validation of destination labels and JSON object paste/edit behavior; do not invoke upload.
- [ ] Obtain separate explicit approval before any real GitHub report write.


## Marketplace installation readiness — 2026-12-28
- [x] Confirm root `README.md`, `hacs.json`, and `info.md` exist on PR #7's feature branch.
- [x] Confirm exactly one integration directory exists under `custom_components/` and its manifest contains required identity/version metadata.
- [x] Confirm PR #7 exact-head CI run `52412006324` passed Home Assistant validation and both Python matrix legs.
- [x] Document Marketplace Add from link requirements separately from general catalog inclusion in `docs/MARKETPLACE_READINESS.md`.
- [ ] Prepare approved Home Assistant brand icon and complete brand registration/validation.
- [ ] Set an accurate GitHub repository description and relevant topics after approval.
- [x] Repository visibility is public (verified 2026-12-28).
- [ ] Obtain explicit approval before integrating the reviewed implementation into the default `main` branch; keep PRs #1–#7 open/draft/unmerged until then.
- [ ] Run HACS Action on a public candidate; resolve all findings without ignored checks.
- [ ] Confirm the complete integration tree is available from the default branch and rerun hassfest plus the supported Python matrix there.
- [ ] Add the repository through Home Assistant Marketplace → Add from link and install only after the above gates pass.
- [ ] Only after installation, perform mobile Actions-editor validation without executing the upload service.
- [ ] Treat a full GitHub release and `hacs/default` catalog submission as a separate optional milestone requiring explicit approval.


## PR #7 Marketplace-readiness documentation — exact-head CI closure (2026-12-28)
- [x] Complete Marketplace readiness documentation for Add from link versus general catalog inclusion.
- [x] Pass exact-head CI run [52412006324](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52412006324) on head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`.
- [x] Home Assistant validation passed.
- [x] Python tests passed on HA Core 2026.11.0 and 2026.12.4.
- [x] HACS validation was skipped because the repository is private; it is not counted as passed.
- [ ] Prepare an approved Home Assistant brand asset and validate its registration requirements.
- [x] Repository visibility is public (verified 2026-12-28).
- [ ] Obtain explicit approval before changing repository description/topics or default-branch content.
- [ ] Do not request mobile Actions-editor validation until Marketplace installation is available.
- [ ] Keep PRs #1–#7 open, draft, and unmerged; no HA installation or real GitHub upload without separate approval.


## Post-CI documentation reconciliation — 2026-12-28
- [x] Record exact-head CI run `52412006324` passed on validated head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`: HA validation and both supported Core test legs passed; HACS skipped because private.
- [x] Reconcile README, CURRENT_STATUS, and TASK_CHECKLIST with that result and Marketplace blockers.
- [x] Verify PR #7 remains open, draft, and unmerged; verify PRs #1–#7 remain open, draft, and unmerged.
- [ ] Obtain a workflow run for current documentation-only PR #7 head `c5a914b165661f48cd6fbd17ab0f6ed57e615a30` before describing that exact head as CI-passed.


## Custom integration branding requirements — 2026-12-28
- [x] Verify current Home Assistant guidance: since Core 2026.3, custom integrations ship brand images locally in `custom_components/<domain>/brand/`; a separate Brands repository PR is not the normal route.
- [x] Verify Marketplace catalog brand preview uses assets from the latest release of catalog integrations; this is distinct from installing a custom repository by link.
- [ ] Create and review original transparent, trimmed PNG brand assets: `icon.png` 256×256 and `icon@2x.png` 512×512; optional logo and dark-mode variants.
- [ ] Add assets to `custom_components/github_reporter/brand/` only after approval; do not use Home Assistant's logo or branded imagery.


## PR #7 exact-head CI — 2026-12-28
- [x] Verify latest PR #7 head `e435449e9eb936534d92ed1c42a7c51393e8d350` completed workflow run [52414075838](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52414075838).
- [x] Home Assistant validation passed.
- [x] Python tests passed on HA Core 2026.11.0 and 2026.12.4.
- [x] Record HACS validation as skipped (private repository), not passed.
- [x] Recheck PRs #1–#7: all remain open, draft, and unmerged.
- [ ] Continue Marketplace distribution preparation; no public visibility, default-branch changes, merges, or releases without explicit approval.


## PR #7 exact-head CI closure — 2026-12-28 (latest)
- [x] Verify current PR #7 head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3` against workflow run [52416191683](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416191683).
- [x] Home Assistant validation passed.
- [x] Python tests passed on HA Core 2026.11.0 and 2026.12.4.
- [x] HACS validation was skipped because the repository is private; do not count it as passed.
- [x] Recheck PRs #1–#7: all remain open, draft, and unmerged.
- [ ] Continue Marketplace preparation without changing repository visibility, default-branch content, release state, or PR merge state absent explicit approval.
- [ ] Do not request mobile Actions-editor validation until Marketplace installation is available.


## Documentation-only head after exact-head CI — 2026-12-28
- [x] Reconcile README, CURRENT_STATUS, and TASK_CHECKLIST with exact-head run `52416191683` on validated head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3`.
- [x] Preserve the distinction between the validated head and later documentation-only commits.
- [ ] Obtain a workflow run for current documentation-only head after the documentation reconciliation commits before describing that head as exact-head CI-passed.


## Marketplace/HACS checkpoint — 2026-12-29

- [x] Re-run HACS validation after repository description, topics, and local brand assets were applied.
- [x] Confirm description, topics, and local brand checks now pass in HACS run 52423479153.
- [x] Isolate the sole HACS failure: GitHub license recognition remains unavailable because the default branch does not contain the root MIT LICENSE file.
- [x] Reconcile `docs/MARKETPLACE_READINESS.md` and `CURRENT_STATUS.md` with the fresh result.
- [ ] Obtain explicit approval for any default-branch/stack integration needed to make GitHub recognize the license and enable Marketplace installation.
- [ ] Obtain a successful exact-head workflow run for the latest documentation head; the code test legs and Home Assistant validation passed on the preceding head `72e58a304603fd64bdc94d25be1374cb34a3b6f4`, run 52423479153, but HACS failed on license recognition.


## User-confirmed Home Assistant runtime validation — 2026-12-29
- [x] User confirmed Marketplace installation and successful integration configuration.
- [x] User confirmed destination options: private repository `kraroed/home-assistant-reports`, branch `main`, report directory `home-assistant-reports`.
- [x] User successfully invoked `github_reporter.generate_report`; HA Core 2026.12.3, integration 0.1.0, schema v1, `core_metadata` collected, no omissions.
- [x] User confirmed `github_reporter.upload_report` appears in the mobile Actions editor with destination config-entry selector and JSON report input.
- [ ] Do not invoke upload unless the user separately and explicitly authorizes a real report publication.
- [ ] If upload is later approved, first review the exact report contents and destination; the first live upload is the only evidence of fine-grained token Contents: write scope. No token or report content should be pasted into chat unnecessarily.
- [x] Reconcile current GitHub state: main head `4c4665aa59e3a6da7bb77cf3b80daee967198406`; PRs #1–#7 merged; exact-head CI run `52443610515` passed all four jobs.


## Verified end-to-end Home Assistant upload — 2026-12-29
- [x] Confirm Marketplace installation and configured private destination from user-reported live HA state.
- [x] Confirm user-generated schema-v1 report `108cc0dd-5e00-4120-92c1-3100c979bab4`: HA Core 2026.12.3, reporter 0.1.0, only `core_metadata` collected, no omissions.
- [x] Obtain explicit approval for exactly one real upload; user executed `github_reporter.upload_report`.
- [x] Confirm upload target `kraroed/home-assistant-reports` / `main` and exact dated report path.
- [x] Independently fetch the published GitHub file and verify exact blob SHA `ffecfecadcb432561ad5202536309c80a4b7f32c` and content.
- [x] Independently verify commit `80f64635bf5b990d808f58e31d6579cb74504b53` and its file-addition diff.
- [x] Record that successful publication validates actual token Contents write access for this destination.
- [x] Preserve scope limitation: this is an end-to-end pipeline proof, not broad diagnostics; schema v1 still collects only Core metadata.
- [x] Mark the one-time upload authorization as consumed; require fresh explicit approval before any subsequent upload, retry, test write, or publication.
- [x] Verify reporter `main` head `b2422260d2e1e144bbcf08ea3f0e48cac7327ba3` and exact-head CI run [52444121666](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52444121666): all four jobs passed (HA validation, Core 2026.11.0 tests, Core 2026.12.4 tests, HACS).
- [ ] Expand report sources only through separately designed, privacy-reviewed, schema-versioned work; do not infer broader collection from this milestone.
