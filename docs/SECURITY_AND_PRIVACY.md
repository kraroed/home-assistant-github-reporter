## Schema v2 design boundary — 2026-12-29 (not implemented)

The reviewed proposal is consolidated in [`REPORT_SCHEMA_V2_DESIGN.md`](REPORT_SCHEMA_V2_DESIGN.md). New reports are proposed to use v2 with per-report entity-health opt-in defaulting false. Disabled means no preflight or enumeration. If enabled, only four aggregate counts are exposed; no identifiers, names, domains, values, attributes, registry/device/context/timestamp data, history, or logs may be accessed or emitted. Exact schema-ID/version dispatch must validate before network access; v1 behavior and `/v1/` paths remain compatible. The 20,000-state cap is provisional and must be benchmarked before implementation acceptance. No v2 code or HA runtime behavior exists.

> **Current implementation and proposal status — 2026-12-29:** The schema-v1 Core-metadata reporting pipeline and manual GitHub upload are implemented; the user has confirmed Marketplace installation/configuration, local report generation, and one successful upload independently verified in the private destination. The one-time upload authorization is consumed; no additional upload or private-repository write is authorized without fresh explicit approval. The aggregate `entity_health_summary` described below is a **proposal only**, not a collector or schema-v2 implementation. It is opt-in per report (default off), emits only four aggregate counts, and excludes all entity identifiers, names, domains, values, attributes, registry/device data, timestamps, context, history, and logs. Its provisional 20,000-state cap requires count-only preflight before enumeration; the cap is not yet benchmark-validated. Schema v1 remains unchanged. The current validator/serializer and upload path support v1 only; `github_upload.py` hardcodes the `/v1/` path. A future v2 implementation must add exact schema-ID/version dispatch, validate before network access, derive the versioned path from the validated report, and preserve v1 behavior and existing paths. No HA runtime change/restart is authorized.

## Proposed aggregate entity-health source (not implemented)
A narrowly scoped `entity_health_summary` is proposed for a future schema v2. It would be opt-in on each report-generation invocation (default off) and expose only total, unavailable, unknown, and other entity counts. It must not export entity IDs, names, domains, values, attributes, registry/device data, timestamps, context, Recorder/history, or logs. Collection would read only the state scalar from Home Assistant's state-machine API and discard per-entity references after aggregation. The proposal and compatibility/test requirements are documented in `docs/ENTITY_HEALTH_SUMMARY_SOURCE.md`. Schema v1 remains unchanged; no collection implementation is claimed.

# Security and privacy model

**Status:** baseline requirements and report schema v1 contract specified; isolated validator/serializer and schema tests implemented on PR #4. Collection, text redaction for future text-bearing sources, and GitHub transport remain pending.

## Assets to protect
- GitHub credentials and repository access.
- Home Assistant configuration and secrets.
- Entity, device, integration, automation, and household metadata.
- Diagnostic logs, event history, report files, and upload history.
- Integrity and availability of the Home Assistant installation.

## Trust boundaries
- Home Assistant runtime and config-entry storage.
- Source providers, including optional custom-integration adapters.
- Report normalization/redaction/serialization pipeline.
- GitHub API and selected repository.
- User-visible diagnostics and logs.

Treat provider output, entity names, integration metadata, API responses, and report content as untrusted data. A provider must not be able to bypass field allowlists, validation, redaction, payload caps, or destination validation.

## Credential requirements
- Initial design: fine-grained GitHub personal access token limited to the one selected repository and the minimum Contents permission needed to publish reports.
- GitHub's Contents create/update endpoint documents Contents repository permission: write as sufficient for fine-grained tokens. Do not request Workflows permission because the integration must never edit workflow files.
- The read-only repository metadata response's `permissions.push` field describes the authenticated account's repository permission, not the fine-grained token's Contents scope. The initial config flow cannot prove the token has Contents: write without performing a write. The first explicitly requested report upload must handle insufficient token scope safely.
- Do not request administration, workflow, issue, pull request, code-management, or release permissions.
- Store credentials in Home Assistant config-entry `data`, not options; verify actual persistence and reauthentication behavior against supported HA versions.
- Never expose credentials in entity attributes, config-entry titles, diagnostics, logs, exceptions, reports, URLs, or screenshots.
- Provide clear revocation/reconfiguration instructions and handle revoked/expired credentials safely.
- Never silently fall back to a broader token or alternate account.

