# Project and agent rules

These rules apply to the standalone Home Assistant GitHub Reporter integration.

## Mission boundary
- This repository is exclusively for collecting, preparing, and reporting Home Assistant diagnostic/operational information to GitHub.
- It is not a general-purpose reporting framework. Non-Home-Assistant software projects and their build/test data are out of scope.
- Multiple GitHub destinations and profiles may organize different Home Assistant reports; they do not broaden the product into an unrelated-project reporting service.
- Health Manager may provide an optional Home Assistant integration adapter. The reporter must remain independently useful and must not depend on Health Manager.

## Source of truth
- At the start of each continuation, read `PROJECT_SCOPE.md`, `CURRENT_STATUS.md`, `TASK_CHECKLIST.md`, `ROADMAP.md`, and `DEVELOPMENT_WORKFLOW.md`, then the relevant README, architecture/security/data-source docs, source, tests, branches, PRs, commits, CI, and releases.
- Reconcile live GitHub state before implementation. Do not rely on remembered commit hashes or assume an earlier CI run validates a new commit.
- Record exact repository, branch, commit SHA, PR, release/tag, CI result, and user-confirmed live Home Assistant result where relevant.
- Treat memory as a navigation aid, not project evidence.
- Update living docs/checklists in the same work cycle as meaningful discovery, design, implementation, test, CI, or live validation.

## Change discipline
- Work in focused branches and pull requests. Keep PRs open/draft until reviewed; do not merge, publish, or release without explicit user approval.
- Inspect existing files and branch state before editing; do not overwrite unrelated work.
- Separate architecture proposals, implemented code, automated tests, exact-commit CI, installation, and user-confirmed runtime behavior.
- Never claim a feature is complete because code exists.
- Update docs, tests, checklists, and release notes alongside relevant code changes.
- Do not claim tests or CI passed without verifying the exact commit and run.

## Privacy and security
- Default to disabled reporting. No outbound connection or report upload until the user configures and explicitly enables it.
- Use explicit source and field allowlists, bounded collection, schema validation, and redaction before serialization/upload.
- Never collect unrestricted entity attributes, complete configuration/YAML, secrets files, access tokens, credentials, arbitrary file contents, or unbounded raw logs.
- Never log credentials or include them in exceptions, reports, diagnostics, or support bundles.
- Redaction is best-effort, not anonymization. Document residual disclosure risks and require review before sharing.
- Prefer private GitHub repositories and least-privilege credentials scoped to selected repositories.
- Do not silently change destination visibility, permissions, branch, report path, or data selection.
- GitHub failure must not impair Home Assistant startup, coordinator operation, or other integrations.

## Home Assistant safety
- Collection and reporting are read-only with respect to Home Assistant configuration, entities, devices, automations, and services.
- Never implement automatic repair, configuration mutation, device control, entity deletion, automation execution, restart, or update behavior.
- Explicit user actions may request report generation or upload only; they do not authorize unrelated HA changes.
- Keep event listeners and polling bounded, unsubscribe on unload, and avoid blocking the event loop.

## User workflow
- The user primarily works from an iPhone and does not use Terminal. Prefer GitHub-hosted changes, HACS/Marketplace workflows, and one small actionable user step at a time.
- Distinguish CI evidence from actual installed/live HA behavior.
- Explain when the user must install, configure, restart, inspect, or approve.
- **Mandatory response handoff:** Every assistant response in this project MUST end with both (1) a suggested chat title and (2) a complete, standalone, copy-ready `Refresh memory — ...` continuation prompt. The prompt is required every time; a suggested title alone is insufficient and must never substitute for the prompt.
- Put the complete continuation prompt in a `WritingBlock` so the user can copy it. Include enough current project state, exact repository/branch/commit/PR/CI details when relevant, the next action, and all applicable user approvals and safety boundaries to resume without guessing. Do not provide only a fragment, a generic reminder, or a title.
