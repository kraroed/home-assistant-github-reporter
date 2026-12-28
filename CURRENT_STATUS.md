# Current project status

**Last reconciled:** 2026-12-28. Recheck live GitHub before relying on this snapshot.

## Repository
- Repository: https://github.com/kraroed/home-assistant-github-reporter
- Visibility: private; default branch: main.
- Handbook PR #1: https://github.com/kraroed/home-assistant-github-reporter/pull/1 — open, draft, unmerged.
- Integration foundation PR #2: https://github.com/kraroed/home-assistant-github-reporter/pull/2 — open, draft, unmerged; `feature/integration-foundation` stacked on `docs/project-handbook`.
- Report contract documentation branch: `docs/report-schema-v1`, based on the exact PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b`.
- No release or live HA installation has been performed.

## Current milestone
Phase 3 — versioned report contract, strict validator/serializer, and typed Core metadata builder/adapter implemented. PR #5 exact-head run `52386272374` on `6c5481e4748d81c68aff887ebf827a0f77e86a42` passed Python tests and Home Assistant validation; HACS was skipped because the repository is private. Explicit local report generation is designed in `docs/MANUAL_REPORT_GENERATION.md` but not implemented.

### Foundation implemented in `feature/integration-foundation`
- Custom integration domain `github_reporter` with manifest and config flow enabled.
- User-initiated setup form for GitHub owner, private repository, and fine-grained token.
- Password-masked token input.
- Read-only GitHub repository metadata validation using Home Assistant's shared aiohttp session.
- Requires the configured repository to be private and API-reported account-level `permissions.push` to be true. This does not prove the token itself has Contents: write; the first actual upload must verify token scope.
- Config-entry data stores owner, repository, and token; options store branch and dedicated report directory.
- Branch and report-directory path validation.
- Integration setup/unload return the required boolean and make no outbound requests.
- HACS metadata and CI workflow for tests, hassfest, and HACS validation.
- Automated tests for API validation, unsafe paths, config flow, options flow, and startup network isolation.

### Report contract documented on `docs/report-schema-v1`
- JSON Schema draft 2020-12 document for report schema version 1.
- Fixed schema identifier and explicit top-level allowlist.
- Minimal Core/reporter version metadata, random report identifier, UTC timestamp, source coverage, and bounded omission counters.
- Closed objects (`additionalProperties: false`), controlled source/reason enums, field bounds, and 256 KiB serialized UTF-8 payload ceiling.
- No free-text fields, raw HA objects, entity/device identifiers, user labels, addresses, coordinates, configuration, logs, or arbitrary attributes.
- Unknown fields and invalid values are rejected; they are not silently copied or coerced.
- Isolated runtime validator and deterministic JSON serializer are implemented in PR #4; independent Draft 2020-12 schema validation is included in test dependencies. No collector or upload path is connected.

## Explicitly not implemented
- No broad Home Assistant data collection; only the explicitly allowlisted Core/integration version metadata report can currently be constructed through an isolated adapter.
- No user-facing manual report-generation service. A local-only service-response design is documented, pending minimum HA version and API/authorization decisions.
- No general report collector/provider framework or GitHub Contents write client. The isolated Core metadata adapter is implemented; schema v1 remains metadata-only and has no text-bearing fields or report text-redaction implementation.
- No upload service, schedule, retries, upload history, entities, or dashboard.
- No token reauthentication flow yet; add when runtime GitHub operations are implemented.
- No public-repository support.
- No minimum supported Home Assistant version has been declared.
- No live Home Assistant installation or runtime validation.

## Evidence categories
- **Specified:** behavior documented.
- **Implemented:** code exists in a named commit.
- **Automated-tested:** tests cover behavior.
- **CI-passed:** exact commit passed named CI jobs.
- **Installed:** user installed an identified version/commit.
- **Live-confirmed:** user verified behavior in their Home Assistant instance.

### Exact-head CI evidence
PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` passed workflow run `52381703725`:
- Python tests job `162023633700`: passed, including compile and pytest steps.
- Home Assistant validation job `162023634106`: passed.
- HACS validation job `162023635977`: skipped because the repository is private and the upstream HACS validator rejects private repositories. This is not a HACS pass.
- Overall workflow conclusion: success.

