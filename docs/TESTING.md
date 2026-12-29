# Testing strategy

## Current automated coverage

The existing integration-foundation suite contains 24 tests:
- GitHub repository validation success, invalid token, public destination rejection, missing push permission, and unsafe repository path.
- Git branch and report-directory validation.
- Config flow calls the validator before creating a config entry.
- Config flow rejects an empty token without a network request.
- Options flow stores non-secret destination preferences.
- Integration setup does not invoke GitHub validation or contact GitHub.

Exact-head CI run `52381703725` for PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` passed:
- Python tests job `162023633700`, including Python compilation and pytest.
- Home Assistant validation job `162023634106`.
- HACS job `162023635977` was skipped because the repository is private; it did not pass.

The CI test environment uses Python 3.14.11. The test plugin resolved Home Assistant 2026.10.4 in the earlier recorded run, so the user's Home Assistant 2026.12.0 runtime is not yet validated. `tests/conftest.py` overrides the plugin's unrelated Bluetooth autouse fixture because the installed plugin expects a removed `habluetooth.util.recover_adapter` attribute; this integration has no Bluetooth dependency.

## Report schema v1 — required tests before implementation is considered complete

The normative contract is `docs/REPORT_SCHEMA.md` and `docs/schemas/report-v1.schema.json`. The runtime v1 validator and deterministic serializer are implemented in `custom_components/github_reporter/report.py`; their executable tests are in `tests/test_report.py`. The v1 JSON Schema artifact is also meta-validated and exercised by the test suite. The cases below describe the v1 contract and retained regression expectations; they are not a statement that the v2 artifact has been validated.

### Positive cases
1. Minimal valid report with Core and integration versions, UUIDv4 report ID, UTC timestamp, one `core_metadata` coverage record, and empty omissions.
2. Each permitted source-coverage status: `collected`, `disabled`, `unavailable`, `failed`.
3. Each permitted omission reason and valid count boundary.
4. Exact UTF-8 byte-size boundary at the configured payload maximum.

### Negative/adversarial cases
1. Unknown top-level or nested property; reject rather than preserve or silently drop.
2. Unsupported schema identifier/version, source ID, status, or omission reason.
3. Duplicate source IDs, even if their statuses differ.
4. Missing required field, null where not permitted, wrong primitive type, or unexpected array/object.
5. Invalid UUID, non-UTC timestamp, timestamp without terminal `Z`, or malformed version string.
6. Oversized strings, arrays, omission counts, and serialized UTF-8 payload.
7. Extra keys smuggled through nested provider dictionaries or custom object serializers.
8. Secret-like values, email addresses, IP/MAC addresses, UUIDs used as identifiers, coordinates, URLs with credentials, home paths, entity/device IDs, and user-authored labels inserted into disallowed fields.
9. NaN/infinity, non-JSON objects, bytes, and implicit coercion of unsupported Python values.
10. Payload whose UTF-8 byte length exceeds the cap despite a small character count.

### Required implementation assertions
- Construct reports from typed allowlisted values, not by serializing Home Assistant objects or arbitrary provider dictionaries.
- Reject unknown keys and invalid values before serialization; never silently pass through unknown data.
- Use deterministic UTF-8 JSON serialization with no BOM, no non-finite numbers, compact separators, and stable key ordering.
- Measure the final encoded UTF-8 bytes, not Python character count.
- Enforce item/count limits before building unbounded intermediate collections.
- Omission metadata contains only allowlisted source IDs, controlled reason codes, and bounded integer counts; no raw field names or values.
- A report failing validation is never uploaded or retained as a successful artifact.
- No credentials or raw provider values appear in logs, exceptions, diagnostics, or test snapshots.

## Test layers
1. **Pure unit tests:** schema validation, normalization, deterministic serialization, redaction for future text-bearing providers, limits, path validation, content hashing, duplicate detection, retry policy.
2. **Provider tests:** each HA data provider with missing, malformed, oversized, secret-bearing, and unexpected values.
3. **GitHub client tests:** mocked HTTP responses for success, create/update, auth/permission failures, 404, 409, 422, rate limits, 5xx, timeout, malformed response, and network loss.
4. **Config-flow tests:** setup, invalid token, repository visibility, reconfigure, disable, credential rotation, unload.
5. **Lifecycle tests:** HA startup with reporting disabled, scheduled callback, event trigger, unload during work, retry cancellation, duplicate trigger, restart recovery.
6. **Integration tests:** end-to-end sanitized report to a mocked GitHub API with exact allowed fields asserted.
7. **Live HA validation:** user-controlled install and configuration, initial no-upload behavior, explicit connection check, and first upload to a private test repository after approval.

## Mandatory privacy assertions
- Credentials never appear in serialized output, diagnostics, logs, exception text, or local delivery history.
- Unapproved source fields never appear in JSON or Markdown.
- Redaction happens before either output format is rendered; schema v1 has no free-text field.
- Oversize input is capped and omission metadata is accurate.
- Initial setup rejects public repositories.
- No report upload occurs on startup or merely from creating a config entry.
- A provider failure cannot bypass other provider validation or crash HA startup.
- GitHub outage cannot block unrelated HA operations.

## CI gates
The workflow defines:
- Python compile and pytest.
- Home Assistant hassfest.
- HACS integration validation when the repository is public; the upstream HACS action explicitly refuses private repositories.

The HACS job is intentionally skipped while this repository remains private; this is an upstream validator limitation, not a successful HACS validation. Each PR must be validated at its exact head SHA. Record workflow/run identifiers and individual job results in `CURRENT_STATUS.md`.

## Live test evidence
Record HA Core/OS versions, integration version/commit, destination visibility, explicitly enabled sources, exact action, upload result, and report schema version. Do not include credentials or actual private diagnostic contents in the public repository docs. Distinguish CI and mocked API tests from live Home Assistant behavior.


## Executable report v1 validator tests

The pure validator and serializer are implemented in `custom_components/github_reporter/report.py`; tests are in `tests/test_report.py`. The module uses only the Python standard library and is not connected to Home Assistant runtime or GitHub transport.

Current test coverage includes:
- Valid minimal report and every allowed coverage status.
- Every omission reason.
- Unknown fields at root and nested levels.
- Unsupported schema identity/version (including boolean and non-integral numeric versions), malformed/non-v4 UUID, invalid and non-UTC timestamps.
- Invalid version strings, duplicate source IDs, duplicate omission pairs, and invalid omission counts including booleans/floats.
- Duplicate keys in incoming JSON.
- Deterministic compact UTF-8 serialization and round-trip parsing.
- Exact payload limit acceptance and one-byte-over-limit rejection.
- JSON Schema artifact passes Draft 2020-12 meta-validation and format-aware validation; integral numeric version representations follow JSON Schema integer semantics.

The PR #4 exact-head CI result must be recorded only after the latest branch SHA completes. PR #3 run `52382455049` passed on its own exact head `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e`; that run does not validate PR #4 implementation.

Independent Draft 2020-12 schema validation is included in the test suite through the test-only `jsonschema` dependency. The runtime package remains standard-library-only.


## Typed Core metadata builder tests

PR #5 adds `tests/test_report_builder.py`. The factory tests assert the exact schema-v1 allowlist and verify UTC normalization, rejection of naive timestamps and non-v4 IDs, validator rejection of malformed version strings, and fresh UUIDv4 generation. The builder remains pure and is not wired into Home Assistant setup or GitHub transport. Exact-head CI run `52385808696` for PR #5 head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` passed the Python tests and Home Assistant validation jobs. HACS was skipped because the repository is private. No live HA validation is implied.


