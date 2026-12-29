

## Verification checkpoint — 2026-12-29

The proposed `docs/schemas/report-v2.schema.json` was fetched from `main` and parsed as JSON successfully. Exact-head push CI run [52447147709](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447147709) completed successfully on commit `f1950da76c4594c7cc05e88c6a55a72046c85a50`; all four jobs passed: Python tests on HA Core 2026.11.0, Python tests on HA Core 2026.12.4, Home Assistant validation, and HACS validation. **Important limitation:** the current CI tests the existing implementation and does not load or validate the proposed v2 schema artifact; JSON parsing alone is not JSON Schema Draft 2020-12 meta-validation or behavioral validation. V2 schema meta-validation and positive/negative instance tests remain mandatory before implementation acceptance.
# Schema v2 design contract

**Status: approved normative contract; implementation in draft PR #8.** This document records the consolidated schema-v2 contract and acceptance criteria for `entity_health_summary`. It does not authorize user-side live collection, a Home Assistant configuration change/restart, or a report upload. Schema v1 remains implemented and regression-tested.

## 1. Versioning and compatibility

- V1 identity: `urn:github:kraroed:home-assistant-github-reporter:report:1`, version `1`.
- V2 identity: `urn:github:kraroed:home-assistant-github-reporter:report:2`, version `2`.
- Dispatch on the exact pair `(schema_id, schema_version)`. Missing, unknown, or mismatched pairs fail closed; never infer a version from fields or a storage path.
- New reports are schema v2, including reports where entity-health collection is disabled. This makes disabled coverage explicit rather than making an opt-out indistinguishable from an old v1 report.
- Existing v1 documents remain valid, serialize under the existing v1 rules, and upload to the existing `/v1/` date-partitioned path. Do not migrate, rewrite, or silently reserialize historical v1 reports.
- The v2 uploader validates and serializes before any network request. The path segment comes from a fixed internal mapping selected only after successful validation: v1 → `v1`, v2 → `v2`. Never interpolate an untrusted report field into the path.
- Preserve duplicate-JSON-key rejection, deterministic UTF-8 serialization, the 262,144-byte report ceiling, and all existing create-only/idempotency behavior.

## 2. V2 envelope

V2 preserves the v1 envelope fields and meanings: `schema_id`, `schema_version`, `report_id`, `generated_at`, `home_assistant`, `reporter`, `source_coverage`, and `omissions`. It adds only the optional root property `entity_health_summary`. Root, nested objects, coverage records, omission records, and the summary are closed to unknown properties.

The source coverage array contains exactly two records in deterministic order:
1. `core_metadata`, status `collected`.
2. `entity_health_summary`, status `disabled`, `collected`, or `failed`.

No duplicate, missing, reordered, or unknown source IDs are accepted. V2 omissions are empty except for an entity-health failure; the only permitted omission is one record with source ID `entity_health_summary`, reason `record_limit` or `source_error`, and count exactly `1`. Runtime validation must verify that the reason matches the failure condition.

## 3. Entity-health payload

When and only when coverage is `collected`, the root contains exactly one `entity_health_summary` object with these non-negative integer fields:
- `total_entities`
- `unavailable_entities`
- `unknown_entities`
- `other_entities`

The invariant is `total_entities = unavailable_entities + unknown_entities + other_entities`. Booleans are not integers for this contract and must be rejected. Each value and the total are bounded by the configured collection cap. Empty installations may produce four zero values.

| Coverage status | Payload | Omission |
|---|---|---|
| `disabled` | Absent | Absent |
| `collected` | Present; exactly four fields | Absent |
| `failed` due to cap | Absent | Exactly one `record_limit`, count 1 |
| `failed` due to collection error | Absent | Exactly one `source_error`, count 1 |

