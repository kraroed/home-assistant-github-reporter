# Current verified status — schema v2 implementation and benchmark acceptance (2026-12-29)

Historical checkpoint sections are retained chronologically. The final implementation and benchmark sections at the end supersede earlier pending/provisional statements.

## Repository and CI

- Repository: public, default branch `main`.
- Latest refreshed `main` head before this status update: `f5ebd22ec7d869eac33dd7e2c2cb597b044fb67c`.
- Exact-head CI run [52448440013](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448440013) passed all four jobs on `2bc110e098959d7537ebc36f7eae5655bbd44d81`: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- Exact-head push CI run [52448653610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448653610) passed all four jobs on the immediately preceding documentation head `34b24d3f859f5c1ab699e42dab557b911a57190b`: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- Exact-head push CI run [52448870674](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448870674) completed successfully on `dfe3d63d3b7a61b9e2bcee85694f91ca06db4e1d`; all four jobs passed: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- Exact-head push CI run [52448974145](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448974145) completed successfully on `5a116e25cbaf35b561e1c8529bd0fa840c108a27`; all four jobs passed. The follow-up checklist-only commit `ec3aae246a8df58a446a5f8b233a73ab2ac89536` records both completed runs. Subsequent documentation-only commits clarified the v1 test status and recorded that consistency review. Exact-head run [52449172283](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449172283) for intermediate status commit `95453e09a1da8ba3ad24cbb8b124505654020615` completed successfully; all four jobs passed. The later docs commits `309b05f49c87f122dc822240e9514f38d617c761`, `981d58fbd6ddac505d1cc4850576c06c432983e1`, and `f5ebd22ec7d869eac33dd7e2c2cb597b044fb67c` are documentation-only; exact-head run [52449239496](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449239496) on `f5ebd22ec7d869eac33dd7e2c2cb597b044fb67c` completed successfully with all four jobs passed.
- Earlier exact-head run [52448394364](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448394364) passed all four jobs on `99df24c4922c54a2750a6e2724cfafa1395e7ba9`.


## Implemented and live-confirmed v1

- PRs #1–#7 are merged; the integrated implementation passed all four CI jobs.
- The integration is available through Home Assistant Marketplace → Add from link. The user confirmed installation and configuration.
- The user confirmed local schema-v1 report generation.
- One manual schema-v1 report upload to private repository `kraroed/home-assistant-reports` was independently verified by retrieving the exact file and matching its blob SHA and commit.
- That report included only `core_metadata`; this validates the end-to-end pipeline, not broad diagnostic collection.
- The one-time upload authorization is consumed. Any additional upload, retry, private-repository write, or publication requires fresh explicit approval.

## Schema v2 — design only

- Normative baseline: [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md).
- Proposed structural artifact: [`docs/schemas/report-v2.schema.json`](docs/schemas/report-v2.schema.json).
- Aggregate source proposal: [`docs/ENTITY_HEALTH_SUMMARY_SOURCE.md`](docs/ENTITY_HEALTH_SUMMARY_SOURCE.md).
- V2 is not implemented. The current validator, builder, service, and uploader remain v1-only; uploader uses `/v1/`.
- The proposed source is per-report opt-in, default false, and exposes only four aggregate counts. No entity identifiers, names, domains, attributes, or individual state values may be read or emitted.
- Proposed 20,000-state cap remains provisional pending benchmark evidence on HA Core 2026.11.0 and 2026.12.4.
- Structural review now explicitly distinguishes schema-level integral-number acceptance from stricter runtime integer validation, including omission `count`.

- The latest schema review added concrete positive/negative v2 instance vectors in `docs/TESTING.md` and a reproducible benchmark protocol in `docs/REPORT_SCHEMA_V2_DESIGN.md`. Structural schema validation, runtime arithmetic/failure-cause validation, and performance benchmarking remain unexecuted gates. Exact-head CI run [52449239496](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449239496) passed all four jobs on `f5ebd22ec7d869eac33dd7e2c2cb597b044fb67c`: Home Assistant validation, HACS validation, and Python tests on HA Core 2026.11.0 and 2026.12.4. This verifies the current v1 code and docs only; the workflow does not load or behaviorally validate the proposed v2 schema artifact.
- A dependency review found that `requirements_test.txt` currently installs `jsonschema` without its optional format extras. A `FormatChecker()` alone may not activate the RFC 3339 date-time checker. The test gate now explicitly requires the optional format implementation (or direct validator dependency) and a negative control proving impossible calendar dates are rejected. This is a design/test-plan finding only; dependency files and executable tests have not been changed.
- Required before implementation: Draft 2020-12 schema meta-validation; positive/negative schema-instance tests with `FormatChecker`; runtime parity tests for numeric edge cases, arithmetic, and omission reason/status; benchmark; explicit design sign-off.