## Home Assistant Core metadata adapter tests

PR #5 adds `tests/test_metadata.py` for the runtime adapter. Tests verify that the adapter uses the Core version constant and loader-provided integration version, produces only the schema-v1 allowlisted fields, rejects a missing/non-string integration version, and propagates loader errors. The loader is mocked; these are automated unit tests, not a live Home Assistant installation test. Exact-head CI run `52385808696` passed after the adapter and documentation commits on `3aea05cdcc3e1e72e975e6e723883821a0e6ea06`; Python tests and Home Assistant validation passed, HACS skipped because the repository is private. These unit tests mock the loader and are not a live HA installation test.


## PR #5 exact-head CI result
Run `52385808696` validated exact head `3aea05cdcc3e1e72e975e6e723883821a0e6ea06`: Python tests job `162037589443` passed and Home Assistant validation job `162037589949` passed. HACS job `162037592007` was skipped because the repository is private. The result does not establish live compatibility on the user's Home Assistant installation; no install or runtime change was performed.


## Official pytest-homeassistant migration and compatibility matrix

The legacy `pytest-homeassistant-custom-component` dependency has been removed with the official Home Assistant `pytest-homeassistant` package. The official contributor guide specifies matching the package release to the Home Assistant version under test, not installing both packages together, importing helpers from `pytest_homeassistant`, and relying on the `hass` fixture to enable custom integrations by default. The old Bluetooth fixture override is removed because this integration has no Bluetooth helper dependency. CI pins `habluetooth` to the exact dependency declared by each Core release's Bluetooth manifest: 7.1.2 for Core 2026.11.0 and 7.2.1 for Core 2026.12.4.