## Schema-version and upload compatibility boundary

The live implementation currently supports schema v1 only. The upload module invokes the v1 serializer and constructs paths under `/v1/`; do not describe the current uploader as v2-capable or schema-version agnostic. Any future schema-v2 change must dispatch by the exact schema ID and version, validate before opening a network request, and derive the path segment from the validated version. Existing v1 validation, deterministic serialization, and `/v1/` destination paths must remain compatible. Unknown or mismatched versions must fail closed without network access. The create-only rule remains: no overwrite, migration, or automatic retry.

## Version 1 report allowlist

The normative contract is `docs/REPORT_SCHEMA.md` and `docs/schemas/report-v1.schema.json`. Schema v1 permits only the following data:
- `schema_id` and `schema_version`: fixed contract identity.
- `report_id`: random UUIDv4 generated for this report; not a stable installation identifier.
- `generated_at`: UTC timestamp.
- `home_assistant.core_version`: Home Assistant Core version string.
- `reporter.integration_version`: this integration's version string.
- `source_coverage[]`: fixed source ID plus one controlled status.
- `omissions[]`: fixed source ID, controlled omission reason, and bounded count.

Schema v1 has no free-text values, arbitrary dictionaries, user-controlled labels, raw source objects, or extension fields. All object levels reject unknown properties. The serialized UTF-8 JSON document must not exceed 256 KiB.

### Explicit default exclusions
Never include by default:
- Entity IDs, entity names, friendly names, state values, attributes, device IDs, registry IDs, area names, or user-authored labels.
- User/account names, email addresses, addresses, precise or approximate location, coordinates, network identifiers, or IP/MAC addresses.
- Raw YAML/configuration, secrets, credentials, tokens, authorization headers, environment variables, filesystem paths, or URLs containing credentials.
- Logs, stack traces, event payloads, recorder/history contents, screenshots, backups, or arbitrary file contents.
- Unreviewed integration-provided dictionaries, exception strings, or free-form text.

A future source cannot use a generic "metadata" object to bypass these exclusions. It must have a named, versioned contract with field-level classification, explicit user-facing selection, bounds, and adversarial tests.

## Collection requirements
- Explicit source and field allowlists; source providers cannot return unrestricted HA objects for direct serialization.
- No unrestricted state dumps, full YAML/config exports, secrets files, arbitrary filesystem reads, raw log archives, or full Recorder database/history.
- Bound entity counts, event windows, log samples, strings, report size, and collection duration.
- Avoid personally identifying entity/device names and user-authored labels unless specifically enabled and clearly disclosed.
- Default reports should use aggregate counts and stable non-identifying source labels.
- Record unavailable/disabled/failed sources and truncation without inventing values.

## Validation and serialization requirements
- Construct output from typed, allowlisted fields; do not serialize Home Assistant objects or arbitrary provider dictionaries. The current pure validator/serializer implements this closed schema boundary; it is not connected to a collector or uploader.
- Reject unknown keys, unknown enum values, invalid types, missing required fields, and invalid bounds. Do not silently preserve, coerce, or drop unknown input.
- Reject non-finite numbers and non-JSON Python values; schema v1 itself has no numeric measurement fields.
- Use deterministic UTF-8 JSON, no BOM, compact separators, stable key ordering, and no implicit custom-object serialization.
- Enforce collection/item limits before creating large intermediate structures and enforce the 256 KiB cap against final encoded UTF-8 bytes.
- Omission metadata may contain only an allowlisted source ID, a controlled reason code, and a bounded positive integer count. Never include raw values, free-form descriptions, or raw field names.
- Validation failure means no upload; never upload a partial or invalid document.
- Any redaction needed for a future text-bearing source must occur before serialization and must not log removed values. Regex redaction is not a guarantee of anonymity.