## Approval and safety boundaries

- No v2 implementation is authorized until explicit design sign-off.
- No Home Assistant configuration/runtime changes or restart without explicit approval.
- No additional report upload or private destination write without fresh explicit approval.
- No release, visibility change, merge, or destructive action without explicit approval.
- Keep design, implementation, automated tests, exact-head CI, Marketplace installation, live HA validation, and live GitHub publication as separate evidence categories.


## Typed collector outcome clarification

The design now explicitly requires a closed collector result (aggregate success, `record_limit`, or `source_error`) and direct builder mapping of the typed failure to the corresponding coverage/omission. The builder must not infer failure causes from exception text or partial counts. This is design/test clarification only; v2 remains unimplemented.


## Exact-head CI reconciliation — 2026-12-29

- [x] Documentation checkpoint `a83cc2442081a1523a4660bd0edac1cee1a41335` completed exact-head CI run [52449482124](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449482124) successfully; Home Assistant validation, HACS validation, and Python tests on HA Core 2026.11.0 and 2026.12.4 all passed.
- [x] The subsequent typed-outcome documentation checkpoint `449d6cef88a6731883f795bacda307395adba1e1` completed exact-head CI run [52449548900](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449548900) successfully.
- [ ] The successful CI runs validate existing v1 code and repository checks only; they do not load or behaviorally test the proposed v2 schema artifact. V2 structural/runtime tests and benchmarks remain outstanding.


## CI and dependency audit checkpoint — 2026-12-29

- [x] The earlier documentation-only checkpoint `502b7b7a9c255c87285d2ec0457824dcd91ab298` completed exact-head run [52449769456](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449769456) successfully; all four jobs passed.
- [ ] Latest main checkpoint `06e132455f322074f1382faaa50034526aeaefc7` run [52449773429](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449773429) is still in progress. Home Assistant validation, HACS validation, and HA Core 2026.12.4 tests passed; HA Core 2026.11.0 tests remain in progress.
- [x] Rechecked `requirements_test.txt` on main: it still contains only `jsonschema>=4.23,<5`. The optional RFC 3339 format-validator dependency is not installed yet. This remains an unimplemented pre-implementation test-environment gate, not a passed validation.
- [x] Reviewed the proposed v2 schema conditionals against the documented disabled/collected/failed matrix. Structural rules cover the required ordered two-record coverage, closed objects, and payload presence/absence; arithmetic and typed failure-reason matching remain runtime-only requirements as documented. No executable schema validation was performed.


## Latest validation review — 2026-12-29

- [x] The format-checker gate in `docs/TESTING.md` now identifies `jsonschema[format]>=4.23,<5` as the preferred test-only dependency declaration, requires an active `date-time` checker assertion, and requires an impossible-calendar-date negative control. No dependency file or runtime code was changed.
- [ ] Exact-head run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473` was still in progress at the latest check: Home Assistant validation and HACS validation passed; Python test jobs for HA Core 2026.11.0 and 2026.12.4 remained in progress.
- [ ] New documentation commit `53a0f084a4386b63fcb9b4da7c2ff3b9ce3da86c` requires its own exact-head CI check.
- [ ] V2 schema meta-validation, instance tests, runtime tests, and cap benchmarks remain unperformed; current CI still exercises v1 implementation only.


## RFC 3339 gate and exact-head CI update — 2026-12-29

- [x] Exact-head run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) completed successfully on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473`; all four jobs passed (Home Assistant validation, HACS validation, and Python tests on HA Core 2026.11.0 and 2026.12.4).
- [x] `docs/TESTING.md` now specifies the preferred test-only dependency `jsonschema[format]>=4.23,<5`, requires asserting that the active `FormatChecker` has a `date-time` checker, and requires an impossible-calendar-date negative control. This is a documentation decision only; `requirements_test.txt` remains unchanged.
- [ ] Current main head `5a59269c14805b2de653596b390eb7d0a3f29b62` has queued exact-head run [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610); no job conclusions were available at the latest check.
- [ ] Proposed v2 schema meta-validation, instance tests, runtime tests, and 20,000-state benchmarks remain unperformed. No implementation or dependency changes are authorized by this design review.


