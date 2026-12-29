Historical design-only and pre-implementation checkboxes below are retained as chronological records. The final implementation and cap-acceptance sections at the end supersede earlier pending items.

## Schema v2 design baseline — 2026-12-29 (refreshed after exact-head CI)
- [x] Refresh live `main` head `f1950da76c4594c7cc05e88c6a55a72046c85a50`.
- [x] Exact-head CI run [52447147709](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447147709) passed all four jobs: HACS, Home Assistant validation, HA Core 2026.11.0 tests, and HA Core 2026.12.4 tests.
- [x] Consolidate normative design in `docs/REPORT_SCHEMA_V2_DESIGN.md` and add proposed structural artifact `docs/schemas/report-v2.schema.json`.
- [x] Select v2 for all newly generated reports, including opt-out reports with `entity_health_summary: disabled`.
- [x] Specify exact `(schema_id, schema_version)` dispatch and preserve v1 validation/serialization and `/v1/` upload paths.
- [x] Specify strict per-report opt-in default false, conditional payload/omission rules, arithmetic invariant, aggregate-only collection, and fail-closed behavior.
- [x] Parse proposed v2 schema JSON; this does not establish JSON Schema meta-validation or instance behavior because the current test suite does not load it.
- [ ] Add Draft 2020-12 meta-validation (`Draft202012Validator.check_schema`) and positive/negative instance tests with `FormatChecker` for v2.
- [ ] Ensure JSON Schema date-time format validation is actually installed and active (test dependency extra or explicit RFC 3339 validator); prove impossible calendar dates are rejected rather than silently skipping optional format checks.
- [ ] Define and test schema/runtime numeric parity for schema version, entity counts, and omission count (including integral floats accepted structurally but rejected at runtime), strict boolean rejection, count arithmetic, and omission reason/status consistency.
- [ ] Benchmark 20,000-state cap on both supported HA Core versions; retain provisional status until measured.
- [ ] Follow the reproducible benchmark protocol in `docs/REPORT_SCHEMA_V2_DESIGN.md`: same runner/Python where possible, real state-machine fixtures, separate preflight/enumeration/aggregation timings, at least ten measured repetitions after warm-up, and recorded environment/raw results.
- [ ] Add the concrete positive/negative structural v2 instance vectors in `docs/TESTING.md`; keep schema-only assertions separate from runtime arithmetic and typed failure-cause assertions.
- [ ] Review/sign off the consolidated design before implementation.
- [ ] Implement v2 validator/serializer dispatch and maintain byte/behavior-compatible v1 regression tests.
- [ ] Implement v2 report builder/service option and aggregate collector with privacy/resource adversarial tests.
- [ ] Implement validated fixed version-to-path mapping; verify v1 `/v1/` and v2 `/v2/` paths with zero-network invalid-input tests.
- [ ] Run full tests on HA Core 2026.11.0 and 2026.12.4, hassfest, HACS, and exact-head CI.
- [ ] Obtain separate approval before live HA collection/runtime changes and any additional report upload.


## Latest documentation-head CI checkpoint — 2026-12-29
- [x] Refresh latest `main` head `dfe3d63d3b7a61b9e2bcee85694f91ca06db4e1d`.
- [x] Exact-head CI run [52448870674](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448870674) passed all four jobs: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- [ ] Continue v2 design-only validation gates; current CI does not load or behaviorally validate the proposed v2 schema artifact.


## Latest refreshed exact-head CI checkpoint — 2026-12-29
- [x] Refresh live `main` head `5a116e25cbaf35b561e1c8529bd0fa840c108a27`.
- [x] Exact-head push CI run [52448974145](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448974145) passed all four jobs: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- [x] Rechecked preceding exact-head run [52448870674](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448870674); all four jobs passed.
- [ ] Continue schema-v2 design-only gates. Passing repository CI does not validate the proposed v2 schema artifact or its runtime invariants.

