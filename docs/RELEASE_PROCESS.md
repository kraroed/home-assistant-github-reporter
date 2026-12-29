# Release process

This document defines the required release-preparation and publication workflow for Home Assistant GitHub Reporter.

## Required copy-ready release metadata

Whenever a new release is proposed, prepared, or generated, the project handoff MUST include all three items in copy-ready form:

1. **Tag name** (for example, `v0.2.0`).
2. **Release title**.
3. **Complete release description/notes**, ready to paste into GitHub.

This is a standing user requirement. Do not provide only a version number, a partial summary, or a link to generated notes. Include the full release text in the assistant response before asking the user to publish.

## Preparation gates

Before prompting the user to create a release:

1. Confirm the intended version and update `custom_components/github_reporter/manifest.json` to the same numeric version without the leading `v`.
2. Reconcile README, current status, and checklist so they describe the actual implementation and do not retain stale pre-merge claims.
3. Verify the manifest and documentation on the intended release commit.
4. Check exact-head GitHub Actions CI and report each job accurately. Do not substitute earlier PR CI for the release commit's CI.
5. Confirm the release tag does not already exist and inspect the current release list.
6. Present copy-ready tag, title, and complete notes, then ask for explicit approval before creating the tag or release.

## Publication and validation

- A merge to `main` is not a published HACS release.
- Create the Git tag and GitHub release only after explicit user approval.
- Do not claim Marketplace availability merely because a GitHub release was created; verify HACS/Marketplace discovery separately.
- Distinguish release publication, Marketplace availability, installed integration version, and live Home Assistant behavior.
- Do not restart Home Assistant, change its runtime configuration, or run an upload as part of release publication without separate explicit approval.
- Preserve prior report-schema compatibility and describe migrations or behavior changes accurately.

## v0.2.0 preparation record

The proposed release is `v0.2.0`. The manifest version bump is on `main` at commit `c328cc20cce6e08431fbf85657f976b522e87df3`. Exact-head push CI run [52543739281](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52543739281) passed all four required jobs. The release has not been created; explicit user approval is still required.