## Current documentation-head CI queue — 2026-12-29

- [x] Run [52449942570](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52449942570) passed all four jobs on `20de92c39d8a0a2379ed9b6ccc9a303dfbdf2473`.
- [ ] Run [52450085528](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450085528) on `53a0f084a4386b63fcb9b4da7c2ff3b9ce3da86c`: Home Assistant and HACS passed; both Python test jobs were still in progress at latest check.
- [ ] Run [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610) on `5a59269c14805b2de653596b390eb7d0a3f29b62`: Home Assistant validation passed; HACS and both Python test jobs were still in progress at latest check.
- [ ] Latest `main` head `7ed21ade96d204d269944431c518a583d547799c` has queued run [52450151801](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450151801); all four jobs were queued at latest check.
- [ ] The 20,000-state maximum is provisional in both design and schema artifact until real benchmarks on both supported Core versions are recorded. If changed, synchronize all four schema numeric maxima, source documentation, vectors, and status/checklist together.
- [ ] V2 remains design-only; no schema meta-validation, executable v2 tests, runtime implementation, or cap benchmark has been performed.


## Exact-head CI reconciliation — 2026-12-29

- [x] Runs [52450085528](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450085528), [52450106610](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450106610), [52450145153](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450145153), [52450147695](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450147695), and [52450151801](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450151801) all completed with all four jobs passing.
- [ ] Run [52450206305](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450206305) on `6862597638aceb1f4395b01fcc420c530f472a95`: Home Assistant validation, HACS validation, and HA Core 2026.12.4 tests passed; HA Core 2026.11.0 tests were still in progress at latest check.
- [ ] Run [52450202441](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450202441) on `b8dba26bd9f918b90730ae693a8b7c759707c182`: Home Assistant validation, HACS validation, and HA Core 2026.12.4 tests passed; HA Core 2026.11.0 tests were still in progress at latest check.
- [ ] V2 remains design-only. `requirements_test.txt` is unchanged; the format-checker dependency is a documented post-sign-off gate. No v2 schema meta-validation, instance/runtime tests, or cap benchmarks have been performed.
- [ ] The 20,000-state cap remains provisional pending benchmark evidence on both supported Core versions.


## Final design-only audit checkpoint — 2026-12-29

- [x] Exact-head run [52450374182](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52450374182) completed successfully on `b5327df634375c3509163e1a0905413f2f62d5a6`; all four jobs passed: HA validation, HACS validation, and Python tests on HA Core 2026.11.0 and 2026.12.4.
- [x] Manual cross-check of the proposed v2 structural schema against the design matrix found the intended closed envelope, fixed two-record coverage order, and conditional payload/omission presence rules. No executable Draft 2020-12 meta-validation or instance test was run; this is a document inspection only.
- [x] Confirmed the documented intentional schema/runtime distinction: JSON Schema `integer` and numeric `const` can accept integral numeric representations such as `2.0`/`1.0`, while runtime validation must reject floats for entity counts and omission count; schema version retains v1-compatible integral-number behavior.
- [x] Confirmed `generated_at` is constrained to UTC `Z` syntax by pattern and relies on an installed date-time format checker for actual calendar/time validation. The test-only dependency remains documented but uninstalled; `requirements_test.txt` remains unchanged.
- [ ] V2 schema meta-validation, positive/negative instance tests, runtime validator/collector tests, and benchmark runs remain outstanding. The 20,000-state cap is provisional. No implementation is authorized until explicit design sign-off.


## Schema v2 implementation authorization — 2026-12-29

- [x] User explicitly approved the consolidated schema-v2 design. This clears the design sign-off gate for implementation.
- [x] Created focused branch feature/schema-v2-validation from d4b27aa64311f131bff416721627281b6ac2aa74.
- [ ] First implementation slice: test-only JSON Schema format dependency, Draft 2020-12 meta-validation, and positive/negative structural instance tests.
- [ ] Runtime v2 validator/serializer dispatch, report construction, opt-in service, collector, upload version routing, and benchmark remain future gates.
- No Home Assistant runtime changes/restart or report upload is authorized by design approval. No PR merge or release is authorized.