CI now has two Python test legs, both on Python 3.14 (latest available patch, satisfying the Core minimum of 3.14.2):
- Home Assistant Core / pytest-homeassistant 2026.11.0 (proposed minimum; first stable official package release).
- Home Assistant Core / pytest-homeassistant 2026.12.4 (current release on 2026-12-28).

The official package's stable release history begins at 2026.11.0; no stable `pytest-homeassistant==2026.8.0` release exists. The minimum was therefore raised from 2026.8.0 to 2026.11.0 so the official test package can be version-matched. The matrix initially exposed two environment compatibility issues: setup-python could not resolve the literal patch selector `3.14.2` on the Ubuntu 26.04 runner, so the workflow uses selector `3.14`; and the minimum-version pytest fixture expected a `habluetooth` helper absent from a newer unconstrained dependency, so CI now pins the manifest-matched dependency for each Core release. Corrected exact-head run `52388503976` on PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d` passed both Python test legs and Home Assistant validation. HACS was skipped because the repository is private; it was not passed.


## JSON Schema format-checker dependency gate

The current test dependency file installs `jsonschema` without its optional format extras. Constructing `FormatChecker()` is not sufficient evidence that every format implementation is active: optional validators may be unavailable and some format checks may then be skipped. In particular, the schema's timestamp regex checks the UTC-Z shape but cannot reject impossible calendar dates by itself.

Before v2 schema-instance tests are accepted:
- Preferred test-only dependency declaration: `jsonschema[format]>=4.23,<5` in `requirements_test.txt`. This selects the format-validator extra while preserving the existing jsonschema version range; do not add it to runtime requirements. If the supported CI environment cannot install that extra, use an explicitly pinned `rfc3339-validator` dependency instead and document the reason.
- At test startup, assert that the active `FormatChecker` has a registered `date-time` checker; fail setup if it is unavailable rather than silently skipping the format.
- Add a test proving the selected `FormatChecker` rejects an impossible calendar date whose text otherwise matches the schema timestamp pattern (for example, month 99 or an impossible day).
- Add a valid UTC timestamp positive control and invalid timestamp negatives for missing timezone, non-UTC offset, and invalid calendar date.
- Treat missing optional format implementations as a test setup failure rather than silently accepting skipped format checks.
- Keep runtime timestamp validation independently tested; JSON Schema format checking supplements rather than replaces it.

## Schema v2 concrete structural test vectors — design only

Use one canonical valid v2 fixture per status branch, then mutate one property per negative case so failures identify the contract being tested. Validate schema instances with `Draft202012Validator(schema, format_checker=FormatChecker())`; run `Draft202012Validator.check_schema(schema)` independently before instance tests.

### Canonical valid fixtures

1. **Disabled:** exact envelope; coverage ordered as `core_metadata: collected`, `entity_health_summary: disabled`; no summary property; empty omissions.
2. **Collected empty:** same envelope; entity-health status `collected`; summary values all zero; empty omissions.
3. **Collected mixed:** counts sum exactly to total, including nonzero unavailable, unknown, and other values; empty omissions.
4. **Failed at limit:** entity-health status `failed`; no summary; exactly one omission with `source_id=entity_health_summary`, `reason=record_limit`, `count=1`.
5. **Failed source error:** same failed shape with `reason=source_error`.

### Structural negative cases

- Envelope: remove each required root property in turn; add an unknown root key; use null or the wrong primitive/object/array type.
- Identity: unknown schema ID; version other than 2; mismatched ID/version; boolean or fractional schema version. Test integral numeric version representation separately because v1 compatibility intentionally permits mathematically integral numbers.
- Identifiers/time: malformed UUID; UUID with non-v4 version or invalid variant; invalid calendar date; missing timezone; non-UTC offset; missing terminal `Z`; malformed timestamp; timestamp longer than 40 characters.
- Nested closure: add unknown keys to `home_assistant`, `reporter`, either coverage record, omission, or summary; remove required nested fields.
- Coverage: missing either record; reverse order; duplicate either ID; unknown ID; extra third record; wrong core status; unknown entity-health status; missing status.
- Disabled branch: add a summary; add any omission.
- Collected branch: omit summary; add any omission; remove each of the four summary fields; add a fifth field.
- Failed branch: add summary; omit omission; add two omissions; use unknown omission source or reason; omit count; use count other than 1.
- Counts: negative, above 20,000, fractional, string, null, and boolean values for each field. Include all-zero and exact-cap structural positives.
- Numeric parity: structural schema may accept integral floats for JSON Schema `integer` and `const: 1`; separately assert runtime rejection of entity count `3.0`, omission count `1.0`, booleans, and all other non-`int` count values.
- Runtime-only invariants: totals that do not equal the three component counts; a `record_limit` omission for a source-error fixture and vice versa; structurally valid failed reports whose controlled omission reason does not match the collector's typed failure result.
- Serialization/transport: duplicate JSON object keys; encoded payload at 262,144 bytes and one byte above; malformed UTF-8 input; invalid/mismatched versions must cause zero network calls.

