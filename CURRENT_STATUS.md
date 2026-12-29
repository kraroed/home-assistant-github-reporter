# Current project status

**Last reconciled:** 2026-12-28. Recheck live GitHub before relying on this snapshot.

## Repository
- Repository: https://github.com/kraroed/home-assistant-github-reporter
- Visibility: private.
- Default branch: `main`.
- Repository was created by the user and was empty when inspected.
- Initial README commit on `main`: `f9e253b54b9f6c289f54f4c7e94b037c8bd8e66e`.
- Handbook branch: `docs/project-handbook`.
- Handbook PR: [#1 — Establish Home Assistant GitHub Reporter project handbook](https://github.com/kraroed/home-assistant-github-reporter/pull/1), open, draft, unmerged.
- The PR head advances with documentation reconciliation commits; the live PR page is the source of truth for its current SHA.
- PR #1 contains the living handbook, architecture decisions, architecture/security/data-source/testing docs, and MIT license; use the live PR page for exact file and commit totals.
- No integration implementation, config flow, GitHub API client, report collector, scheduler, automated tests, CI workflow, HACS validation, release, or live HA installation has been established yet.

## Current milestone
Documentation and architecture baseline is prepared in PR #1. Review the handbook and settle open architecture decisions before implementation.

## Evidence categories
Track these independently:
- **Specified:** documented intended behavior or architecture.
- **Implemented:** code exists in a named commit.
- **Automated-tested:** tests cover the behavior.
- **CI-passed:** exact commit passed named CI jobs.
- **Installed:** user installed an identified version/commit.
- **Live-confirmed:** user verified behavior in their Home Assistant instance.

Do not promote a feature to a later category without evidence.

## Current decisions
- Product scope is exclusively Home Assistant reporting to GitHub.
- Multiple destinations/profiles may be supported, but each reports Home Assistant data only.
- RustGIS and unrelated software projects are explicitly out of scope.
- Health Manager may be the first optional HA integration adapter; reporter must not depend on it.
- Reporting is opt-in, read-only, privacy-first, and failure-isolated.
- Prefer private repositories and least-privilege fine-grained credentials; first live validation is private-repository-only.
- Initial auth decision: fine-grained PAT scoped to one destination repository with Contents: write; this is provisional pending implementation testing.
- One config entry per repository destination; credentials in config-entry data, optional preferences in options.
- Manual report upload is the first vertical slice; scheduled/event-triggered upload comes later.
- No automatic HA repairs/control, GitHub issue/PR/code/release operations, or silent changes to report scope.
- No public release or merge without explicit user approval.

## Open questions for architecture review
- Minimum supported Home Assistant Core version and Python version.
- Whether private-only destinations should be enforced for the first public release or public destinations can be safely supported with explicit disclosure.
- Supported GitHub Enterprise hosts: default target should be GitHub.com unless separately justified.
- Exact first-party HA data providers and stable public APIs.
- Whether scheduled uploads use HA-supported coordinator/time helpers or a dedicated scheduler.
- Report retention and local upload-history bounds.
- Whether Markdown summaries are optional per profile or always paired with JSON.

## Validation status
- Repository existence/private visibility/default branch: verified via GitHub.
- PR #1 branch/commit/files: verified; draft PR remains unmerged.
- Automated tests: not implemented.
- CI: no workflow configured; validation not available yet.
- HACS/hassfest: not run.
- Live HA installation/configuration/runtime validation: not performed.