## Runtime schema-v2 validator checkpoint
- [x] Added exact (schema_id, schema_version) dispatch for v1 and v2; unsupported/mismatched pairs fail closed.
- [x] Kept the v1 validator body intact behind the dispatcher; added a separate v2 runtime validator.
- [x] V2 runtime enforces exact ordered coverage, closed objects, conditional payload/omission matrix, strict Python integer counts (booleans/floats rejected), 20,000 provisional maximum, arithmetic invariant, and controlled omission shape/reason.
- [x] Added runtime dispatch, v2 branch, numeric, arithmetic, duplicate-key, and v1 byte-regression tests.
- [ ] Exact-head CI and actual test outcomes pending. The provisional cap remains unbenchmarked.
- [ ] Report builder, typed collector, explicit opt-in service, and upload version path dispatch remain future implementation gates.


## V2 aggregate collection and report-generation implementation — 2026-12-29

- [x] Latest verified parent head `210609f3a9e477b16dbb3ac572dc0cbc78b53069` passed exact-head CI run [52451355004](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52451355004), all four jobs.
- [x] Added separate `report_builder_v2.py`; the existing v1 builder and compatibility adapter remain in place.
- [x] Added typed collector outcomes: aggregate success, `record_limit`, and `source_error`. The collector performs count preflight first, refuses enumeration above the provisional cap, and calls enumeration without an intervening await/yield.
- [x] Collector reads only each state's `.state` scalar, classifies only unavailable/unknown/other, checks enumerated count, and discards all partial counts on malformed values, mismatches, or exceptions.
- [x] Added per-invocation `include_entity_health_summary` service input, strict boolean validation, default false, and service metadata. The opt-out path does not invoke preflight or enumeration.
- [x] Added tests for aggregate classification, zero states, over-cap no-enumeration, malformed/mismatched state lists, source failures, typed builder mapping, v1 adapter compatibility, and strict opt-in input.
- [ ] The new implementation commit and its tests require exact-head CI; no pass is claimed yet.
- [ ] Upload routing remains v1-only pending the separate fixed schema-version-to-path implementation and zero-network invalid-report tests.
- [ ] The 20,000-state cap remains provisional until benchmarked at 0, 1,000, 10,000, and 20,000 on HA Core 2026.11.0 and 2026.12.4; 20,001 remains a correctness gate.
- No HA runtime configuration/restart or real report upload is authorized. PR #8 remains draft/open/unmerged.


## Exact-head CI and upload routing reconciliation — 2026-12-29

- [x] Exact-head run [52452010137](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452010137) passed all four jobs on `b0a1e470469cb320c70222f721d4a63c2d3a0a9a`: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] Recorded and corrected the earlier test failures: the test Voluptuous shim lacked `vol.Is`, and the Home Assistant state machine's methods are read-only on fixture instances. The service now uses a strict callable validator; collector tests use isolated fake state-machine objects.
- [x] Implemented fixed schema-pair upload routing: v1 remains under `/v1/`; v2 uses `/v2/`. Report validation and serialization still occur before HTTP access. Added v2 path and unknown-version zero-network tests.
- [ ] Benchmark 0, 1,000, 10,000, and 20,000 states on both supported Core versions; test 20,001 as a no-enumeration correctness gate. The 20,000 cap remains provisional.
- PR #8 remains open, draft, and unmerged. No HA runtime change/restart or report upload was performed.


## Reproducible benchmark harness — 2026-12-29

- [x] Added a separate manual benchmark job to the existing `.github/workflows/ci.yml` workflow with a matrix for HA Core 2026.11.0 and 2026.12.4.
- [x] Added a real Home Assistant StateMachine benchmark for 0, 1,000, 10,000, and 20,000 states, two warm-ups, ten measured repetitions, separate preflight/enumeration/aggregation/end-to-end timings, and peak additional memory.
- [x] Added a 20,001-state correctness check that patches enumeration to fail if called and requires the typed `record_limit` outcome.
- [x] Benchmark output records environment metadata and raw repetitions as downloadable GitHub Actions artifacts. Timing thresholds are not enforced.
- [x] Benchmark workflow run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) completed; both artifacts were retrieved and reviewed. The 20,000-state cap is benchmark-validated.
- The benchmark test is skipped in ordinary pytest runs and executes only when the manual CI benchmark job sets `RUN_ENTITY_HEALTH_BENCHMARK=1`.


## Final two-Core benchmark result — 2026-12-29