Keep schema-structural assertions separate from runtime assertions: the schema is not expected to enforce arithmetic or typed failure-cause matching. Preserve all existing v1 fixture bytes and path expectations unchanged.

## Schema v2 acceptance matrix — design only

The normative design baseline is [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md); the proposed structural artifact is [`schemas/report-v2.schema.json`](schemas/report-v2.schema.json). No v2 tests or implementation are claimed complete.

- Dispatch: accept only exact v1/v1 and v2/v2 identity pairs; reject missing, unknown, or mismatched pairs before network access.
- V1 regression: existing fixtures and serialized bytes remain unchanged; existing uploads retain `/v1/` paths.
- V2 envelope: exactly ordered `core_metadata: collected` and `entity_health_summary` coverage; reject missing, duplicate, reordered, extra, or unknown records.
- Conditional contract: disabled = no payload/no omission; collected = exact four-field payload/no omission; failed = no payload/exactly one controlled omission with count 1.
- Counts: strict nonnegative integers, booleans rejected, cap enforced, arithmetic invariant enforced at runtime, and omission reason must match failure cause.
- Schema artifact: load `docs/schemas/report-v2.schema.json`, run `Draft202012Validator.check_schema()`, then validate positive and negative instances with `FormatChecker()` (including UUIDv4 and UTC date-time format cases). Exercise each conditional branch and reject malformed coverage order, missing/extra payloads, and invalid omission shapes.
- Schema/runtime parity: test that JSON Schema's integral-number and numeric-`const` semantics are understood explicitly; the runtime must reject booleans and integral floats for entity counts (for example `3.0`) and omission counts (for example `1.0`). Test arithmetic and failure-reason/status invariants in the runtime validator because the structural schema cannot express them.
- Service: default false, strict boolean only, and opt-out proves neither preflight nor enumeration is invoked.
- Collector: zero/mixed states, malformed state, enumeration mismatch/error, property-access traps, over-cap proves `async_all()` is not called, and no partial counts on failure.
- Benchmark and cap acceptance: measure at 20,000 and test 20,001 under HA Core 2026.11.0 and 2026.12.4; do not use brittle wall-clock assertions.
- Upload: fixed validated version map, v2 `/v2/`, v1 `/v1/`, create-only behavior unchanged, and all invalid/unknown versions make zero network requests.
- Run full tests on both Core versions plus hassfest and HACS; verify exact commit/run. User-side live collection and any real upload require separate approval.


## Schema v2 structural validation — implementation started

The consolidated v2 design has explicit user approval. Implementation is proceeding on the focused branch feature/schema-v2-validation.

The first implementation slice adds:
- A test-only jsonschema[format]>=4.23,<5 dependency so the RFC 3339 date-time format checker is actually installed.
- Draft 2020-12 meta-schema validation for docs/schemas/report-v2.schema.json.
- Structural positive/negative instance vectors for disabled, collected, and failed coverage states; exact coverage order; closed objects; conditional payload/omission rules; count bounds/types; and timestamp validation.
- A negative control for the impossible calendar date 2026-02-30T20:00:00Z and checks for the active date-time checker.
- Explicit tests that document JSON Schema's integral-float acceptance for schema_version, entity counts, and omission count. The stricter runtime rejection of floats for counts remains a separate upcoming validator test gate.

These tests validate the structural schema artifact only. They do not implement v2 report generation, runtime validation, collection, or upload. The provisional 20,000-state cap remains unbenchmarked.

