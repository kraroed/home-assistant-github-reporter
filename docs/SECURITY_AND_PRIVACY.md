# Security and privacy model

**Status:** baseline requirements; threat model and implementation review are pending.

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
- GitHub's Contents create/update endpoint documents Contents repository permission: write as sufficient for fine-grained tokens. Do not request Workflows permission because the integration must never edit workflow files.\n- The read-only repository metadata response's `permissions.push` field describes the authenticated account's repository permission, not the fine-grained token's Contents scope. The initial config flow cannot prove the token has Contents: write without performing a write. The first explicitly requested report upload must handle insufficient token scope safely.
- Do not request administration, workflow, issue, pull request, code-management, or release permissions.
- Store credentials in Home Assistant config-entry `data`, not options; verify actual persistence and reauthentication behavior against supported HA versions.
- Never expose credentials in entity attributes, config-entry titles, diagnostics, logs, exceptions, reports, URLs, or screenshots.
- Provide clear revocation/reconfiguration instructions and handle revoked/expired credentials safely.
- Never silently fall back to a broader token or alternate account.

## Collection requirements
- Explicit source and field allowlists; source providers cannot return unrestricted HA objects for direct serialization.
- No unrestricted state dumps, full YAML/config exports, secrets files, arbitrary filesystem reads, raw log archives, or full Recorder database/history.
- Bound entity counts, event windows, log samples, strings, report size, and collection duration.
- Avoid personally identifying entity/device names and user-authored labels unless specifically enabled and clearly disclosed.
- Default reports should use aggregate counts and stable non-identifying source labels.
- Record unavailable/disabled/failed sources and truncation without inventing values.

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