## Documentation consistency review — 2026-12-29
- [x] Correct `docs/TESTING.md` so the v1 schema section accurately states that the runtime validator/serializer and v1 schema tests are implemented; distinguish those completed v1 tests from the unvalidated v2 artifact.
- [ ] Verify exact-head CI for the resulting documentation commits; the current workflow still does not execute v2 schema tests.


## CI completion reconciliation — 2026-12-29
- [x] Exact-head run [52449172283](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449172283) completed successfully on `95453e09a1da8ba3ad24cbb8b124505654020615`; all four jobs passed.
- [x] Exact-head run [52449239496](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449239496) completed successfully on `f5ebd22ec7d869eac33dd7e2c2cb597b044fb67c`; all four jobs passed.
- [x] `CURRENT_STATUS.md` reconciled to reflect these completed outcomes; its follow-up commit requires separate exact-head CI verification.

## Typed collector outcome review — 2026-12-29
- [x] Clarify in `docs/REPORT_SCHEMA_V2_DESIGN.md` that the collector exposes a closed typed outcome (aggregate success, `record_limit`, or `source_error`) and that the builder maps the failure variant directly rather than inferring from exception text or partial counts.
- [ ] Test builder preservation of each typed collector failure outcome and reject report-level status/omission contradictions independently in the runtime validator.


## Exact-head CI reconciliation — 2026-12-29
- [x] Exact-head run [52449482124](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449482124) passed all four jobs on `a83cc2442081a1523a4660bd0edac1cee1a41335`.
- [x] Exact-head run [52449548900](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449548900) passed all four jobs on `449d6cef88a6731883f795bacda307395adba1e1`.
- [ ] Continue v2 design-only validation; current CI does not execute proposed v2 schema artifact tests.


## CI and dependency audit checkpoint — 2026-12-29
- [x] Exact-head run [52449769456](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449769456) passed all four jobs on `502b7b7a9c255c87285d2ec0457824dcd91ab298`.
- [ ] Latest main run [52449773429](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449773429) remains in progress; HA Core 2026.11.0 test job is the only unfinished job at the latest check.
- [x] Confirmed `requirements_test.txt` still lacks the optional RFC 3339 date-time format-validator dependency; add it only after design sign-off/implementation gate.
- [x] Manually reviewed the schema's conditional payload branches; runtime arithmetic and typed failure-cause validation remain separate required tests. No executable schema tests were run.


## Latest validation review — 2026-12-29
- [x] Documented preferred test-only dependency `jsonschema[format]>=4.23,<5`, active `date-time` checker assertion, and impossible-calendar-date negative control in `docs/TESTING.md`.
- [ ] Exact-head run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473` had both HA validation jobs passed; Python test jobs for 2026.11.0 and 2026.12.4 were still running at latest check.
- [ ] Verify exact-head CI for the subsequent documentation commit; v2 schema/runtime tests and benchmarks remain unperformed.


## RFC 3339 gate and exact-head CI update — 2026-12-29
- [x] Run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) passed all four jobs on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473`.
- [x] Documented `jsonschema[format]>=4.23,<5` as the preferred test-only dependency and added explicit active-checker and impossible-date acceptance criteria; no dependency file changed.
- [ ] Exact-head run [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610) for current main `5a59269c14805b2de653596b390eb7d0a3f29b62` is queued.
- [ ] Schema v2 tests, runtime validation, and cap benchmarks remain outstanding; design sign-off still required before implementation.


