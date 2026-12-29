# Roadmap

## Authoritative roadmap checkpoint — 2026-12-29

The implementation phases through the current reporting pipeline are integrated on public `main`; PRs #1–#7 are merged. Current head: `aab32bb8155d9da2d051c7001c1cb26f85ee8dad`. Exact-head CI [52445250456](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52445250456) passed all four jobs: HACS validation, Home Assistant validation, and Python tests on HA Core 2026.11.0 and 2026.12.4. Marketplace installation, private destination configuration, schema-v1 local generation, and one manually authorized upload with independent GitHub verification are confirmed. The single upload approval is consumed; any further write to the private report repository requires fresh explicit approval.

**Current milestone: complete schema-v2 acceptance on draft PR #8.** Schema-v2 validation, report construction, typed aggregate collection, strict per-report opt-in, and fixed v1/v2 upload routing are implemented. The 20,000-state cap is benchmark-validated on both supported Core versions; over-cap preflight rejects 20,001 states without enumeration. Preserve schema-v1 compatibility. No live HA collection, runtime change/restart, report upload, release, catalog submission, or private report-repository write is authorized. Earlier phase notes below are historical snapshots and are superseded wherever they conflict with this checkpoint.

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

**Acceptance:** local service tests, privacy fixtures, exact-commit CI, and explicit user validation in HA.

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
**Status:** typed schema-v1 Core metadata factory and narrow HA metadata adapter implemented on `feature/core-metadata-report-builder`, stacked on PR #4. Exact-head Python tests and Home Assistant validation passed in run `52385808696`; HACS skipped because the repository is private.

- Factory accepts only explicit Core/integration version strings; no raw Home Assistant objects or arbitrary dictionaries.
- Constructs the fixed v1 allowlist, fresh UUIDv4, UTC timestamp, and validates before returning.
- A narrow HA runtime metadata adapter now reads only the Core and integration version scalars. It remains disconnected from setup, broad collection, scheduling, GitHub transport, and upload.
- Exact-head Python tests and hassfest are complete. Next: design an explicitly invoked local report-generation action; keep GitHub upload as a separate, later milestone. Live HA validation requires user approval.


### Runtime metadata adapter follow-up (PR #5)
The pure report factory is now paired with a narrow Home Assistant adapter that reads only Core version and this integration's manifest-backed version, then passes those scalars to the factory. It remains disconnected from integration startup, data collection, scheduling, and GitHub writes. Exact-head CI is pending; live HA verification remains a separate user-approved gate.


## Current Phase 3 status — PR #5
The typed Core metadata report builder and its narrow Home Assistant metadata adapter are implemented and exact-head CI-passed on `3aea05cdcc3e1e72e975e6e723883821a0e6ea06` (run `52385808696`). Python tests and Home Assistant validation passed; HACS was skipped because the repository is private. The adapter is not called at startup and does not collect broader HA data, schedule work, make network requests, or upload. The next design milestone is an explicit local report-generation action. GitHub upload remains a separate future design and approval gate.


## Test framework migration and compatibility gate — 2026-12-28
The legacy community pytest package has been replaced with Home Assistant's official version-matched `pytest-homeassistant`. Exact-head run `52388503976` on PR #5 head `8af0c855e35428ef0578d2bb679b35e7477b612d` passed both Core 2026.11.0 and 2026.12.4 Python test legs and Home Assistant validation. The workflow matches `habluetooth` to each Core release's manifest pin (7.1.2 and 7.2.1 respectively). HACS was skipped because the repository is private. Next: reconcile all living docs and PR metadata, verify the service API/lifecycle contracts, then implement the explicitly invoked local-only report action in a separate draft PR. No upload or live HA changes are included.


## Schema v2 implementation — approval received 2026-12-29
The user approved the consolidated schema-v2 design. Implementation is authorized on feature/schema-v2-validation, branched from d4b27aa64311f131bff416721627281b6ac2aa74. Begin with executable Draft 2020-12 schema meta-validation and positive/negative structural vectors using the installed date-time format checker. Subsequent gates remain runtime dispatch/validation, aggregate collector, explicit per-report opt-in service, upload version routing, v1 regression, and benchmark of the provisional 20,000-state cap on both supported Core versions. Approval does not authorize HA runtime changes/restart, real report uploads, PR merge, or release.



## Schema v2 runtime validator — implementation in progress
The user approved the consolidated schema-v2 design. PR #8 now contains the executable structural schema validation gate and a separate runtime v2 validator. The shared report API dispatches only exact supported schema identity/version pairs, preserves the existing v1 validator path, and applies v2 closed-envelope, ordered coverage, conditional payload/omission, strict integer count, arithmetic, and provisional cap checks. Runtime tests include v1 serialization byte compatibility. Exact-head CI for the runtime validator commit is pending. Next gates: inspect CI outcomes, then implement v2 report construction and the typed aggregate collector, explicit per-report opt-in service, version-aware upload path, and two-Core benchmark. No HA runtime changes or real uploads are authorized.


## V2 report construction and aggregate collection — implementation slice
PR #8 now adds a separate v2 builder, a closed typed aggregate collector, and a strict per-report opt-in (default false). The collector preflights the tracked-state count, refuses over-cap enumeration, reads only the state scalar, and discards partial counts on any failure. Automated tests cover typed outcome mapping, privacy boundaries, zero/mixed states, malformed/mismatched enumeration, and service input validation. Exact-head CI for this slice remains pending. Next: fixed v1/v2 upload routing, then two-Core benchmarking before finalizing the provisional cap.


## V2 upload routing and CI checkpoint — 2026-12-29
The v2 builder, typed collector, per-report opt-in, and fixed v1/v2 upload routing are implemented on draft PR #8. Exact-head run [52452010137](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452010137) passed all four jobs on `b0a1e470469cb320c70222f721d4a63c2d3a0a9a`. The two-Core benchmark run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412) passed both Core versions; the measured 20,000-state end-to-end medians were 1.582 ms and 1.586 ms, and both 20,001 no-enumeration checks passed. Retain 20,000 as benchmark-validated.


## Two-Core benchmark harness — ready for manual execution
A dedicated manual-dispatch benchmark job in the existing CI workflow now benchmarks the real Home Assistant StateMachine on both supported Core pins. It records raw timing repetitions and memory artifacts without fixed performance thresholds, and verifies the 20,001 no-enumeration path. Ordinary CI skips this benchmark. The workflow must complete and its artifacts be reviewed before cap finalization.