Earlier exact-head run `52381459661` also passed 24 Python tests and hassfest on `dcef13938bbfd2f62906b2823fbc5f575f263126`. CI used Python 3.14.11 and the test plugin resolved Home Assistant 2026.10.4; compatibility with the user's Home Assistant 2026.12.0 instance remains unverified.

## Current decisions
- Home Assistant-only product boundary; RustGIS and unrelated projects are out of scope.
- One config entry per private GitHub repository destination.
- Fine-grained PAT restricted to selected repository, Contents: write.
- Token stored in config-entry data; optional destination preferences in options.
- Manual reporting first; no upload until a future explicit user action.
- Setup validates GitHub repository metadata only; startup does not contact GitHub.
- Version 1 report is JSON-only and intentionally contains only minimal system metadata and bounded coverage/omission metadata.
- Schema v1 rejects unknown fields; no arbitrary extension maps or free text.
- No automatic HA repairs/control or arbitrary GitHub issue/PR/code/release operations.

## Open decisions
- Minimum supported HA Core and Python versions.
- First source additions after Core metadata and their individual privacy contracts.
- Whether Markdown is justified after the JSON contract is proven.
- Redaction behavior for any future text-bearing source, payload/history retention, and idempotency.
- GitHub Contents API write behavior and conflict/rate-limit policy.
- HACS brand submission and public Marketplace eligibility.

## Validation status
- PRs #1–#5: open, draft, unmerged. PR #5 is the current implementation tip.
- HACS validation: skipped, not passed.
- Report schema: documented; runtime validator/serializer and independent schema tests are implemented on PR #4. PR #4 exact-head run `52384461440` passed Python tests and Home Assistant validation; HACS was skipped because the repository is private.
- PR #5 exact-head run `52385808696` (#51) on `3aea05cdcc3e1e72e975e6e723883821a0e6ea06`: Python tests job `162037589443` passed; Home Assistant validation job `162037589949` passed; HACS job `162037592007` skipped because the repository is private. Overall workflow conclusion: success.
- Live Home Assistant installation/configuration/runtime validation: not performed.


## Latest continuation — 2026-12-28

### PR #3 schema contract validation
- PR #3: https://github.com/kraroed/home-assistant-github-reporter/pull/3 — open, draft, unmerged.
- Head: `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e`.
- CI run `52382455049`: overall success on that exact head.
- Python tests job `162026183785`: passed.
- Home Assistant validation job `162026184196`: passed.
- HACS job `162026186757`: skipped because the repository is private; not a pass.

### PR #4 validator implementation
- PR #4: https://github.com/kraroed/home-assistant-github-reporter/pull/4 — open, draft, unmerged; stacked on PR #3.
- Branch: `feature/report-v1-validator`.
- Latest recorded head before current CI: `677fc77a0df81de7d531e2492c140e37ad9ea58e`.
- Added pure standard-library report schema v1 validation and deterministic serialization in `custom_components/github_reporter/report.py`.
- Added focused validator/privacy tests in `tests/test_report.py`.
- The validator has no HA object access, network calls, collector, or uploader. It is not wired into integration setup.
- PR #4 CI runs were pending at the time of this status update; the earlier run for head `c3c54ee5e7ac1c14d88d288d2fa27d231c650241` is not evidence for the latest head.
- HACS is expected to be skipped while private; record its actual job state after CI completes.