## Current documentation-head CI queue — 2026-12-29
- [x] Run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) passed all four jobs on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473`.
- [ ] Track pending docs runs [52450085528](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450085528) and [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610); their individual job outcomes are recorded in `CURRENT_STATUS.md`.
- [ ] Latest head `7ed21ade96d204d269944431c518a583d547799c` run [52450151801](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450151801) was queued at latest check.
- [ ] Keep the 20,000-state cap explicitly provisional until benchmarked on both Core versions; synchronize schema maxima and all references if the final cap changes.
- [ ] V2 implementation remains blocked on explicit design sign-off.


## Exact-head CI reconciliation — 2026-12-29
- [x] All four jobs passed on runs [52450085528](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450085528), [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610), [52450145153](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450145153), [52450147695](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450147695), and [52450151801](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450151801).
- [ ] Runs [52450202441](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450202441) and [52450206305](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450206305) still had their HA Core 2026.11.0 Python test jobs in progress at latest check; other jobs passed.
- [ ] Keep v2 design-only until explicit sign-off. No dependency or runtime changes, schema validation, v2 tests, or benchmark have occurred.


## Final design-only audit checkpoint — 2026-12-29
- [x] Exact-head run [52450374182](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450374182) passed all four jobs on `b5327df634375c3509163e1a0905413f2f62d5a6`.
- [x] Manual v2 schema/design matrix review completed; no executable JSON Schema meta-validation or instance tests were performed.
- [x] Explicitly documented schema/runtime numeric distinction and UTC timestamp format-checker requirement; test dependency is not installed and `requirements_test.txt` is unchanged.
- [ ] V2 schema/runtime tests, collector tests, and two-Core benchmark remain outstanding; 20,000 cap provisional; implementation blocked on explicit design sign-off.


## Schema v2 implementation authorization — 2026-12-29
- [x] User approved the consolidated v2 design; implementation may proceed.
- [x] Created branch feature/schema-v2-validation from approved docs head d4b27aa64311f131bff416721627281b6ac2aa74.
- [ ] Add test-only jsonschema[format]>=4.23,<5 and executable Draft 2020-12 schema meta-validation.
- [ ] Add v2 structural positive/negative instance tests and prove the active RFC 3339 date-time checker rejects impossible dates.
- [ ] Keep runtime implementation, service/collector changes, upload version routing, and two-Core benchmark as separate subsequent acceptance gates.
- [ ] Preserve v1 behavior and compatibility; no HA runtime changes, uploads, merges, or releases without separate approval.

## Runtime schema-v2 validation implementation
- [x] Exact schema ID/version dispatcher for v1/v2; unknown and mismatched pairs fail closed.
- [x] Separate runtime v2 validator; v1 validator body retained.
- [x] Enforce strict integer entity counts, no booleans/floats, max 20,000 provisional, arithmetic consistency, exact coverage ordering, closed objects, and status/omission contract.
- [x] Add v2 runtime tests and v1 serialization byte-regression test.
- [ ] Verify exact-head CI on both supported Core versions.
- [ ] Implement v2 report builder and typed aggregate collector separately.
- [ ] Implement explicit per-report opt-in service and fixed upload version mapping.
- [ ] Benchmark cap on both Core versions before finalizing 20,000.


## V2 builder, aggregate collector, and opt-in service implementation
- [x] Add separate v2 report builder; preserve the v1 builder and v1 adapter.
- [x] Add closed typed collector outcomes for aggregate success, record_limit, and source_error.
- [x] Enforce count preflight before enumeration; above-cap requests never call async_all.
- [x] Keep preflight and async_all adjacent without an intervening await/yield.
- [x] Read only state.state, classify unavailable/unknown/other, verify enumerated count, and fail closed without partial counts.
- [x] Add strict per-report include_entity_health_summary boolean, default false; opt-out avoids preflight and enumeration.
- [x] Add collector, builder, adapter, and service tests.
- [ ] Verify exact-head CI for this implementation commit.
- [ ] Implement fixed v1/v2 upload path dispatch and zero-network invalid-input tests.
- [ ] Benchmark 0, 1,000, 10,000, and 20,000 states on both supported HA Core versions; test 20,001 without enumeration. Keep 20,000 provisional until recorded.


## V2 collector/service/upload implementation checkpoint
- [x] Separate v2 builder and typed aggregate collector implemented.
- [x] Strict per-report boolean opt-in defaults false; disabled path skips collection.
- [x] Collector performs count preflight before enumeration, no intervening await/yield, and no enumeration above the provisional cap.
- [x] Collector reads only the state scalar and fails closed without partial counts.
- [x] Fixed version mapping routes validated v1 to /v1/ and v2 to /v2/; unknown/mismatched reports are rejected before network calls.
- [x] Added collector, builder, service, and upload path regression tests.
- [x] Exact-head run [52452010137](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452010137) passed all four jobs on b0a1e470469cb320c70222f721d4a63c2d3a0a9a.
- [ ] Benchmark 0, 1,000, 10,000, and 20,000 states on HA Core 2026.11.0 and 2026.12.4; test 20,001 without enumeration. Do not finalize the 20,000 cap until results are recorded.


## Two-Core benchmark harness
- [x] Add manual workflow matrix for HA Core 2026.11.0 and 2026.12.4.
- [x] Measure 0, 1,000, 10,000, and 20,000 real StateMachine states after two warm-ups, with ten raw repetitions per size.
- [x] Record preflight, enumeration, aggregation, end-to-end median/maximum, peak additional memory, runner/Python/Core/commit metadata.
- [x] Add 20,001 over-cap correctness test proving async_all is not called.
- [x] Keep the benchmark out of the standard test job; expose it as a separate job on manual dispatch of the existing CI workflow.
- [ ] Manually dispatch CI with the feature branch selected, then retrieve both benchmark artifacts.
- [ ] Review results and decide whether the provisional 20,000 cap is acceptable; synchronize schema and documentation if it changes.


## Final cap benchmark acceptance
- [x] Retrieve and inspect both benchmark artifacts from run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412).
- [x] Verify identical runner/Python environment for Core 2026.11.0 and 2026.12.4.
- [x] Confirmed 20,000-state median end-to-end collection: 1.582 ms / 1.586 ms; maximum: 1.594 ms / 1.661 ms.
- [x] Confirmed peak additional collection allocation: 160,472 bytes on both Core versions.
- [x] Confirmed 20,001 states returns record_limit without async_all enumeration on both versions.
- [x] Retain 20,000 as the benchmark-validated maximum. Do not raise without new measurements.
- [x] Exact-head run [52453160824](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453160824) passed all four required jobs on `cf8abd6dbe8693d3a8fdda1d0ecb7601f0683a92`.


## Exact-head PR #8 acceptance checkpoint
- [x] Verify exact PR head `f9ffce096cfcda573699298b442896939cd17a61` in run [52453353672](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453353672).
- [x] All four required CI jobs passed: HA validation, HACS validation, HA Core 2026.11.0 tests, and HA Core 2026.12.4 tests.
- [x] Confirm separate benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both matrix jobs and reviewed its artifacts.
- [x] Preserve PR #8 as draft/open/unmerged; no user-side live collection or report upload was attempted.
- [ ] Obtain separate user approval before live HA collection testing or any report upload.


## v0.2.0 release preparation — 2026-12-29

- [x] Update the integration manifest to version `0.2.0`; commit `c328cc20cce6e08431fbf85657f976b522e87df3`.
- [x] Verify exact-head CI run [52543739281](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52543739281) passed all four required jobs on the manifest commit.
- [x] Reconcile README to describe the merged schema-v2 implementation and the unreleased 0.2.0 candidate.
- [x] Add `docs/RELEASE_PROCESS.md`; every release handoff must include a copy-ready tag, title, and complete description.
- [x] Record the current release-preparation checkpoint in `CURRENT_STATUS.md`.
- [ ] Verify CI for the final documentation checkpoint.
- [x] Rechecked tag/release immediately before publication; stable `v0.2.0` release was subsequently published and independently verified.
- [x] Obtained explicit user approval and published stable release `v0.2.0`.
- [x] User confirmed the `0.2.0` update was installed through the configured custom-repository HACS path. The repository is not listed in the HACS default catalog.
- [x] Completed the local-only schema-v2 collected-path generation test after version `0.2.0` was installed; no report upload was performed.

## Live Home Assistant schema-v2 generation — 2026-12-29
- [x] User confirmed integration version `0.2.0` installed.
- [x] User ran `github_reporter.generate_report` with `include_entity_health_summary: true` on HA Core `2026.12.4`.
- [x] Verified schema-v2 identity/version, reporter version, exact ordered two-source collected coverage, four aggregate count fields, integer/nonnegative values, arithmetic invariant, and 20,000-state cap compliance.
- [x] Verified empty omissions and no per-entity identifiers, names, or attributes in the returned report.
- [x] Recorded the live collected-path acceptance separately from CI, automated tests, and benchmark evidence.
- [ ] Live disabled-path and controlled failure-path generation have not been exercised by the user; automated tests remain the current evidence for those branches.
- [x] One explicitly authorized v2 disabled-path report upload was completed and independently verified. Its authorization is consumed; obtain fresh explicit approval before any additional upload, retry, or private-repository write.


## Live schema-v2 disabled-path acceptance — 2026-12-29
- [x] User ran `github_reporter.generate_report` with `include_entity_health_summary: false` on installed integration `0.2.0`, HA Core `2026.12.4`.
- [x] Verified exact schema-v2 ID/version and reporter version.
- [x] Verified exactly ordered coverage: `core_metadata: collected`, `entity_health_summary: disabled`.
- [x] Verified entity-health payload absent and omissions empty.
- [x] Both live generation branches (collected and disabled) are now user-tested. Controlled failure branches remain evidenced by automated tests, not live induced failures.
- [x] No upload was performed; no further upload is authorized without fresh explicit approval.

## Latest main CI reconciliation — 2026-12-29
- [x] Exact-head run [52567764112](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52567764112) passed all four required jobs on `5d6ab0fc08b2f8d385dae24088fc1b4062703bcc`: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- [x] Ordinary CI benchmark matrix skipped as expected; separate benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both Core jobs.
- [x] Documentation checkpoint `136ac206a96dd8a312267f29be9d3d0965e125b8` passed exact-head CI run [52568525562](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52568525562).


## Live schema-v2 manual upload acceptance — 2026-12-29
- [x] User completed one explicitly authorized `github_reporter.upload_report` action for the v2 disabled-path report.
- [x] Independently retrieved the stored file from the private report repository; the blob SHA matched the Home Assistant action result.
- [x] Independently retrieved the commit and verified the expected v2 path was added on `main`.
- [x] Stored JSON matched the reviewed report and its disabled coverage state.
- [x] No retry was needed. The one-time authorization is consumed; fresh approval is required for any further upload or private-repository write.
- [x] Public documentation records the acceptance without private report identifiers, timestamps, hashes, or payload values.
## Live schema-v2 collected-path manual upload acceptance — 2026-12-29
- [x] User authorized one collected-path v2 report upload.
- [x] Independently fetched the exact private-repository file and confirmed its content/blob SHA matched the upload result.
- [x] Independently checked the destination commit and confirmed the expected v2 path was created on `main`.
- [x] Verified stored content matched the reviewed report, including collected entity-health coverage and aggregate payload.
- [x] Both v2 generation branches and both v2 manual upload branches (collected and disabled) are now user-tested and independently verified.
- [x] Controlled-failure branches remain automated-test evidence only; no live failure was induced.
- [x] This upload authorization is consumed. Fresh explicit approval is required for any further upload, retry, or private-repository write.
- [x] Public documentation excludes private report identifiers, timestamps, hashes, and aggregate values.

## Exact-head CI after collected-path upload documentation — 2026-12-29
- [x] Run [52617988246](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52617988246) passed all four required jobs on exact commit `5759445494797d55c45c417f3f34d1dc8c423eb4`: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- [x] Ordinary CI benchmark job skipped as expected; separate two-Core benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both jobs.