## Redaction
- Redact before writing any serialized artifact or sending to GitHub.
- Use Home Assistant's `async_redact_data` for the integration's own downloadable diagnostics, and maintain a separate report redaction/allowlist pipeline for uploaded diagnostic content.
- Include tests for common tokens, passwords, email addresses, IP/MAC addresses, UUIDs, coordinates, URLs with credentials, home paths, and secret-like values in nested strings.
- Never treat regex redaction as a guarantee of anonymity.
- Keep raw values out of redaction logs and summary metadata.
- Human review remains required, especially for any user-enabled identifiers or custom provider.

## Destination safety
- Prefer private repositories; private-only support for the first release remains a decision to settle before implementation.
- If public destinations are ever supported, require explicit acknowledgement of irreversible public disclosure risk before enabling uploads.
- Use GitHub.com HTTPS API initially; reject arbitrary API hosts and user-supplied URL destinations.
- Validate repository identity, branch, normalized relative report path, file size, and expected API response.
- Prevent path traversal, encoded traversal, branch/path confusion, and server-side request forgery.
- Do not allow report content to choose its own destination.
- Do not upload to a different repository if configured destination is unavailable.

## Failure and abuse cases
Test expired/revoked token, insufficient permission, repository deleted/renamed, visibility changes, API rate limit, 5xx, timeout, DNS/network loss, malformed API response, oversized payload, malicious provider data, redaction bypass attempts, duplicate triggers, clock changes, unload during upload, and repeated retry.
- Backoff must be bounded and jittered.
- Do not retry permanent auth/permission failures indefinitely.
- Prevent overlapping writes to the same target.
- Ensure upload failures never block HA startup or unrelated integrations.

## User transparency
Show selected sources, destination and visibility, schedule/trigger, last attempt, last success, failure reason in safe form, omitted/truncated sections, and report retention. Make it possible to disable reporting and revoke the token without losing unrelated HA functionality.

## Official implementation references
- [Home Assistant config entries](https://developers.home-assistant.io/docs/core/integration/config_entries/): credentials belong in config-entry `data`; optional settings belong in `options`; implement unload and reauthentication appropriately.
- [Home Assistant options flow](https://developers.home-assistant.io/docs/core/integration/options_flow/): use options for user-adjustable behavior and reload when needed.
- [Home Assistant diagnostics](https://developers.home-assistant.io/docs/core/integration/diagnostics/): use `async_redact_data` and test the actual exported diagnostic payload.
- [GitHub Contents API](https://docs.github.com/en/rest/repos/contents): fine-grained tokens require Contents: write for create/update; avoid Workflows permission.
- [GitHub fine-grained tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens): consider GitHub Apps for larger-scale automation; token lifecycle/expiry must be documented.


## Executable v1 validation boundary

The pure report module rejects unknown keys at every object level and accepts only exact allowlisted values. It does not accept arbitrary mappings, object serializers, free text, or unbounded provider data. Incoming JSON parsing rejects duplicate object keys. Serialization is deterministic UTF-8 JSON with non-finite numbers disabled and a final encoded-size check.

The validator does not itself collect, redact, or upload Home Assistant data. It is not wired into startup or a service. Callers must construct a report from approved typed values; future providers must not pass raw Home Assistant objects or arbitrary dictionaries. A failed validation/serialization raises a controlled validation exception and produces no serialized payload.

Tests must not include real credentials or household values. CI success is not live Home Assistant validation. The first Core metadata provider and any upload path require separate review and explicit user approval before live testing.