- [x] Benchmark workflow run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) completed successfully on PR head `a651c69dddfc364e6ba5ac5102a3f12cecb7d25e`; both HA Core 2026.11.0 and 2026.12.4 benchmark jobs passed.
- [x] Retrieved both artifacts: `entity-health-benchmark-2026.11.0` (artifact 18114629726) and `entity-health-benchmark-2026.12.4` (artifact 18116297135). Both contain 0, 1,000, 10,000, and 20,000-state measurements, two warm-ups, ten raw repetitions, separate phase timings, memory, and environment metadata.
- [x] Environment was identical across versions: Ubuntu Linux x86_64 runner, Python 3.14.11. The benchmark used real Home Assistant StateMachine entries and created fixtures outside timed regions.
- [x] At 20,000 states, median end-to-end collection was 1.582 ms (maximum 1.594 ms) on Core 2026.11.0 and 1.586 ms (maximum 1.661 ms) on Core 2026.12.4. Median aggregation was 1.133 ms and 1.141 ms, respectively; median enumeration was 0.150 ms and 0.169 ms. Peak additional memory for one collection was 160,472 bytes on both.
- [x] Both versions passed the 20,001-state check: typed `record_limit`, no partial payload, and `async_all()` confirmed not called.
- [x] Decision: retain and mark the 20,000-state cap benchmark-validated. The results do not justify lowering it; do not raise it without new evidence. Incremental memory figures describe temporary collection allocations, not the Home Assistant state machine's pre-existing memory footprint.
- [x] Exact-head CI run [52453160824](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453160824) passed all four jobs on `cf8abd6dbe8693d3a8fdda1d0ecb7601f0683a92`: Home Assistant validation, HACS validation, and Python tests on HA Core 2026.11.0 and 2026.12.4. PR #8 remains draft/open/unmerged; no live HA collection or report upload was performed.


## Final PR #8 exact-head CI verification — 2026-12-29

- [x] Exact PR head `f9ffce096cfcda573699298b442896939cd17a61` verified by workflow run [52453353672](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453353672).
- [x] All four required jobs passed: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] The benchmark matrix was skipped in this ordinary CI run by design; its independent run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both benchmark jobs and both artifacts were reviewed.
- [x] PR #8 remains open, draft, and unmerged. No live HA collection, report upload, private-repository write, merge, or release was performed.

## v0.2.0 release preparation — 2026-12-29

- [x] Updated `custom_components/github_reporter/manifest.json` from `0.1.0` to `0.2.0`.
- [x] Manifest version commit: [`c328cc20cce6e08431fbf85657f976b522e87df3`](https://github.com/kraroed/home-assistant-github-reporter/commit/c328cc20cce6e08431fbf85657f976b522e87df3).
- [x] Independently fetched the manifest from `main` and verified `"version": "0.2.0"`.
- [x] Exact-head push CI run [52543739281](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52543739281) completed successfully on `c328cc20cce6e08431fbf85657f976b522e87df3`; all four standard jobs passed: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] Replaced stale README claims that v1 was the only implementation and PR #8 remained open; README now describes merged schema v2 and release-candidate status.
- [x] Added `docs/RELEASE_PROCESS.md`, making copy-ready tag name, release title, and complete release description mandatory for every release preparation.
- [x] Exact-head CI run [52544196075](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52544196075) passed all four required jobs on the final pre-release documentation head `208e924c333eed3ea04db972773766915d364722`.
- [x] Rechecked the release/tag immediately before publication; the stable `v0.2.0` release was subsequently published and independently verified.
- [x] User explicitly approved publication; the `v0.2.0` GitHub release was created.
- [x] Independently verified stable release `v0.2.0` and its tag at `208e924c333eed3ea04db972773766915d364722`. User subsequently confirmed the custom-repository HACS update to `0.2.0` was installed. This does not mean the repository is in HACS's default catalog.
- [x] User-side local schema-v2 collected-path generation test completed; see the live acceptance section below. No Home Assistant restart/configuration change or further report upload was performed.

## Live Home Assistant schema-v2 generation acceptance — 2026-12-29

- [x] User confirmed Home Assistant integration version `0.2.0` is installed.
- [x] User ran `github_reporter.generate_report` with `include_entity_health_summary: true` on Home Assistant Core `2026.12.4`.
- [x] The returned report identified schema v2 exactly: `urn:github:kraroed:home-assistant-github-reporter:report:2` and `schema_version: 2`; reporter integration version was `0.2.0`.
- [x] Coverage contained exactly two records in the required order: `core_metadata: collected` followed by `entity_health_summary: collected`.
- [x] The collected summary contained exactly the four required aggregate count fields. All were nonnegative integers, the arithmetic invariant held (unavailable + unknown + other = total), and all values were within the benchmark-validated 20,000-state cap.
- [x] `omissions` was empty. No per-entity identifiers, names, or attributes appeared in the returned report.
- [x] This is live user-side evidence for the v2 **collected** generation path only. It is separate from automated tests, exact-head CI, and the two-Core benchmark. It does not independently re-test the disabled/failure branches or upload path.
- [x] No report upload or private-repository write was performed. The previous one-time upload authorization remains consumed; another upload requires fresh explicit approval.
- Public documentation intentionally omits the report ID, generation timestamp, and actual Home Assistant aggregate values.