The JSON Schema enforces structural closure, primitive types, numeric ranges, exact coverage shape/order, and the conditional presence/absence of the payload and omission. Runtime validation additionally enforces arithmetic consistency and the failure-reason relationship. A validator must not accept a structurally valid but internally contradictory report. The artifact must pass `Draft202012Validator.check_schema()` and instance validation with `FormatChecker()` before implementation sign-off. The test environment must explicitly install the optional date-time format implementation (or its direct RFC 3339 validator dependency) and include a negative control proving an impossible calendar date is rejected; a `FormatChecker` instance with an unavailable optional checker is not sufficient. Numeric representation is deliberately split by field role. `schema_version` follows the existing v1 compatibility rule: accept mathematically integral JSON numbers (including `2.0`), but reject booleans and fractional numbers. Entity count fields and omission `count` are stricter: the runtime accepts only actual Python `int` values, rejecting booleans and floats (including `3.0` for an entity count and `1.0` for omission count), matching the v1 runtime's strict omission-count handling. JSON Schema's `integer` type cannot distinguish an integral float from an integer, and numeric `const: 1` equality can likewise accept `1.0`; the structural schema may therefore accept these representations while the runtime validator must reject them. Tests must make this intentional schema/runtime distinction explicit.

## 4. Per-report user control

Add a generation-service input named `include_entity_health_summary`:
- Optional boolean, default `false`.
- Strict type validation; reject strings, integers, null, and coercible lookalikes.
- When false, report v2 coverage is `disabled`; neither count preflight nor state enumeration is called.
- When true, collection runs only during that explicit `generate_report` invocation.
- No persistent option, listener, polling, schedule, background collection, automatic upload, or implicit enablement.
- The administrator receives the JSON-native report for review. Upload remains a separate manual action.

## 5. Collector boundary and provisional resource limit

The implemented maximum is **20,000 tracked states** per invocation. It is now benchmark-validated on HA Core 2026.11.0 and 2026.12.4; measured results are recorded below.

1. Call `hass.states.async_entity_ids_count()` first as a count-only preflight.
2. If the count exceeds 20,000, do not call `async_all()`; return a controlled `record_limit` failure and no partial payload.
3. If within the cap, call `hass.states.async_all()` without an intervening await/yield.
4. Read only each returned state's `.state` scalar. Compare only with Home Assistant's `STATE_UNAVAILABLE` and `STATE_UNKNOWN` constants; all other valid strings count as other.
5. Require each state scalar to be a string and require the enumerated list length to match the preflight count. Any malformed state, mismatch, or exception discards all counts and fails closed.
6. The collector returns only typed aggregate counts or a controlled failure result. It has no report-builder or GitHub responsibilities.
7. Model the collector result as a closed tagged outcome: successful aggregate counts, `record_limit`, or `source_error`. The report builder must map the failure variant directly to the matching coverage/omission representation; it must not infer the reason from exception text, counters, or a generic failed status. The runtime validator independently rejects any contradictory status/omission combination.

Never read or emit entity IDs, domains, object IDs, friendly names, attributes, timestamps, context, registry/device/config-entry information, or any per-entity data. Do not log state values or entity details. Do not use REST/WebSocket, Recorder, SQL, history, or state mutation. Discard per-entity references after aggregation.

The 20,000 cap was benchmarked at the cap and tested at 20,001 on both supported Home Assistant Core versions (2026.11.0 and 2026.12.4). Include zero-state, mixed-state, malformed-state, enumeration-mismatch, property-access-trap, and no-enumeration-when-disabled tests. Do not introduce fragile fixed-duration CI assertions; benchmark separately and record measured environment/results before finalizing the cap.

### Reproducible benchmark protocol and completed acceptance record

- Run the same benchmark harness against the exact supported Core pins 2026.11.0 and 2026.12.4, on the same runner class and Python version where possible. Record OS/architecture, Python version, Core version, dependency lock/resolution, runner class, and commit.
- Populate a real Home Assistant state machine with deterministic ordinary states (not mocks for the timed path) at 0, 1,000, 10,000, and 20,000 entries. Keep fixture creation outside the timed region.
- Perform two untimed warm-ups, then at least ten measured repetitions per size. Report median and maximum elapsed time for preflight, enumeration, aggregation, and end-to-end collection separately; record peak additional memory where the harness can measure it reliably. Do not turn timing values into a brittle CI pass/fail assertion.
- Confirm measured state count equals expected count for every successful run and that the aggregate arithmetic invariant holds. Repeat with mixed unavailable/unknown/ordinary states so classification work is represented.
- Test 20,001 separately: assert controlled `record_limit`, zero partial payload, and that `async_all()` was never called. This is a correctness test, not a performance measurement.
- Compare the results across both Core versions. If 20,000 creates unacceptable latency or memory pressure, lower the cap and update the schema's four numeric maxima, source documentation, test vectors, and status/checklist references together. Do not raise the cap solely because a synthetic benchmark is fast.
- Record raw repetitions and summarized results in a benchmark artifact or a dedicated non-secret project document. The completed benchmark results and cap decision are recorded in the implementation checkpoint below; retain 20,000 unless new evidence warrants a change.