### Implementation behavior
- Exact-key allowlists at every object level; unknown keys rejected.
- Fixed schema ID/version; canonical UUIDv4 report ID.
- RFC 3339 UTC timestamp shape plus actual calendar parsing.
- Bounded ASCII version strings, fixed source/status/reason enums, unique source IDs and omission pairs, strict integer omission counts.
- JSON parser rejects duplicate object keys.
- Deterministic compact UTF-8 JSON with sorted keys and non-finite values disabled.
- Final encoded byte ceiling enforced at 262,144 bytes.
- Tests cover valid statuses/reasons, unknown fields, malformed IDs/timestamps, duplicates, counts, duplicate JSON keys, deterministic output, and payload boundary.

The report collector, Core metadata provider, Home Assistant service, GitHub write client, and upload flow remain unimplemented. No live Home Assistant validation has occurred.


## Latest continuation — 2026-12-28 (PR #4 CI and schema parity)

### Exact-head CI
- PR #4 workflow run `52383205414` completed with overall conclusion `success`.
- Python tests job `162028756655`: passed, including compile and pytest steps.
- Home Assistant validation job `162028756051`: passed.
- HACS validation job `162028759253`: skipped because the repository is private; this is not a pass.
- The run was requested for previously recorded PR #4 head `dad55f30539d1cc44313b11bb435b8df71d03bb4`. The next parity-fix commit must receive its own exact-head CI run.

### Schema/runtime parity findings
- Runtime timestamp validation previously accepted fractional-second strings longer than the JSON Schema's `maxLength: 40`; runtime validation now enforces the same 40-character maximum.
- The JSON Schema's `schema_version` previously used only `const: 1`, which can admit the numerically equivalent JSON number `1.0` under JSON Schema number equality. It now explicitly requires `type: integer` as well.
- Added a test-only `jsonschema` dependency and independent Draft 2020-12 schema checks. No runtime dependency was added.
- Added tests for schema meta-validation, format checking, valid report acceptance, float schema-version rejection, and overlong timestamp rejection.
- The report builder/provider remains the next implementation milestone and is still not present. No collection or upload path has been wired into setup or startup.


## Latest continuation — 2026-12-28 (PR #4 schema-validator test correction)

### Exact-head run 52384057375
- Workflow run `52384057375` tested PR #4 head `ed4f53379caa60e1e35f57d1d133a745c6593e87`.
- Home Assistant validation job `162031655068`: passed.
- Python tests job `162031655403`: failed, 71 passed and 1 failed.
- HACS validation: skipped because the repository is private.
- Failure: the new test incorrectly expected JSON Schema Draft 2020-12 `type: integer` to reject numeric `1.0`. JSON Schema defines integer mathematically, so a number with zero fractional part is valid as an integer. This was an incorrect test assumption, not a schema implementation failure.
- Corrected the runtime validator to accept numeric 1 / 1.0 while continuing to reject booleans, unsupported values, and non-integral numbers. Updated tests to prove both runtime and schema agree; schema still requires integer type and const 1.
- Updated schema documentation and testing guide to describe the precise JSON Schema semantics.
- New correction commits require their own exact-head CI. No report builder or upload functionality has been added.


### Latest PR #4 validation correction — 2026-12-28
- Run `52384057375` tested head `ed4f53379caa60e1e35f57d1d133a745c6593e87`: Home Assistant validation passed; Python tests failed with 71 passed / 1 failed; HACS skipped (private repository).
- The failure was a test expectation error: Draft 2020-12 JSON Schema treats mathematically integral numeric `1.0` as an integer. Runtime validator and tests have been aligned to accept numeric 1 / 1.0 while rejecting booleans and non-integral values.
- Corrective commits were applied sequentially to PR #4, ending at `677fc77a0df81de7d531e2492c140e37ad9ea58e`.
- New exact-head workflow run `52384348811` is queued. Python tests and Home Assistant validation are queued; HACS is skipped because the repository is private. Do not treat the new head as CI-passed until completion.
- No Core metadata builder, collection, GitHub write client, or upload behavior has been implemented. No live HA validation has occurred.


## Latest continuation — 2026-12-28 (typed Core metadata report builder)