## Runtime schema-v2 validation tests
The runtime validator now has a separate test module covering exact schema-pair dispatch, disabled/collected/failed status behavior, strict Python integer counts, boolean and integral-float rejection, the provisional 20,000 bound, arithmetic consistency, closed objects, ordered coverage, duplicate JSON keys, and v1 serialization-byte compatibility. These tests do not cover the collector, service option, builder mapping of typed failure results, or v2 upload path; those remain separate gates.


## Schema v2 builder, collector, and service tests

The next implementation slice adds separate v2 report construction and a typed aggregate collector. Collector tests cover empty and mixed state sets, preflight count mismatch, malformed state values, state-property exceptions, preflight exceptions, and the over-cap no-enumeration guarantee. Builder tests prove each typed outcome maps directly to its matching coverage/omission state. Service tests cover schema-v2 default generation and reject non-boolean opt-in values. The opt-out path is tested to avoid both state preflight and enumeration.

These tests do not establish live Home Assistant validation or performance. The 20,000 cap remains provisional pending the documented benchmark protocol on both supported Core versions. Upload path routing remains a separate gate.


## Exact-head v2 implementation CI
Exact-head run [52452010137](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452010137) passed all four jobs on commit `b0a1e470469cb320c70222f721d4a63c2d3a0a9a`: Home Assistant validation, HACS validation, and Python test suites on HA Core 2026.11.0 and 2026.12.4. This includes the v2 collector, builder, service opt-in, and upload-routing tests. Performance benchmarking remains a separate gate and is not covered by this CI result.


## Manual two-Core entity-health benchmark
The **Entity health benchmark** completed in run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412). To reproduce it, open GitHub Actions → **CI** → **Run workflow**, select branch `feature/schema-v2-validation`, and start the run. Its separate benchmark job matrix installs HA Core 2026.11.0 and 2026.12.4, creates real state-machine entries at 0, 1,000, 10,000, and 20,000, performs two warm-ups and ten measured repetitions, and uploads one JSON artifact per Core version. Each artifact contains raw timings for preflight, enumeration, aggregation, and end-to-end collection, plus peak additional memory and environment metadata. The workflow separately creates 20,001 states and proves enumeration is not called. It enforces correctness only, not timing thresholds. Ordinary pytest skips this benchmark test; only the manual CI benchmark job sets its opt-in environment flag. Both artifacts have been reviewed; retain the 20,000 cap as benchmark-validated.


## Recorded benchmark results and cap decision
Benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both jobs. Artifacts: `entity-health-benchmark-2026.11.0` (18114629726) and `entity-health-benchmark-2026.12.4` (18116297135). Both used Ubuntu Linux x86_64 and Python 3.14.11, with real Home Assistant StateMachine fixtures, two warm-ups, and ten measured repetitions at each population.

| States | Core 2026.11.0 median end-to-end | Core 2026.12.4 median end-to-end |
|---:|---:|---:|
| 0 | 0.006 ms | 0.007 ms |
| 1,000 | 0.077 ms | 0.078 ms |
| 10,000 | 0.778 ms | 0.804 ms |
| 20,000 | 1.582 ms | 1.586 ms |

At 20,000, maximum end-to-end times were 1.594 ms and 1.661 ms; median aggregation times were 1.133 ms and 1.141 ms; median enumeration times were 0.150 ms and 0.169 ms. Peak additional memory for one collection was 160,472 bytes on both versions. The separate 20,001-state checks returned `record_limit` without calling `async_all()`.

**Cap decision:** retain 20,000 as benchmark-validated. The memory figure measures temporary allocations during collection, not the state machine's pre-existing state storage. No fixed timing threshold is enforced; rerun the protocol before raising the cap or if the collection implementation materially changes.


## Final implementation and documentation CI checkpoint
Exact-head run [52453160824](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453160824) passed all four required jobs on commit `cf8abd6dbe8693d3a8fdda1d0ecb7601f0683a92`: Home Assistant validation, HACS validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4. The separate benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) also passed both Core-specific benchmark jobs.


## Exact-head PR #8 CI result
The final pre-reconciliation PR head `f9ffce096cfcda573699298b442896939cd17a61` passed all four required jobs in [run 52453353672](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453353672): Home Assistant validation, HACS validation, and Python tests against HA Core 2026.11.0 and 2026.12.4. The benchmark matrix is a separate manual workflow; its two jobs passed in [run 52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412), with both artifacts reviewed.

## Live Home Assistant schema-v2 generation evidence — 2026-12-29

A user-side generation check was completed with integration version `0.2.0` installed on Home Assistant Core `2026.12.4`. The user ran `github_reporter.generate_report` with `include_entity_health_summary: true`.

The returned report passed these live checks:

- Exact schema-v2 ID/version and reporter integration version.
- Exactly two coverage records, ordered `core_metadata: collected` then `entity_health_summary: collected`.
- The entity-health summary contained exactly the four aggregate fields; values were nonnegative integers, within the 20,000-state cap, and satisfied `total_entities = unavailable_entities + unknown_entities + other_entities`.
- `omissions` was empty.
- No per-entity identifiers, names, or attributes appeared in the returned report.

This is live Home Assistant evidence for the **collected generation branch**. It does not replace automated tests, exact-head CI, or the separate two-Core benchmark, and it does not establish live behavior for the disabled or controlled-failure branches. No upload was performed. The report ID, timestamp, and actual aggregate values are intentionally excluded from this public test documentation.


## Live Home Assistant schema-v2 disabled-path generation evidence — 2026-12-29

A second user-side generation check was completed with integration version `0.2.0` installed on Home Assistant Core `2026.12.4`. The user ran `github_reporter.generate_report` with `include_entity_health_summary: false`.

The returned report confirmed:

- Exact schema-v2 ID/version and reporter integration version.
- Exactly two coverage records in the required order: `core_metadata: collected`, then `entity_health_summary: disabled`.
- No `entity_health_summary` payload.
- Empty `omissions`.

Together with the previously recorded live collected-path check, this establishes user-side live generation evidence for both supported opt-in and opt-out branches. Controlled-failure branches remain supported by automated tests; no live failure was induced. This test did not exercise upload. No upload was performed, and any additional upload requires fresh explicit approval. The report ID and timestamp are intentionally excluded from public test documentation.

## Exact-head CI reconciliation — 2026-12-29

Exact-head run [52567764112](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52567764112) completed successfully on commit `5d6ab0fc08b2f8d385dae24088fc1b4062703bcc`. All four required jobs passed: HACS validation, Home Assistant validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4. The ordinary CI benchmark matrix was skipped as expected; the separate two-Core benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both benchmark jobs. The documentation update recording this evidence requires its own exact-head CI run.


## Live Home Assistant schema-v2 manual upload acceptance — 2026-12-29

After the live disabled-path generation check, the user explicitly authorized one manual upload of that reviewed v2 report using `github_reporter.upload_report`. The action returned a destination, versioned report path, content SHA, and commit SHA. The exact file was independently retrieved from the private destination repository; its blob SHA matched the action result. The commit was independently retrieved and its diff confirmed creation of the expected v2 report path on `main`.

The stored JSON matched the reviewed report: schema v2, integration version `0.2.0`, `core_metadata: collected`, `entity_health_summary: disabled`, no entity-health payload, and empty omissions. This completes live user-side acceptance of the v2 disabled generation branch and one manual v2 upload. Together with the earlier live collected-path generation test, both generation branches and the v2 manual upload path have now been exercised. This does not constitute live testing of controlled-failure generation branches; those remain covered by automated tests. The one-time upload authorization is consumed; any additional upload requires fresh explicit approval.

Private report identifiers, timestamps, content hashes, commit hashes, and report payload values are intentionally excluded from this public documentation.
## Live Home Assistant schema-v2 collected-path manual upload acceptance — 2026-12-29

After explicit one-time user authorization, the reviewed v2 report generated with entity-health collection enabled was uploaded using the integration's manual upload action. The exact file was independently retrieved from the private destination repository; its blob/content SHA matched the upload result. The destination commit was independently inspected and confirmed creation of the expected v2 report path on `main`.

The stored JSON matched the reviewed collected-path report: schema v2, integration version `0.2.0`, ordered `core_metadata: collected` and `entity_health_summary: collected` coverage, the four-field aggregate summary, and empty omissions. Private report identifiers, timestamps, hashes, commit identifiers, and actual aggregate values are intentionally excluded.

Together with the previously recorded disabled-path upload, this completes user-side manual upload acceptance for both v2 generation branches. Both collected and disabled generation branches were also exercised locally in Home Assistant. Controlled-failure branches remain covered by automated tests; no live failure was induced. The one-time authorization for the collected-path upload is consumed, and any further upload, retry, or private-repository write requires fresh explicit approval.

## Exact-head CI after collected-path upload documentation — 2026-12-29

Exact-head push CI run [52617988246](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52617988246) completed successfully on commit `5759445494797d55c45c417f3f34d1dc8c423eb4`. All four required jobs passed: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4. The ordinary CI benchmark job was skipped as expected; the separate two-Core benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both benchmark jobs.