## 6. Implementation architecture

- Keep the existing v1 validator/serializer and v1 report construction behavior intact.
- Add a separate v2 schema, validator, and report-construction path; avoid rewriting the v1 builder in place.
- Add one shared public validation/serialization dispatcher keyed by exact schema ID and version.
- Keep the collector independent of report dictionaries and upload transport.
- Validate report input and resolve its version before any network request.
- Use a fixed version-to-path mapping; preserve create-only writes, exact-byte conflict verification, bounded timeout, and no automatic retry.
- Add the service input to the service schema and `services.yaml`; default false and strict boolean only.

## 7. Required tests and acceptance gates

**Dispatch and v1 regression**
- Every supported and unsupported schema ID/version pair, including mismatches and unknown future versions.
- Existing v1 fixtures validate and serialize identically; duplicate-key rejection remains.
- Existing v1 upload paths remain byte-for-byte/path compatible.
- Invalid v2, unknown versions, and mismatches cause zero network calls.

**V2 validation**
- Exact two-record coverage and ordering; missing, duplicate, reordered, extra, and unknown records rejected.
- All three entity-health statuses and all four payload/omission combinations.
- Closed objects at every level; reject extra keys.
- Reject booleans, negatives, floats, oversized counts, arithmetic mismatch, and reason/status mismatch.
- Preserve v1's documented JSON Schema integer semantics rather than accidentally tightening v1.

**Service and collection**
- Default false; explicit true; reject non-boolean values and unknown service inputs.
- Prove opt-out calls neither preflight nor enumeration.
- Zero states and mixed sentinel/ordinary states.
- Over-cap preflight proves `async_all()` is never called.
- Malformed state, enumeration failure, preflight/list mismatch, and access traps fail closed with no partial counts or exception text.
- Property-access traps prove no entity ID/name/domain/attributes/context/registry/device data is read.
- Benchmark 20,000 and test 20,001 under HA Core 2026.11.0 and 2026.12.4.

**Upload and CI**
- V2 uses `/v2/`; v1 remains `/v1/`.
- Validate/serialize before network access; fixed version map; create-only behavior unchanged.
- Full Python suite on HA Core 2026.11.0 and 2026.12.4, Home Assistant validation, and HACS validation.
- Obtain exact-head CI for the complete implementation and documentation.
- Do not perform user-side live collection until separately approved. Do not upload a real report without fresh explicit approval.

## 8. Explicit non-goals

No per-domain breakdown, integration attribution, selected entities, entity/device identifiers, names, values, attributes, registry joins, logs, Recorder/history, health scoring, repair suggestions, remediation, automatic upload, or unrelated project reporting.

## 9. Approval and implementation state

The user explicitly approved this design on 2026-12-29. The first implementation slices now include structural schema validation and a separate runtime v2 validator/dispatcher on draft PR #8. The collector, report builder, service option, and upload version routing are implemented on draft PR #8. The 20,000-state cap is benchmark-validated on both supported Core versions. The separate one-time authorization for the earlier v1 report upload has been consumed; any later upload, retry, test write, or publication requires fresh explicit approval. No Home Assistant configuration change or restart is authorized.


## Typed collector outcome clarification — 2026-12-29

The collector/report-builder boundary is a closed tagged outcome: aggregate counts on success, or one of the controlled `record_limit` / `source_error` failures. The builder maps the failure variant directly to the corresponding report coverage and omission. It must not infer or reconstruct failure causes from exception text or partial counts. Runtime validation checks the report-level status/omission contract; unit tests must separately prove that the builder preserves the actual typed collector outcome. This clarification does not change the v2 schema or authorize implementation.


