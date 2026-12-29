# Home Assistant data source catalog

This catalog distinguishes candidates from supported/implemented sources. A source is not approved merely because an internal value is technically readable.

## Status vocabulary
- **Candidate:** possible source; API, semantics, and privacy review remain.
- **Specified:** contract and limits documented.
- **Implemented:** provider exists in a named commit.
- **Tested:** automated tests cover provider and privacy boundary.
- **Live-confirmed:** user verified in a real HA installation.

The Core-metadata source is **Implemented** and **Live-confirmed**. All other source groups remain **Candidate** unless explicitly updated below. The aggregate entity-health proposal is **Specified** only; it is not implemented or live-confirmed.

## Candidate source groups

| Source group | Candidate fields | Default privacy posture | Key restrictions |
|---|---|---|---|
| Core/platform | Core version; OS/Supervisor versions and update states when exposed through supported HA interfaces | Aggregate metadata | No host shell, private Supervisor endpoints, or secrets |
| Integration lifecycle | Integration domain, setup state, bounded error category/count | Aggregate | No config-entry data/options, credentials, or arbitrary exception dumps |
| Entities | Counts by domain/state; unavailable/unknown totals | Aggregate | No full entity registry export or unrestricted attributes |
| Selected entities | User-selected entity state/allowlisted metadata | Disabled by default | Explicit selection and field-by-field disclosure; avoid names/values that expose household details |
| Automations/scripts | Counts and selected status/error summaries | Aggregate | No trace dumps, action payloads, templates, or execution/control |
| Devices/services | Counts and selected integration/domain summaries | Aggregate | No device identifiers, serial numbers, network details, or control |
| Backups | Availability/last-success summary where supported | Aggregate | No backup contents, paths, encryption keys, or download URLs |
| Recorder | Health/availability/size indicators if stable supported API exists | Aggregate | No database access, SQL dump, or history export |
| Lifecycle events | Startup/restart/integration recovery timestamps and categories | Minimal metadata | Bounded history; timestamps can reveal activity patterns |
| Custom integration adapters | Explicit provider-defined diagnostic summary | Disabled until user enables adapter | Common schema, limits, redaction and review cannot be bypassed |

## First diagnostic source proposal
The Core-metadata-only pipeline is now implemented and live-confirmed. The next proposed source is the narrow, per-report opt-in `entity_health_summary`, specified in [`ENTITY_HEALTH_SUMMARY_SOURCE.md`](ENTITY_HEALTH_SUMMARY_SOURCE.md). It would report only total/unavailable/unknown/other counts, without domain or entity identifiers, names, values, or attributes. It is **not implemented**; schema v1 remains unchanged. The provisional design proposes a 20,000-state cap with count-only preflight before enumeration; this limit is not benchmark-validated. A reviewed schema-v2 contract and v1 compatibility plan are required before coding.

Do not implement Supervisor/OS details until the supported interface and compatibility behavior are confirmed. Do not claim that all platform fields are always available.

## Provider contract requirements
Before a source becomes supported, document:
1. Stable HA API/interface used and supported versions.
2. Exact fields collected and field types.
3. User-facing enable/disable behavior.
4. Record/string/payload limits.
5. Privacy classification and redaction behavior.
6. Missing/unavailable/error behavior.
7. Tests including malicious/malformed values.
8. Whether source identifiers can reveal household or personal details.
9. Live validation method and evidence required.

## Exclusions
No full HA state dump, full config/YAML, secrets, arbitrary files, raw Recorder database/history, full logs, unrestricted entity attributes, trace payloads, or credentials.


## Schema v2 decision — 2026-12-29

`entity_health_summary` remains **Specified / proposed only**, not implemented or live-confirmed. The reviewed contract is [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md); the structural schema proposal is [`schemas/report-v2.schema.json`](schemas/report-v2.schema.json). All new reports are proposed to use schema v2, with the entity-health source disabled by default on each invocation. V1 validation and `/v1/` upload compatibility must remain intact. The 20,000-state limit is provisional pending benchmarks on both supported Core versions. No other candidate source is promoted by this decision.