### PR #4 exact-head CI closure
- PR #4 head: `8b5cad2dc04df078960a9085b57f56fdcf3c74f3`.
- Exact-head workflow run `52384461440` (#47): overall success.
- Python tests job `162033070286`: passed, including compile and pytest.
- Home Assistant validation job `162033070937`: passed.
- HACS validation job `162033072580`: skipped because the repository is private; not a pass.

### PR #5 implementation
- Branch: `feature/core-metadata-report-builder`, created from PR #4 head `8b5cad2dc04df078960a9085b57f56fdcf3c74f3`.
- Added `custom_components/github_reporter/report_builder.py` with a typed, pure `build_core_metadata_report` factory.
- The factory accepts only explicit Core/integration version strings and optional deterministic test inputs for timestamp/UUID. It constructs the fixed schema-v1 field allowlist, normalizes timezone-aware timestamps to UTC, generates a fresh UUIDv4 by default, and validates the result before returning it.
- Added `tests/test_report_builder.py` for exact allowlist output, UTC normalization, naive timestamp rejection, non-v4 ID rejection, invalid version rejection, and fresh UUIDv4 generation.
- No Home Assistant object access, config-entry access, network call, integration setup wiring, collection scheduling, or upload path was added.
- The factory is a construction boundary, not yet a live Home Assistant Core-version reader. A later adapter must obtain version strings from supported HA/integration metadata APIs and pass only those scalar values.
- PR #5 exact-head CI and full suite are pending. No live HA validation or upload has occurred.


### Runtime Core metadata adapter follow-up — 2026-12-28
- Added `custom_components/github_reporter/metadata.py` with `async_build_core_metadata_report(hass)`.
- The adapter reads Core version from `homeassistant.const.__version__` and obtains this integration's manifest-backed version through Home Assistant's `async_get_integration(hass, DOMAIN)` loader API.
- It passes only the two scalar version strings to the existing typed report factory; it does not forward a Home Assistant object or arbitrary metadata mapping into the report.
- Added `tests/test_metadata.py` covering version sourcing, exact output allowlist, missing manifest version rejection, and propagation of loader failures.
- The adapter is not imported or called by `async_setup_entry`; it performs no network I/O, config-entry reads, scheduling, or upload.
- Exact-head CI for the adapter commit and documentation updates is pending. No live HA runtime validation has occurred.


## Latest continuation — 2026-12-28 (PR #5 exact-head CI closure)

- PR #5 remains open, draft, and unmerged; branch `feature/core-metadata-report-builder`.
- Exact head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` passed workflow run `52385808696` (#51).
- Python tests job `162037589443`: passed, including compilation and pytest.
- Home Assistant validation job `162037589949`: passed.
- HACS validation job `162037592007`: skipped because the repository is private; this is not a pass.
- The typed pure factory and narrow runtime adapter are implemented and covered by automated tests. The adapter reads only Core version and this integration's manifest-backed version, then passes those scalar values to the fixed schema-v1 builder.
- The adapter remains disconnected from `async_setup_entry`, startup, config-entry reads, scheduling, network access, and GitHub writes. No report upload or live HA validation has occurred.
- Next milestone: design and review an explicitly invoked, local report-generation workflow before implementing any GitHub write path. Keep report generation and upload separate; no startup or automatic collection.


## Documentation follow-up CI gate
The implementation head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` passed run `52385808696` (Python tests and Home Assistant validation passed; HACS skipped because the repository is private). Subsequent documentation reconciliation commits have advanced PR #5 to `6fcb700e476029faba4ce84317b0d3f7697c4f70` and will require a fresh exact-head CI result before the current PR head is considered validated. No live HA runtime validation or upload has occurred.


## Current documentation/design head — CI gate
PR #5 advanced after the successful run `52386272374` to head `903b24489bebb87d7ee56a82e698eba0998c4a14`. This head adds the proposed manual local report-generation design and reconciles the supporting documentation/checklist. The previous run does not validate this newer head. Obtain a new exact-head Python test and Home Assistant validation result before treating the branch tip as CI-passed. No service implementation, live HA validation, or upload has occurred.
