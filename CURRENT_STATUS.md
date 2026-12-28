> **Current update — 2026-12-28:** PR #7's uploader implementation head `5866c6d36f314c10c4ef19e9d1b32e392c0848e4` passed exact-head run [52402635771](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52402635771): Home Assistant validation and Python tests on Core 2026.11.0 and 2026.12.4 passed; HACS was skipped because the repository is private. Follow-up documentation commits will be revalidated at their exact head. PRs #1–#7 remain open, draft, and unmerged. No live HA change or real GitHub report write has occurred.

# Current project status

> **Superseding update — 2026-12-28:** PR #6 head `7b7179926204229faef159b19e79122967228c1f` passed exact-head run `52391237345`. Home Assistant validation, HA 2026.11.0 tests, and HA 2026.12.4 tests all passed. HACS was skipped because the repository is private. PR #6 remains open, draft, and unmerged. Older pending/in-progress run references below are historical and superseded by this result. Live HA installation/invocation remains unvalidated and requires separate approval. Next work: a separate design-only milestone for explicit manual GitHub upload; no upload implementation or operation is authorized by this status.

**Last reconciled:** 2026-12-28. Verify live GitHub before relying on this snapshot.

## Product boundary
This repository is a standalone Home Assistant-specific reporting integration. It is not a generic reporting platform. RustGIS and unrelated software projects are explicitly out of scope. Health Manager may be considered as an optional Home Assistant source adapter later, but is not a dependency.

Repository: https://github.com/kraroed/home-assistant-github-reporter  
Visibility: private; default branch: `main`.

## Pull request stack
PRs #1–#7 remain **open, draft, and unmerged**. PR #6 is stacked on PR #5. Preserve the stack; do not merge or release without explicit approval.

