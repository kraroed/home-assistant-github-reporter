# Architecture

**Status:** proposed design. No production implementation exists yet.

## Component boundaries

1. **Config flow / destination registry**
   - Creates and edits Home Assistant reporting destinations.
   - Stores repository owner/name, branch, report path, enabled state, and credential reference.
   - Must not upload diagnostic data merely because a destination is configured.
2. **Credential provider**
   - Supplies a token only to the GitHub API client at request time.
   - Does not expose token values to entities, diagnostics, logs, report providers, or templates.
3. **Profile manager**
   - Associates one destination with a Home Assistant-specific report profile: selected sources, schedule, output formats, limits, and privacy options.
   - Multiple profiles remain limited to Home Assistant data.
4. **Source providers**
   - Collect bounded, documented data through supported Home Assistant APIs.
   - Each provider declares schema/version, fields, limits, omissions, and privacy classification.
   - Optional custom-integration adapters are opt-in and cannot bypass the common validation/redaction pipeline.
5. **Report pipeline**
   - Collect -> normalize -> validate -> redact -> apply limits -> serialize JSON/Markdown -> calculate content hash.
   - Never send raw provider objects directly to GitHub.
6. **GitHub transport**
   - HTTPS GitHub API client with strict host/path validation, bounded timeouts, rate-limit handling, and least-privilege writes.
   - Initial target is GitHub.com. Enterprise hosts require a separate design and validation.
7. **Delivery manager**
   - Handles manual/scheduled/event-triggered requests, per-destination serialization, retry/backoff, duplicate suppression, and bounded local history.
   - GitHub failures are contained and cannot block HA startup or coordinator updates.
8. **HA interface**
   - Exposes clear destination/report status and explicit user-triggered actions.
   - No arbitrary shell, file browsing, or service execution.

## Data flow

1. User configures a destination and credential.
2. User explicitly enables one or more report profiles.
3. A manual action, configured schedule, or approved event trigger requests a report.
4. Providers collect only enabled sources.
5. Common pipeline validates schema, redacts, caps payload, and records omissions/coverage.
6. User-selected destination receives only the final serialized report.
7. Delivery outcome is recorded locally without storing credential material.
8. User can inspect report status and upload history.

## Isolation and lifecycle
- No network call during import, integration setup, or HA startup unless the user explicitly triggers connection validation.
- Background jobs must be cancellable on unload and must not outlive config-entry lifecycle.
- Use HA-supported async APIs; never block the event loop with synchronous network or file operations.
- Bound concurrency per destination and avoid parallel writes to the same path.
- Separate collection failures from upload failures in the result model.
- Keep a failed upload retryable without recollecting sensitive data unnecessarily; define whether a sanitized payload may be retained locally and cap its retention before implementation.

## Report contract (proposed)
A versioned envelope should contain:
- schema identifier and version;
- report ID and generated timestamp;
- Home Assistant version/platform metadata where available;
- reporter integration version;
- source coverage (collected, unavailable, disabled, failed);
- bounded source sections with source-specific versions;
- omission/truncation counts and reasons;
- redaction summary that does not reveal removed secret values.

Avoid user names, addresses, precise location, credentials, raw config, arbitrary entity IDs, and raw attribute values by default. Any future exception requires an explicit source-specific privacy review and user-facing explanation.

## GitHub write model
- Start with the repository Contents API for one deterministic report path.
- Grant only the minimum contents write permission needed for the selected repository.
- Do not request Actions, administration, workflows, issues, pull requests, or metadata write permissions.
- Avoid creating branches, commits to application source, issues, PRs, or releases.
- Use a dedicated report directory and predictable naming/versioning.
- Validate owner/repository/branch/path from trusted configuration; never accept arbitrary URL/host values from report payloads.

## Decisions still required
- GitHub App vs fine-grained personal access token.
- Credential scope and whether credentials are per destination or shared across selected repositories.
- Exact supported HA/Core/Python versions.
- Whether the first upload creates a date-partitioned file or updates a rolling latest report.
- Local sanitized payload retention and delivery-history retention.
- Schedule model and event sources.
- Whether JSON-only is sufficient for the first vertical slice or Markdown is required from day one.