## Live Home Assistant schema-v2 disabled-path generation — 2026-12-29

- [x] User ran `github_reporter.generate_report` with `include_entity_health_summary: false` on installed integration `0.2.0`, Home Assistant Core `2026.12.4`.
- [x] Returned schema identity/version were the exact v2 pair; reporter integration version was `0.2.0`.
- [x] Coverage contained exactly the required ordered records: `core_metadata: collected`, then `entity_health_summary: disabled`.
- [x] Entity-health summary payload was absent and `omissions` was empty.
- [x] This is live user-side evidence for the **disabled generation branch**. Together with the previously recorded collected-path result, both supported generation branches have now been exercised on the user's HA installation. Controlled-failure branches remain covered by automated tests; upload was not exercised.
- [x] No report upload or private-repository write was performed. Another upload requires fresh explicit approval.
- Public documentation intentionally omits the report ID and generation timestamp.

## Latest main exact-head CI — 2026-12-29

- [x] Exact-head run [52567764112](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52567764112) completed successfully on `5d6ab0fc08b2f8d385dae24088fc1b4062703bcc`.
- [x] All four required jobs passed: HACS validation, Home Assistant validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] The entity-health benchmark matrix was skipped as expected in ordinary CI; its separate two-Core benchmark run remains [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412).
- [x] The documentation evidence update was verified by exact-head run [52568525562](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52568525562), which completed successfully.


## Live schema-v2 manual upload acceptance — 2026-12-29

- [x] User ran the `github_reporter.upload_report` action for the reviewed v2 disabled-path report after explicit, one-time authorization.
- [x] Independently fetched the exact file from the private destination repository and confirmed its content SHA matched the action result.
- [x] Independently fetched the reported commit and confirmed it added the expected v2 report path on `main`.
- [x] Stored content matched the reviewed disabled-path report: schema v2, integration 0.2.0, core metadata collected, entity-health summary disabled, no omissions.
- [x] This completes live user-side acceptance of v2 generation (collected and disabled branches) and one manual v2 upload. The upload authorization is consumed; any additional upload or private-repository write requires fresh explicit approval.
- Private report ID, timestamp, content SHA, commit SHA, and aggregate values are intentionally omitted from this public status document.

## Exact-head CI after v2 upload documentation — 2026-12-29

- [x] Documentation checkpoint `136ac206a96dd8a312267f29be9d3d0965e125b8` passed exact-head run [52568525562](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52568525562).
## Live schema-v2 collected-path manual upload acceptance — 2026-12-29

- [x] User explicitly authorized one manual upload of the reviewed v2 report generated with entity-health collection enabled.
- [x] Independently retrieved the exact stored file from the private report repository and verified its content/blob SHA against the upload result.
- [x] Independently inspected the destination commit and confirmed creation of the expected v2 report path on `main`.
- [x] Verified the stored JSON matched the reviewed collected-path report: exact schema-v2 identity/version, integration version 0.2.0, ordered `core_metadata: collected` and `entity_health_summary: collected` coverage, the four-field aggregate payload, and empty omissions.
- [x] Both v2 generation branches (collected and disabled) and both corresponding manual upload branches (collected and disabled) are now user-tested and independently verified.
- [x] Controlled-failure generation/upload behavior remains covered by automated tests; no live failure was induced.
- [x] The one-time authorization for this collected-path upload is consumed. Any further upload, retry, or private-repository write requires fresh explicit approval.
- Private report identifiers, timestamps, content hashes, commit hashes, and aggregate values are intentionally excluded from this public status document.

## Exact-head CI for collected-path upload documentation — 2026-12-29

- [x] Exact-head push CI run [52617988246](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52617988246) completed successfully on documentation commit `5759445494797d55c45c417f3f34d1dc8c423eb4`.
- [x] All four required jobs passed: HACS validation, Home Assistant validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] The ordinary CI entity-health benchmark job was skipped as expected; separate two-Core benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both benchmark jobs.
