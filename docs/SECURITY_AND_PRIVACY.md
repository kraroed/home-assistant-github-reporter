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
- Prefer a fine-grained GitHub credential limited to explicitly selected repositories.
- Request only report-content write access required by the chosen API.
- Never request administration, workflow, issue, pull request, code-management, or release permissions.
- Store credentials using supported Home Assistant config-entry/options facilities; verify actual persistence/security semantics before implementation.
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
- Include tests for common tokens, passwords, email addresses, IP/MAC addresses, UUIDs, coordinates, URLs with credentials, home paths, and secret-like values in nested strings.
- Never treat regex redaction as a guarantee of anonymity.
- Keep raw values out of redaction logs and summary metadata.
- Human review remains required, especially for any user-enabled identifiers or custom provider.

## Destination safety
- Prefer private repositories.
- Public repositories require explicit acknowledgement of irreversible public disclosure risk before enabling uploads.
- Use GitHub.com HTTPS API initially; reject arbitrary API hosts and user-supplied URL destinations.
- Validate repository identity, branch, normalized relative report path, file size, and expected API response.
- Prevent path traversal, encoded traversal, branch/path confusion, and server-side request forgery.
- Do not allow report content to choose its own destination.
- Do not upload to a different repository if configured destination is unavailable.

## Failure and abuse cases
Test expired/revoked token, insufficient permission, repository deleted/renamed, public/private visibility changes, API rate limit, 5xx, timeout, DNS/network loss, malformed API response, oversized payload, malicious provider data, redaction bypass attempts, duplicate triggers, clock changes, unload during upload, and repeated retry.
- Backoff must be bounded and jittered.
- Do not retry permanent auth/permission failures indefinitely.
- Prevent overlapping writes to the same target.
- Ensure upload failures never block HA startup or unrelated integrations.

## User transparency
Show selected sources, destination and visibility, schedule/trigger, last attempt, last success, failure reason in safe form, omitted/truncated sections, and report retention. Make it possible to disable reporting and revoke the token without losing unrelated HA functionality.