| PR | Branch | Last known head | Purpose |
|---|---|---|---|
| [#1](https://github.com/kraroed/home-assistant-github-reporter/pull/1) | `docs/project-handbook` | `b1039baa6e80f23f288aafaf249c2100c1abb585` | Project handbook and scope |
| [#2](https://github.com/kraroed/home-assistant-github-reporter/pull/2) | `feature/integration-foundation` | `f7e80be63339a0d6fd9976c0e0ad50236ed8894b` | Config flow and private GitHub destination foundation |
| [#3](https://github.com/kraroed/home-assistant-github-reporter/pull/3) | `docs/report-schema-v1` | `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e` | Strict report schema v1 contract |
| [#4](https://github.com/kraroed/home-assistant-github-reporter/pull/4) | `feature/report-v1-validator` | `8b5cad2dc04df078960a9085b57f56fdcf3c74f3` | Runtime validator and deterministic serializer |
| [#5](https://github.com/kraroed/home-assistant-github-reporter/pull/5) | `feature/core-metadata-report-builder` | `f7239778b1d8f311b8a4639fc86e2304c834e6d3` | Typed metadata builder, adapter, official test harness and compatibility matrix |
| [#6](https://github.com/kraroed/home-assistant-github-reporter/pull/6) | `feature/manual-local-report-service` | `8bfb65b39b2eab3394e315a3b10b0ad51da81e3d` | Explicit local-only report-generation service |
| [#7](https://github.com/kraroed/home-assistant-github-reporter/pull/7) | `design/manual-github-report-upload` | Current head is tracked live on PR #7 | Manual GitHub upload implementation and tests |

## Implemented
- Explicit `github_reporter.generate_report` response service on PR #6. It is invoked manually, returns a validated JSON-native schema-v1 report, and does not upload or persist it.
- Initial `github_reporter.upload_report` service on PR #7. It accepts only a supplied report and one selected loaded destination; requires authenticated administrator context; validates and serializes before network access; and uses a single create-only PUT plus at most one exact-byte verification GET.
- Home Assistant integration scaffold, private-repository config flow, token masking/storage, destination options, and read-only GitHub repository validation.
- Strict JSON schema v1 contract and matching runtime validator.
- Deterministic compact UTF-8 serializer, duplicate-key rejection, fixed allowlists, and 256 KiB payload ceiling.
- Pure typed Core metadata report factory and narrow HA adapter that reads only Core and integration version strings.
- Official version-matched `pytest-homeassistant` test harness and minimum/current compatibility matrix.
- CI pins `habluetooth` to the exact Core Bluetooth manifest version for each matrix leg.

The repository metadata `permissions.push` check proves account-level repository access, not the fine-grained token's Contents: write scope. The first future upload must verify the actual token permission safely.

## Exact-head CI evidence
- PR #2 head `f7e80be63339a0d6fd9976c0e0ad50236ed8894b`, run `52381703725`: Python tests and Home Assistant validation passed.
- PR #3 head `ebd725c9ef7f9f20e64a5eb93ba932501e37d42e`, run `52382455049`: Python tests and Home Assistant validation passed.
- PR #4 head `8b5cad2dc04df078960a9085b57f56fdcf3c74f3`, run `52384461440`: Python tests and Home Assistant validation passed.
- PR #5 exact head `f7239778b1d8f311b8a4639fc86e2304c834e6d3`, run `52389135692`: HA 2026.11.0 tests, HA 2026.12.4 tests, and Home Assistant validation passed; HACS was skipped because the repository is private.
- PR #7 design-only head `855b91a625cdc570cab7556f9941bbc490dcf5cc`, run `52401315219`: Home Assistant validation and both Python test legs (Core 2026.11.0 and 2026.12.4) passed; HACS was skipped because the repository is private. This run predates the implementation commits.
- HACS was skipped because the repository is private; it was not passed.

## Scope and safety boundary
- No broad HA data collection; schema v1 permits only `core_metadata`.
- The local-only `github_reporter.generate_report` response service is implemented on draft PR #6. Run `52390079083` on head `68fe6848edfbf0ce99e19bbccdf113abee2a7e21` passed Home Assistant validation but both Python matrix legs failed in the multi-entry lifecycle test: Home Assistant had already loaded the second entry when both were added before the first setup. The test was corrected to add the second entry after the first setup. Corrected code commit `6ab6eb35a451faa592940d87c155e329cdfa6383` is followed by documentation reconciliation. Exact-head run `52391077992` is in progress on documentation head `c2ad03729756d3474f4cae070d8988d8ece39f67`; both HA test matrix legs and Home Assistant validation remain required.
- No scheduler, automatic triggers, upload retries, report history, entities, or dashboard. The manual upload service is implemented but has not been used for a real write.
- No startup/setup/reload report generation or upload.
- No live HA installation or runtime validation has been performed.
- No HA configuration, devices, or user data have been modified.

## Supported runtime
Supported minimum: Home Assistant Core **2026.11.0** and Python **3.14.2 or newer**. The second tested Core version is **2026.12.4**. PR #5 exact-head CI passed both version-matched official `pytest-homeassistant` legs. PR #6's corrected implementation exact-head run `52391237345` passed; later docs-only commits are not covered by that run. Python setup uses selector `3.14`; setup-python selects an available patch satisfying the Core minimum. Each test leg explicitly installs the `habluetooth` version pinned by that Core release's Bluetooth manifest: 7.1.2 for 2026.11.0 and 7.2.1 for 2026.12.4.

## Next work
1. Run exact-head CI for the PR #7 uploader implementation; inspect and correct failures, then reconcile docs and rerun.
2. Extend automated tests for authenticated administrator success, non-admin rejection, and malformed persisted destination fields.
3. After CI passes, validate destination labels and JSON-object paste behavior in the user's mobile Home Assistant service editor.
4. Obtain separate explicit approval before any live HA installation/invocation or real GitHub report write.

## Open decisions beyond the next slice
- GitHub Contents write behavior, conflict/rate-limit policy, and upload verification.
- Future source additions and their individual privacy contracts.
- Whether any text-bearing format is justified after JSON-only behavior is proven.
- Retention/idempotency policy if local history is later introduced.
- HACS public Marketplace eligibility and branding.


## Manual GitHub upload design phase
- Draft PR #7 adds `docs/MANUAL_GITHUB_UPLOAD_DESIGN.md` only; it does not implement an uploader or authorize a write. Latest source review confirms Core config-entry selector availability and documents admin-helper context-free semantics. The current exact-head CI is tracked in PR #7; HACS is skipped because the repository is private.
- Proposed workflow keeps `generate_report` local-only and introduces a distinct `upload_report` action that accepts and revalidates a supplied schema-v1 report.
- Core source review confirms the config-entry selector exists in both supported Core tags; design now proposes a JSON-native object input and records the admin-helper context-free-call behavior. Mobile selector/editor usability still needs a real UI check; automated authorization/context, destination-revalidation, and mocked Contents API tests remain required before implementation. PR #7 exact-head CI run `52394226525` passed the current documentation head.
- PR #7 is stacked on PR #6. Keep PRs #1–#7 open, draft, and unmerged.


> **PR #7 exact-head CI closure — 2026-12-28:** Head `c76a4b0fd68a9446f01f18f6768a3f63005aaeef`, run `52400837276`: overall workflow conclusion success. Home Assistant validation and both Python test matrix legs passed; HACS was skipped because the repository is private.

> **Upload design clarification — 2026-12-28:** The initial success response omits a browser URL and returns only fixed repository/path/commit metadata. The 256 KiB ceiling applies to canonical UTF-8 serialization of the already-parsed JSON-native service object and must be enforced before any HTTP request; it is not a claim that the integration can reject raw request bytes before Home Assistant parses them.


## Manual GitHub report upload implementation — 2026-12-28

- [x] User explicitly approved implementation of the PR #7 uploader and automated tests.
- [x] Keep `generate_report` local-only; add a separate `upload_report` service that accepts a supplied report.
- [x] Add a config-entry selector filtered to `github_reporter` and JSON-native object input.
- [x] Require a non-empty authenticated user context in addition to Home Assistant's admin-service wrapper.
- [x] Resolve the selected entry and revalidate integration domain, loaded state, owner, repository, token, branch, and report directory before network access.
- [x] Reuse the strict schema-v1 validator/serializer and enforce the 262,144-byte canonical payload ceiling before HTTP.
- [x] Add one create-only Contents API PUT with no `sha`, fixed API host, shared HA aiohttp session, and bounded timeout.
- [x] Add at most one verification GET for ambiguous outcomes; compare exact bytes; never retry PUT automatically.
- [x] Add mocked tests for create-only success, idempotency, byte conflict, unexpected 200, timeout, server error, missing file, invalid report/destination, unloaded destination, and missing user context.
- [x] Extend tests for authenticated administrator success, non-admin rejection, and malformed owner/repository/token/branch/report-directory settings.
- [x] Pass exact-head CI for uploader implementation head `5866c6d36f314c10c4ef19e9d1b32e392c0848e4`, run `52402635771`: both HA Core test legs and Home Assistant validation passed; HACS was skipped because the repository is private.
- [ ] Validate the service selectors and report paste workflow in the user's mobile HA frontend.
- [ ] Obtain separate explicit approval before any live report upload. No upload has occurred.
