# Current project status

**Last reconciled:** 2026-12-28. Recheck live GitHub before relying on this snapshot.

## Repository
- Repository: https://github.com/kraroed/home-assistant-github-reporter
- Visibility: private; default branch: main.
- Handbook PR #1: https://github.com/kraroed/home-assistant-github-reporter/pull/1 — open, draft, unmerged.
- Integration foundation PR #2: https://github.com/kraroed/home-assistant-github-reporter/pull/2 — open, draft, unmerged; `feature/integration-foundation` stacked on `docs/project-handbook`.
- Report contract documentation branch: `docs/report-schema-v1`, based on the exact PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b`.
- No release or live HA installation has been performed.

## Current milestone
Phase 3 — versioned report contract and privacy boundary documented. No report collector, serializer, or upload path is implemented.

### Foundation implemented in `feature/integration-foundation`
- Custom integration domain `github_reporter` with manifest and config flow enabled.
- User-initiated setup form for GitHub owner, private repository, and fine-grained token.
- Password-masked token input.
- Read-only GitHub repository metadata validation using Home Assistant's shared aiohttp session.
- Requires the configured repository to be private and API-reported account-level `permissions.push` to be true. This does not prove the token itself has Contents: write; the first actual upload must verify token scope.
- Config-entry data stores owner, repository, and token; options store branch and dedicated report directory.
- Branch and report-directory path validation.
- Integration setup/unload return the required boolean and make no outbound requests.
- HACS metadata and CI workflow for tests, hassfest, and HACS validation.
- Automated tests for API validation, unsafe paths, config flow, options flow, and startup network isolation.

### Report contract documented on `docs/report-schema-v1`
- JSON Schema draft 2020-12 document for report schema version 1.
- Fixed schema identifier and explicit top-level allowlist.
- Minimal Core/reporter version metadata, random report identifier, UTC timestamp, source coverage, and bounded omission counters.
- Closed objects (`additionalProperties: false`), controlled source/reason enums, field bounds, and 256 KiB serialized UTF-8 payload ceiling.
- No free-text fields, raw HA objects, entity/device identifiers, user labels, addresses, coordinates, configuration, logs, or arbitrary attributes.
- Unknown fields and invalid values are rejected; they are not silently copied or coerced.
- Contract and privacy tests are specified, but schema implementation and executable tests remain future work.

## Explicitly not implemented
- No Home Assistant data collection or report generation.
- No runtime JSON Schema validator, strict serializer, redaction implementation, or GitHub Contents write client.
- No upload service, schedule, retries, upload history, entities, or dashboard.
- No token reauthentication flow yet; add when runtime GitHub operations are implemented.
- No public-repository support.
- No minimum supported Home Assistant version has been declared.
- No live Home Assistant installation or runtime validation.

## Evidence categories
- **Specified:** behavior documented.
- **Implemented:** code exists in a named commit.
- **Automated-tested:** tests cover behavior.
- **CI-passed:** exact commit passed named CI jobs.
- **Installed:** user installed an identified version/commit.
- **Live-confirmed:** user verified behavior in their Home Assistant instance.

### Exact-head CI evidence
PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` passed workflow run `52381703725`:
- Python tests job `162023633700`: passed, including compile and pytest steps.
- Home Assistant validation job `162023634106`: passed.
- HACS validation job `162023635977`: skipped because the repository is private and the upstream HACS validator rejects private repositories. This is not a HACS pass.
- Overall workflow conclusion: success.

Earlier exact-head run `52381459661` also passed 24 Python tests and hassfest on `dcef13938bbfd2f62906b2823fbc5f575f263126`. CI used Python 3.14.11 and the test plugin resolved Home Assistant 2026.10.4; compatibility with the user's Home Assistant 2026.12.0 instance remains unverified.

## Current decisions
- Home Assistant-only product boundary; RustGIS and unrelated projects are out of scope.
- One config entry per private GitHub repository destination.
- Fine-grained PAT restricted to selected repository, Contents: write.
- Token stored in config-entry data; optional destination preferences in options.
- Manual reporting first; no upload until a future explicit user action.
- Setup validates GitHub repository metadata only; startup does not contact GitHub.
- Version 1 report is JSON-only and intentionally contains only minimal system metadata and bounded coverage/omission metadata.
- Schema v1 rejects unknown fields; no arbitrary extension maps or free text.
- No automatic HA repairs/control or arbitrary GitHub issue/PR/code/release operations.

## Open decisions
- Minimum supported HA Core and Python versions.
- First source additions after Core metadata and their individual privacy contracts.
- Whether Markdown is justified after the JSON contract is proven.
- Redaction behavior for any future text-bearing source, payload/history retention, and idempotency.
- GitHub Contents API write behavior and conflict/rate-limit policy.
- HACS brand submission and public Marketplace eligibility.

## Validation status
- PR #1: open, draft, unmerged.
- PR #2: open, draft, unmerged; exact-head CI passed as detailed above.
- HACS validation: skipped, not passed.
- Report schema: specified in documentation and a JSON Schema artifact on the report-contract branch; no executable implementation/tests yet.
- Live Home Assistant installation/configuration/runtime validation: not performed.
