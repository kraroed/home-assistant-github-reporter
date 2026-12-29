# Home Assistant report schemas — v1 implemented; v2 design

**Status:** normative design contract. The isolated runtime validator and deterministic serializer are implemented; report collection and upload are not implemented.

Machine-readable schema: [`docs/schemas/report-v1.schema.json`](schemas/report-v1.schema.json), JSON Schema draft 2020-12.

## Purpose and compatibility

Schema v1 is the smallest useful report contract for validating the end-to-end reporting pipeline without exporting household diagnostics. It is JSON-only. The fixed identifier is:

```text
urn:github:kraroed:home-assistant-github-reporter:report:1
```

The `schema_version` is the JSON number `1`. Under JSON Schema Draft 2020-12, `type: integer` includes mathematically integral JSON numbers such as `1.0`; booleans and non-integral numbers are not valid versions. Consumers must reject an unknown identifier or version rather than guessing. A breaking change to field meaning, required fields, allowed values, or privacy boundary requires a new schema version. Additive fields are not implicitly compatible: v1 objects are closed and reject unknown properties.

## Allowed document

The root object contains exactly these required properties:

| Property | Type | Privacy classification | Rule |
|---|---|---|---|
| `schema_id` | string | Public contract metadata | Exact fixed identifier above |
| `schema_version` | integer | Public contract metadata | Exactly `1` |
| `report_id` | string | Pseudonymous per-report identifier | Random UUIDv4; never a stable installation ID |
| `generated_at` | string | Operational metadata | RFC 3339 UTC timestamp ending in `Z` |
| `home_assistant` | object | Software-version metadata | Only `core_version` |
| `reporter` | object | Software-version metadata | Only `integration_version` |
| `source_coverage` | array | Operational metadata | Bounded fixed source IDs and controlled statuses |
| `omissions` | array | Aggregate operational metadata | Bounded source ID, reason code, and count only |

Both nested version objects contain exactly one required version string. Version strings are limited to 64 ASCII characters matching the JSON Schema pattern; no install paths, host names, or build environment details are included.

### Source coverage

V1 permits only the source ID `core_metadata`. It reports the state of that source using exactly one of:

- `collected`
- `disabled`
- `unavailable`
- `failed`

The coverage record has exactly `source_id` and `status`. V1 does not contain a general-purpose source payload or a free-form error message. A future source must be deliberately added through a reviewed schema change; providers cannot invent source identifiers.

### Omission metadata

Each omission record contains exactly:
- `source_id`: the fixed source ID `core_metadata`;
- `reason`: one of `record_limit`, `payload_limit`, `invalid_value`, `field_not_allowlisted`, `source_error`, or `source_unavailable`;
- `count`: an integer from 1 through 1,000,000.

Omission records do not include field names, original values, exception text, or arbitrary descriptions. The list may be empty. The implementation must combine duplicate `(source_id, reason)` pairs rather than emitting ambiguous duplicates.

## Explicitly excluded data

V1 does not contain and must not derive:
- Entity IDs, entity names, friendly names, state values, attributes, device IDs, registry IDs, area names, or user-authored labels.
- User/account names, email addresses, street or postal addresses, precise/approximate location, coordinates, IP/MAC addresses, or network identifiers.
- Raw YAML/configuration, secrets, credentials, tokens, authorization headers, environment variables, filesystem paths, or URLs containing credentials.
- Logs, stack traces, event payloads, recorder/history contents, screenshots, backups, or arbitrary file contents.
- Arbitrary integration data, raw Home Assistant objects, exception messages, user text, or custom key/value maps.

The schema has no free-text field. Do not add an `extra`, `metadata`, `attributes`, or extension dictionary to work around this boundary.

## Bounds

- Maximum serialized document: **262,144 bytes (256 KiB)**, measured after UTF-8 encoding.
- Maximum source coverage records: 32 (v1 currently allows one source ID).
- Maximum omission records: 64.
- Maximum version string: 64 ASCII characters.
- Omission count: 1–1,000,000.
- Exactly one coverage record per source ID.
- At most one omission record per `(source_id, reason)` pair.

The byte ceiling is an implementation-level invariant in addition to JSON Schema validation. Validate before upload. Do not truncate serialized JSON bytes because that would produce an invalid document. If a valid report cannot fit, reduce bounded inputs before serialization and accurately report omissions; if it still cannot fit, fail closed and do not upload.

## Construction and serialization rules

1. Construct a typed report model from individually approved values. Never serialize a Home Assistant object, arbitrary provider dictionary, config entry, registry object, or API response directly.
2. Reject unknown keys, missing required keys, unsupported values, invalid types, duplicate source IDs, duplicate omission pairs, and values outside bounds. Do not silently preserve, coerce, or drop unexpected input.
3. Do not accept arbitrary Python objects, bytes, NaN, infinity, or custom serializer fallbacks.
4. Emit deterministic UTF-8 JSON with no byte-order mark, compact separators, stable key ordering, and no non-finite numbers.
5. Measure the final encoded UTF-8 bytes and enforce the 262,144-byte maximum.
6. Any future text-bearing provider requires its own privacy review and must pass through the common allowlist/redaction pipeline before serialization. Regex redaction alone is not proof of anonymity.
7. A validation, redaction, or size failure prevents upload. No partial/invalid report may be uploaded or recorded as successful.
8. Do not log rejected raw values. Safe diagnostics may report only controlled error codes and bounded counts.

## Example

This example is synthetic and contains no installation-specific values:

```json
{
  "schema_id": "urn:github:kraroed:home-assistant-github-reporter:report:1",
  "schema_version": 1,
  "report_id": "8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71",
  "generated_at": "2026-12-28T20:00:00Z",
  "home_assistant": {
    "core_version": "2026.12.0"
  },
  "reporter": {
    "integration_version": "0.1.0"
  },
  "source_coverage": [
    {
      "source_id": "core_metadata",
      "status": "collected"
    }
  ],
  "omissions": []
}
```

## Required tests

See [`docs/TESTING.md`](TESTING.md). At minimum test:
- Valid minimal document and each allowed coverage status.
- Every omission reason and count boundary.
- Unknown fields at every nesting level and unknown enum values.
- Duplicate source IDs and duplicate omission pairs.
- Missing/null/wrong-type fields, invalid UUIDv4, and non-UTC timestamps.
- Oversized strings/arrays/counts and final UTF-8 byte-size boundary.
- Secret-like values and prohibited identifiers injected into attempted extension fields.
- Non-finite numbers, bytes, custom objects, and implicit coercion attempts.
- Proof that invalid/oversized reports never reach the GitHub client.

## Change control

A new source, field, or output format is not authorized merely because it is technically easy to collect. Update this contract, JSON Schema, ADRs, security/privacy model, source catalog, checklist, and adversarial tests in the same change. Explain its privacy classification and user-visible opt-in behavior. Keep schema v1 closed.


## Schema v2 design contract (not implemented)

Schema v1 above remains the implemented, closed contract. The proposed v2 envelope is specified separately in [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md), with a machine-readable structural schema at [`schemas/report-v2.schema.json`](schemas/report-v2.schema.json). V2 uses exact schema-ID/version dispatch, adds only the optional aggregate `entity_health_summary` payload, and requires exactly ordered `core_metadata` plus `entity_health_summary` coverage records. All newly generated reports are proposed to use v2, even when the per-report opt-in is false; in that case coverage is `disabled` and there is no payload or omission. Existing v1 documents remain valid and retain their `/v1/` upload paths. V2 is not implemented; do not describe its schema, service input, or collector as runtime functionality. The 20,000-state cap remains provisional pending benchmark acceptance.
