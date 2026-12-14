---
name: resolve-cves
description: Use when autonomously scanning and resolving CVEs on assisted-installer repositories through the active agent host's GitHub, Jira, and reporting capabilities.
---

# Resolve CVEs

## Goal and operating model

Drive each in-scope CVE to a verified fix: open a PR from a fork owned by the active
harness's authenticated GitHub identity, follow it through CI and merge, and close
its Jira ticket after the fix is verified. Use the GitHub and Jira integrations or
authenticated CLI sessions already available to the active harness. Do not require a
particular credential environment variable or ask the caller to paste secrets.

The `cve-automation` repository is a read-only source for target scope and patch
strategy. This workflow does not run its credentialed `make fetch`, `make patch`,
`make patch-fork`, or `make monitor` phases, push to that repository, or depend on a
local `cves.yaml` surviving between runs. Durable tracking comes from Jira issue links
and comments plus GitHub PR search.

## Inputs and prerequisites

- No input is required when the active harness invokes this on a schedule. Optional
  filters: repository, branch, CVE identifier, or a maximum number of PRs to open.
- Discover and use the active harness's GitHub capabilities for repository and PR
  read/search, fork creation under its authenticated identity, branch push, PR
  creation, and comments. Use its Jira capabilities for search, issue read, PR links
  and comments, and status transitions. Prefer provider integrations; use an existing
  authenticated local CLI session when needed. The CLI fallback is documented in the
  [tool reference](references/tool.md). Never prompt for credentials.
- Require Trivy (or an equivalent read-only vulnerability scanner), source access to
  the public target branches, and the target repository's required validation
  toolchain for each patch.
- Use the active harness's configured channel and scheduler capabilities when
  available. If either is unavailable, return the report and next check-back times
  with the run results so a later invocation can resume.
- Read the active repositories, branches, Jira project mappings, and patch commands
  from `targets.yaml` as described in the [tool reference](references/tool.md). Do
  not expand that scope or use its configured `fork_url` values for pushes.
- If a required integration is unavailable, return `blocked` for the affected work
  with the missing capability. Do not report an incomplete scan as empty or skip a
  phase that depends on the missing capability.

## Build the work list

Run a fresh read-only Trivy vulnerability scan on every active target repository and
configured branch, scanning its Go modules. Do not wait for a manual run of
`cve-automation` or depend on its local `cves.yaml`. Use the available Jira
integration to search unresolved tickets in the configured projects with each
target's names and branch-to-release mappings.

Build the work list from both sources:

- A Trivy finding matched to an unresolved in-scope Jira ticket is actionable at any
  severity.
- An unmatched Trivy finding is actionable only when that target defines
  `auto_patch_severity` and the finding meets the threshold. Otherwise, report it as
  informational; do not open a ticket or PR for it.
- A Jira-only CVE ticket is actionable after its advisory and the target branch's Go
  module graph confirm an affected component. If it is a Go toolchain/stdlib CVE,
  check the configured Go base image and repository toolchain as well.
- If a resolved Jira ticket matches a current Trivy finding, inspect its linked PR
  and report the discrepancy. Do not silently reopen the ticket or claim the CVE is
  fixed.
- Do not patch targets marked inactive. Report open tickets on inactive targets with
  the configured inactive reason.

Keep scan findings in the run's working context only. Do not write or push
`cves.yaml`; reconstruct state from fresh scans, Jira links/comments, and GitHub PR
search on every run.

Cross-check each finding against the advisory and target branch. Before patching,
search Jira development links/comments and GitHub PRs for the CVE identifier and Jira
key. Reuse and follow an existing fix instead of opening a duplicate. A scan or Jira
search that did not complete is a blocker, not evidence that no work exists.

## Patch and open PRs

For every verified finding without an existing fix, follow the
[patch flow](references/patch-flow.md). Group fixes by upstream repository and
branch, validate them using that repository's instructions, push only to a fork owned
by the active harness's authenticated GitHub identity, and open the PR against the
upstream repository. Link the PR to the Jira issue with the available Jira
integration. If no Jira issue can be matched confidently, include the CVE in the PR
and report it without creating a Jira ticket.

## Monitor PRs and close Jira tickets

Read PR state and checks using the GitHub integration. Follow the
[follow-up flow](references/follow-up-flow.md) for retests, rebases, and label
requests. Verify a PR is merged and the vulnerable dependency is fixed before
closing the linked Jira ticket. Close a ticket only when all CVEs tracked by that
ticket are resolved; use the available Jira integration and include the merged PR
link in the closure comment. Never change PR labels or merge a PR.

## Report and schedule follow-ups

Deliver every run using the [report format](references/report-format.md), including
when no CVEs need action. Post to the configured team channel when available;
otherwise return the report to the caller. For every open PR, schedule check-backs
every two to three hours when the active harness provides a scheduler. Otherwise,
include each PR and its next check-back time in the returned report. The report is the
handoff for the team to add required `approved` and `lgtm` labels; the agent must not
add, remove, or modify labels.

## Authorization and exceptions

Within the configured scope, this workflow is authorized to patch verified CVEs,
push branches to forks owned by the active harness's authenticated GitHub identity,
open PRs, add Jira PR links/comments, comment `/retest`, close Jira tickets after
the verification above, and clear the Blocked flag and BlockedReason custom fields on
tickets whose blocker has been verified as resolved. These actions do not need per-PR
approval. The team's
routine action is to add required PR labels after receiving the report.

If evidence is ambiguous, no safe fix is known, or the configured scope needs to
change, do not guess or mark the CVE not applicable. Leave its Jira ticket open and
request a team decision in the report. This exception does not block work on other
verified records.

## Output and stopping conditions

Return per-CVE outcomes, counts by state, links to PRs opened or merged, Jira tickets
closed, requested team labels or decisions, follow-ups scheduled or their next due
times, and blockers.

- `empty`: the complete scan and Jira search found no open, in-scope CVEs.
- `complete`: every in-scope record was handled, results verified, the report
  delivered, and follow-ups scheduled or their next due times returned.
- `partial`: verified work completed, but one or more records remain blocked or need
  a team decision.
- `blocked`: no reliable inventory could be built or a required integration blocked
  all work.
