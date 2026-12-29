# Development workflow

## Start of every continuation
1. Refresh project context and read `AGENTS.md`, `PROJECT_SCOPE.md`, `CURRENT_STATUS.md`, `TASK_CHECKLIST.md`, `ROADMAP.md`, and this file.
2. Inspect live repository default branch/head, open PRs, branches, recent commits, Actions workflows/runs, tags/releases, and relevant files.
3. Read the relevant source, tests, architecture, data-source and security docs before changing behavior.
4. Reconcile remembered state with live GitHub; record exact SHAs and run IDs.

## Plan and change
1. State the next bounded objective and acceptance criteria.
2. Identify privacy/security and Home Assistant lifecycle implications before implementation.
3. Use a focused branch and small reviewable commits.
4. Do not overwrite unrelated changes. Fetch current file content and blob SHA before updating existing files.
5. Update code, tests, docs, checklist, and status together.
6. Keep unrelated tasks independent while CI runs; return to exact-head CI before declaring validation.

## Test and validate
- Run focused unit tests, then the full suite.
- Validate malformed, missing, oversized, hostile, and secret-bearing inputs.
- Test network/API failures, rate limits, retries, duplicate uploads, unload/reload, and startup resilience.
- Verify that disabled reporting produces no outbound request.
- Verify that only allowlisted data reaches serialized reports.
- Run Home Assistant hassfest and HACS validation.
- Inspect exact workflow runs and commit SHA; a successful earlier run does not validate a later head.
- Separate mocked/API unit tests from a real HA runtime test.
- Live testing must start with reporting disabled; use a private test repository and explicit user approval before the first upload.

## Evidence labels
Record each result as one of:
- Specified
- Implemented
- Automated-tested
- CI-passed (include workflow/run and exact commit)
- Installed (include version/commit and date)
- Live-confirmed (include user-confirmed action/result and scope)

Do not infer live behavior from unit tests, hassfest, HACS, or CI.

## Approval gates
- No HA configuration/runtime changes or restart without explicit approval.
- No report upload of real HA data without explicit setup and user authorization.
- No public repository upload without explicit public-destination acknowledgement.
- No PR merge, release, tag publication, issue closure, or destructive repository change without explicit user approval.
- Do not silently expand source allowlists or destination permissions.

## Documentation and handoff
- Update `CURRENT_STATUS.md`, `TASK_CHECKLIST.md`, `ROADMAP.md`, and relevant architecture/data/security docs in the same work cycle.
- Record limitations and unresolved questions; do not hide incomplete gates.
- **Every project response MUST include both a suggested chat title and a complete, standalone, copy-ready `Refresh memory — ...` prompt.** This is a mandatory two-part handoff, not an either/or choice. Never send only a suggested title.
- Put the complete prompt in a `WritingBlock`. It must be usable as the first message in a new chat and contain the repository identity, current confirmed state, exact branch/commit/PR/CI information where relevant, next task, and safety/approval boundaries. Keep it current; do not use a stale generic template.


## Recording a live end-to-end upload
- Distinguish generated locally, service-editor visibility, user-executed upload, and independently verified GitHub publication as separate evidence states.
- For a live upload, record only the report ID, schema/source coverage summary, destination/path, returned blob and commit SHAs, and independent verification result; never record or request the token.
- State the scope limitation explicitly. A successful upload proves the transport and token permission for that destination, not completeness or usefulness of diagnostic collection.
- Treat each upload approval as narrowly scoped. Once an explicitly approved one-time upload has been completed, it is consumed; another upload, retry, test file, or publication requires fresh explicit approval.
- Do not alter the user's HA configuration, restart HA, change the private destination repository, publish a release/catalog submission, or merge PRs without the applicable separate approval.
