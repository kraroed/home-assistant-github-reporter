# Proposed source: aggregate entity health summary

**Status: Proposed design only.** This document does not authorize or claim implementation. Schema v1 remains unchanged and continues to allow only `core_metadata`. No Home Assistant runtime changes, collection, upload, or private-repository writes are part of this design step.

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

- Use the Home Assistant Core state-machine read API `hass.states.async_all()` from the event loop.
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

- If state enumeration or counting fails, emit coverage status `failed`, no count payload, and a controlled `source_error` omission. Never include exception text.
- Establish and test a conservative maximum number of states to examine before implementation. If exceeded, fail this source closed with a controlled `record_limit` omission; do not return partial counts as if they were complete.
- Keep report payload under the existing 256 KiB limit and validate all counts as non-negative integers, rejecting booleans and overflow.
- Empty installations are valid: all four counts may be zero.
- Enforce the arithmetic invariant in both runtime validation and tests.

## Schema and compatibility work required before implementation

1. Add a v2 JSON Schema and runtime validator while preserving v1 validation.
2. Dispatch validation/serialization by exact schema ID/version; reject unknown versions.
3. Permit the new source ID only in v2 and only with the exact four-count payload.
4. Define v2 coverage and omission semantics; reject missing, duplicate, extra, negative, boolean, non-integer, or inconsistent counts.
5. Keep the upload service create-only and schema-version agnostic at the transport layer; it must validate either supported report version before any network request.
6. Add service input validation and make the opt-in default false.
7. Add unit tests for opt-out (proves no state enumeration), opt-in counts, zero states, unavailable/unknown boundaries, enumeration failure, over-limit behavior, malicious objects, and no leakage of IDs/names/attributes/state values.
8. Run the full CI matrix on HA Core 2026.11.0 and 2026.12.4 plus Home Assistant and HACS validation.
9. Document the exact data collected and the per-report opt-in before any user-side live validation.

## Explicit non-goals

No per-domain breakdown, integration attribution, entity/device identifiers, names, values, attributes, registry joins, user-selected entity export, logs, Recorder/history, health scoring, repair suggestions, or automatic remediation. This is a narrow aggregate diagnostic only.
