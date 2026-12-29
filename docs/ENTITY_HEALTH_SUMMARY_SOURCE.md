# Proposed source: aggregate entity health summary

**Status: Proposed design only; consolidated contract:** See [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md) for the reviewed envelope, dispatch, payload/omission matrix, service, collector, compatibility, and acceptance contract. This document does not authorize or claim implementation. Schema v1 remains unchanged and continues to allow only `core_metadata`. No Home Assistant runtime changes, collection, upload, or private-repository writes are part of this design step.

## Goal

Add one small, useful diagnostic source: aggregate counts of entity states that are `unavailable`, `unknown`, or neither. This can show whether Home Assistant has a broad availability problem without exporting the identities or values of household entities.

## Proposed payload for schema v2

Add one closed object at the report root:

| Field | Type | Meaning |
|---|---|---|
| `total_entities` | non-negative integer | Number of states examined |
| `unavailable_entities` | non-negative integer | States exactly equal to Home Assistant's unavailable sentinel |
| `unknown_entities` | non-negative integer | States exactly equal to Home Assistant's unknown sentinel |
| `other_entities` | non-negative integer | All remaining states |

Invariant: `total_entities = unavailable_entities + unknown_entities + other_entities`.

The source ID is the fixed string `entity_health_summary`. Coverage uses the existing controlled status vocabulary. The four counts are emitted only when collection succeeds. The source must never emit a per-entity record, state value, entity/domain name, or arbitrary extension object.

A schema-v2 report is required because v1 is closed and its source ID and payload contract cannot be extended compatibly. Keep v1 validation and upload support intact; do not silently rewrite or migrate historical v1 reports.

## Collection boundary

- First call the count-only state-machine API `hass.states.async_entity_ids_count()` from the event loop. The hard cap is **20,000 tracked states per collection**. The two-Core benchmark on identical Linux/Python runners supports retaining this value; measured results are recorded in `docs/REPORT_SCHEMA_V2_DESIGN.md` and `docs/TESTING.md`.
- If the preflight count exceeds 20,000, fail closed before calling `async_all()`; emit no partial counts. If within the cap, call `hass.states.async_all()` and inspect only each returned state's `.state` scalar. Do not yield between preflight and enumeration.
- Read only each returned state's `state` scalar, comparing it to Home Assistant's `STATE_UNAVAILABLE` and `STATE_UNKNOWN` constants.
- Do not access or serialize `entity_id`, domain, object ID, friendly name, attributes, timestamps, context, registry data, device data, or integration/config-entry data.
- Do not log state values or individual entity information.
- Do not call REST/WebSocket endpoints, access Recorder, query SQL, or write/change entity state.
- Calculate counts in memory and discard the state list/references after the operation. No persistence, history, scheduling, or background collection.
- Confirm `async_all()` availability and behavior in both supported CI Home Assistant versions (2026.11.0 and 2026.12.4) before implementation is accepted.

