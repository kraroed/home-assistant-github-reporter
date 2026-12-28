# Roadmap

This is a quality-gated roadmap, not a deadline commitment. Each phase advances only after its acceptance checks pass.

## Phase 0 — Project handbook and scope
**Status:** documentation foundation prepared in draft PR #1.

## Phase 1 — Architecture and security decisions
**Status:** initial decisions recorded; version support, schema, and full threat model remain open.

## Phase 2 — Integration foundation
**Status:** initial implementation is in place on `feature/integration-foundation`. Code commit `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` passed 24 Python tests and hassfest in run `52380728107`. HACS validation is skipped while the repository is private. Live HA installation remains a separate gate.

- Custom integration manifest and config flow.
- Password-masked fine-grained token input.
- Read-only private repository metadata and account-level push-access validation.
- Options for branch and dedicated report directory.
- No startup request and no report upload.
- 24 automated tests and hassfest pass on the validated code commit.
- HACS metadata exists; upstream HACS validation is deferred until the repository is public.

**Remaining acceptance:** rerun checks on the latest documentation-reconciled PR head; validate installation/configuration on the user's HA OS without an unintended report upload.

## Phase 3 — Minimal reporting pipeline
**Goal:** publish one minimal, sanitized Home Assistant system report to a private test repository.

- Versioned JSON envelope and Markdown summary.
- First bounded source provider and field allowlist.
- Redaction and size caps.
- GitHub Contents API upload, deterministic path, verification and bounded local history.

**Acceptance:** positive and negative API tests, privacy fixtures, exact-commit CI, and explicit user validation in HA.

## Phase 4 — Reliability and multiple profiles
**Goal:** make reporting robust and manageable.

- Multiple destinations/profiles, manual trigger, later schedule/event triggers.
- Rate limits, API failures, offline startup, unload cancellation, idempotency.

## Phase 5 — Home Assistant source expansion
**Goal:** add useful sources one at a time with documented API and privacy contracts.

## Phase 6 — Usability and operations
**Goal:** clear status, diagnostics, upload history, and optional Lovelace companion only if justified.

## Phase 7 — Release readiness
**Goal:** publish only after reproducible quality and privacy gates, live installation tests, and explicit user approval.


## Phase 3 — typed Core metadata report construction (PR #5)
**Status:** pure schema-v1 report factory and focused tests implemented on `feature/core-metadata-report-builder`, stacked on PR #4. Exact-head CI is pending.

- Factory accepts only explicit Core/integration version strings; no raw Home Assistant objects or arbitrary dictionaries.
- Constructs the fixed v1 allowlist, fresh UUIDv4, UTC timestamp, and validates before returning.
- No HA runtime adapter, setup wiring, collection, scheduler, GitHub write client, or upload is included.
- Acceptance still requires exact-head Python tests and hassfest, then a separately reviewed metadata adapter and user-approved live HA validation.


### Runtime metadata adapter follow-up (PR #5)
The pure report factory is now paired with a narrow Home Assistant adapter that reads only Core version and this integration's manifest-backed version, then passes those scalars to the factory. It remains disconnected from integration startup, data collection, scheduling, and GitHub writes. Exact-head CI is pending; live HA verification remains a separate user-approved gate.
