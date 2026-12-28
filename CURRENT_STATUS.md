# Current project status

**Last reconciled:** 2026-12-28. Recheck live GitHub before relying on this snapshot.

## Repository
- Repository: https://github.com/kraroed/home-assistant-github-reporter
- Visibility: private; default branch: main.
- Handbook PR #1: https://github.com/kraroed/home-assistant-github-reporter/pull/1 — open, draft, unmerged.
- Implementation branch: `feature/integration-foundation`, stacked on `docs/project-handbook`.
- Implementation PR #2: https://github.com/kraroed/home-assistant-github-reporter/pull/2 — open, draft, unmerged; stacked on PR #1.
- No release or live HA installation has been performed.

## Current milestone
Phase 2 — initial integration foundation implemented; code-level CI gates passed. Live Home Assistant validation remains outstanding.

### Implemented in `feature/integration-foundation`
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

### Explicitly not implemented
- No Home Assistant data collection or report schema.
- No report generation, JSON/Markdown serialization, redaction pipeline, or GitHub Contents write client.
- No upload service, schedule, retries, upload history, entities, or dashboard.
- No token reauthentication flow yet; add when runtime GitHub operations are implemented.
- No public-repository support.
- No minimum supported Home Assistant version has been declared.

## Evidence categories
- **Specified:** behavior documented.
- **Implemented:** code exists in a named commit.
- **Automated-tested:** tests cover behavior.
- **CI-passed:** exact commit passed named CI jobs.
- **Installed:** user installed an identified version/commit.
- **Live-confirmed:** user verified behavior in their Home Assistant instance.

The code foundation at `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` is **implemented and automated-tested**. The latest verified PR head `dcef13938bbfd2f62906b2823fbc5f575f263126` passed all 24 Python tests and hassfest in exact-head CI run `52381459661`. HACS validation was skipped because the repository is private. CI used Python 3.14.11 and the test plugin installed Home Assistant 2026.10.4; compatibility with the user's Home Assistant 2026.12.0 instance remains unverified. Subsequent branch changes in this cycle are documentation-only. The integration is not installed or live-confirmed.

## Current decisions
- Home Assistant-only product boundary; RustGIS and unrelated projects are out of scope.
- One config entry per private GitHub repository destination.
- Fine-grained PAT restricted to selected repository, Contents: write.
- Token stored in config-entry data; optional destination preferences in options.
- Manual reporting first; no upload until a future explicit user action.
- Setup validates GitHub repository metadata only; startup does not contact GitHub.
- No automatic HA repairs/control or arbitrary GitHub issue/PR/code/release operations.

## Open decisions
- Minimum supported HA Core and Python versions.
- Reauthentication/reconfiguration UX and credential rotation.
- Versioned report schema and deterministic report naming.
- First report source contract and privacy allowlist.
- Redaction behavior, payload caps, upload-history retention, and idempotency.
- GitHub Contents API write behavior and conflict/rate-limit policy.
- HACS brand submission and public Marketplace eligibility.

## Validation status
- Repository and PR #1: verified.
- PR #2: open, draft, unmerged; based on PR #1's handbook branch.
- Python tests: 24 passed on verified PR head `dcef13938bbfd2f62906b2823fbc5f575f263126`, run `52381459661`.
- Home Assistant hassfest: passed on the same exact PR head/run.
- HACS: deferred until the repository is public; upstream HACS action rejects private repositories.
- Live Home Assistant installation/configuration/runtime validation: not performed.