The official Home Assistant state-machine reference describes `hass.states.async_all()` as returning the current State objects: [State machine internals](https://developers.home-assistant.io/docs/core/internals/states/). Home Assistant's state-object documentation identifies `unknown` and `unavailable` as special states and explains that state objects also contain sensitive identifiers and attributes, which is why this design reads only the state scalar: [State and state object](https://www.home-assistant.io/docs/configuration/state_object/).

## User control and default

Collection must be explicitly enabled for each report-generation invocation. Proposed service input:

- `include_entity_health_summary`: boolean, optional, default `false`.

When false, the v2 coverage record says `disabled`; no state-machine enumeration occurs. When true, collection occurs only during that explicit generate action. The report response itself exposes the four aggregate counts for administrator review. Upload remains a separate manual action requiring the administrator to supply the reviewed report and choose a destination.

No persistent option, always-on listener, scheduled collection, automatic upload, or implicit enablement is proposed.

## Failure and bounds

- If count preflight or state enumeration fails, emit coverage status `failed`, no count payload, and a controlled `source_error` omission. Never include exception text.
- If the preflight count exceeds the proposed 20,000-state cap, do not call `async_all()`; emit coverage status `failed`, no count payload, and a controlled `record_limit` omission. The omission count is exactly `1` (one omitted source payload), not the number of entities/states.
- The 20,000 cap has been benchmarked at 0, 1,000, 10,000, and 20,000 on both supported Core versions. The 20,001-state correctness test proves `async_all()` is never called. Do not raise the cap without new benchmark evidence.
- Keep report payload under the existing 256 KiB limit and validate all counts as non-negative integers, rejecting booleans and overflow.
- Empty installations are valid: all four counts may be zero.
- Enforce the arithmetic invariant in both runtime validation and tests.

## Proposed schema-v2 envelope contract

Use the fixed schema identity `urn:github:kraroed:home-assistant-github-reporter:report:2` with integer `schema_version: 2`. Preserve all existing v1 envelope fields and their meanings, and add only one optional root property, `entity_health_summary`, with exactly the four count fields above. The v2 root remains closed to unknown properties.

The v2 `source_coverage` array must contain exactly one `core_metadata` record and exactly one `entity_health_summary` record; no duplicates or unknown source IDs. Core metadata remains collected. The entity-health record and payload must agree:

| Entity-health coverage | Payload | Omission |
|---|---|---|
| `disabled` | Absent | Absent |
| `collected` | Present with exactly four fields | Absent |
| `failed` (over limit) | Absent | Exactly one `record_limit`, count `1` |
| `failed` (count/enumeration error) | Absent | Exactly one `source_error`, count `1` |

For a successful collection, every count is an integer from 0 through 20,000; `total_entities` is at most 20,000; unavailable and unknown counts are each at most total; and `other_entities` is the remaining count. The runtime validator must enforce `total_entities = unavailable_entities + unknown_entities + other_entities`; JSON Schema can enforce field types/ranges and closed objects, but the arithmetic and cross-field coverage/payload/omission consistency require runtime validation. Booleans must be rejected as integers.

## Proposed v2 status and omission semantics

- Opt-in disabled: source coverage `disabled`; no payload and no omission; neither count preflight nor enumeration is called.
- Collection succeeds: coverage `collected`; exactly the four count fields are present; no omission.
- Count exceeds 20,000: coverage `failed`; no payload; one `record_limit` omission with count `1`.
- Counting/enumeration fails: coverage `failed`; no payload; one `source_error` omission with count `1`.
- Runtime validation must enforce the closed four-field payload, non-negative integer values (booleans rejected), and the arithmetic invariant. Unknown schema IDs/versions must be rejected.

## Current-code compatibility findings (reviewed 2026-12-29)

The existing implementation is intentionally v1-only:

- `custom_components/github_reporter/report.py` defines one v1 schema ID/version, one v1 source allowlist, and a v1-only validator/serializer.
- `report_builder.py` and `services.py` currently construct and return only Core-metadata schema-v1 reports.
- `github_upload.py` validates through the v1 serializer and currently hardcodes the `/v1/` date-partition path.

Therefore the earlier phrase “schema-version agnostic at the transport layer” must not be read as a description of current behavior. Before v2 can be uploaded, the implementation must add explicit exact-version dispatch and derive the path version from the validated document. Existing v1 reports must continue to validate and serialize unchanged, and their current `/v1/` paths must remain unchanged. No migration, overwrite, or automatic retry is part of this proposal.

## Schema and compatibility work required before implementation

1. Add a v2 JSON Schema and runtime validator while preserving v1 validation.
2. Dispatch validation/serialization by exact schema ID/version; reject unknown versions.
3. Permit the new source ID only in v2 and only with the exact four-count payload.
4. Define v2 coverage and omission semantics; reject missing, duplicate, extra, negative, boolean, non-integer, or inconsistent counts.
5. Add a single schema dispatcher that selects the exact v1 or v2 validator/serializer by both schema ID and version. The upload service must call this dispatcher before any network request; unknown or mismatched versions fail closed.
6. Keep upload create-only. Derive the date-partitioned path segment from the validated schema version (`v1` for existing reports, `v2` for v2); preserve the existing v1 path exactly. Do not overwrite, migrate, or silently reserialize stored v1 reports.
7. Add service input validation and make the opt-in default false.
8. Add unit tests for opt-out (proves neither count preflight nor state enumeration occurs), opt-in counts, zero states, unavailable/unknown boundaries, enumeration failure, over-limit behavior, malicious objects, and no leakage of IDs/names/attributes/state values.
9. Add regression tests proving v1 validation, serialization, and `/v1/` upload paths remain byte/behavior compatible; add v2 validation and `/v2/` path tests, including rejection before network access for unknown/mismatched schema versions.
10. Run the full CI matrix on HA Core 2026.11.0 and 2026.12.4 plus Home Assistant and HACS validation.
11. Document the exact data collected and the per-report opt-in before any user-side live validation.

## Explicit non-goals

No per-domain breakdown, integration attribution, entity/device identifiers, names, values, attributes, registry joins, user-selected entity export, logs, Recorder/history, health scoring, repair suggestions, or automatic remediation. This is a narrow aggregate diagnostic only.


## Design decision reconciliation — 2026-12-29

The reviewed baseline selects schema v2 for all newly generated reports, including opt-out reports where entity-health coverage is `disabled`. Existing v1 reports remain valid and retain `/v1/` upload paths. Exact `(schema_id, schema_version)` dispatch is required. The 20,000-state cap is benchmark-validated on both supported Core versions. The v2 builder, collector, service opt-in, validator, and upload routing are implemented on draft PR #8; live Home Assistant collection and report upload remain separate actions and are not authorized by this design document.

See [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md) and [`schemas/report-v2.schema.json`](schemas/report-v2.schema.json) for the consolidated contract and structural schema.