## Implementation reconciliation — builder, collector, and service
The current draft PR #8 now includes a separate v2 report builder, a typed aggregate-only collector, and the explicit per-report boolean opt-in (default false). The collector's preflight and enumeration calls are adjacent with no await/yield between them; over-cap requests do not enumerate. It reads only the `.state` scalar and maps typed outcomes directly into report coverage and omissions. Automated tests have been added; exact-head CI for this slice is pending. Upload version routing and the two-Core performance benchmark remain outstanding. The 20,000-state cap is benchmark-validated on both supported Core versions.


## Upload routing implementation and CI checkpoint
The fixed version map is implemented: validated schema v1 documents retain the `v1` storage partition, and schema v2 documents use `v2`. Validation and serialization precede any network call; invalid or unknown schema pairs are covered by zero-network tests. Exact-head CI run [52452010137](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452010137) passed all four required jobs on `b0a1e470469cb320c70222f721d4a63c2d3a0a9a`. The 20,000-state cap is benchmark-validated on both supported Core versions.


## Benchmark harness implementation
A dedicated manual-dispatch benchmark job in the existing CI workflow now implements the documented protocol on HA Core 2026.11.0 and 2026.12.4. It measures real StateMachine populations at 0, 1,000, 10,000, and 20,000, uses two warm-ups and ten measured repetitions, records separate phase timings and peak additional memory, and uploads raw JSON artifacts. A 20,001-state check patches enumeration to fail if invoked and requires the typed `record_limit` outcome. The benchmark is excluded from the standard Python test job and runs only when CI is manually dispatched with the feature branch selected; the 20,000 cap remains provisional pending artifact review.


## Completed benchmark results and cap decision — 2026-12-29

Benchmark workflow run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) completed successfully on PR head `a651c69dddfc364e6ba5ac5102a3f12cecb7d25e`. Both matrix jobs passed. Raw JSON artifacts are `entity-health-benchmark-2026.11.0` (artifact 18114629726) and `entity-health-benchmark-2026.12.4` (artifact 18116297135).

The two runs used the same Ubuntu Linux x86_64 runner image and Python 3.14.11. The benchmark populated a real Home Assistant StateMachine outside timed regions, performed two warm-ups and ten measured repetitions for each size, and recorded separate preflight, enumeration, aggregation, end-to-end timings, and peak additional allocation.

| State count | Core 2026.11.0 end-to-end median / maximum | Core 2026.12.4 end-to-end median / maximum |
|---:|---:|---:|
| 0 | 0.006 / 0.009 ms | 0.007 / 0.012 ms |
| 1,000 | 0.077 / 0.088 ms | 0.078 / 0.106 ms |
| 10,000 | 0.778 / 0.790 ms | 0.804 / 0.825 ms |
| 20,000 | 1.582 / 1.594 ms | 1.586 / 1.661 ms |

At 20,000 states, median preflight was approximately 0.001 ms on both versions; median enumeration was 0.150 ms and 0.169 ms; median aggregation was 1.133 ms and 1.141 ms. Peak additional allocation for one collection was 160,472 bytes on both. These are temporary collection allocations; they do not include the already-existing state-machine storage. The isolated maximum enumeration samples were 3.320 ms and 3.305 ms; end-to-end maxima remained below 1.7 ms.

Both 20,001-state correctness checks returned the typed `record_limit` outcome, with enumeration confirmed not called and no partial report payload.

**Decision:** retain **20,000** as the benchmark-validated per-invocation maximum. The measured latency and temporary allocation are consistent across both supported Core versions. Do not raise the cap without new benchmark evidence; rerun if the collection implementation materially changes.


## Final exact-head CI checkpoint
Exact-head run [52453160824](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52453160824) passed all four required jobs on `cf8abd6dbe8693d3a8fdda1d0ecb7601f0683a92`. This verifies the reconciled v2 implementation and benchmark decision documentation on both supported Core test versions, with Home Assistant and HACS validation also passing.
