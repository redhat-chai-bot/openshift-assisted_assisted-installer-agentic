# Patch flow

Use this flow for every verified in-scope vulnerability that has no existing fix.
The goal is a validated PR from a fork owned by the active harness's authenticated
GitHub identity, linked to its Jira ticket when one exists.

## Verify and deduplicate

Read the upstream advisory, affected dependency and fixed version, and the target
branch's current dependency graph. Check the cve-automation patch strategy or
justification when available, but verify it against the repository and advisory.
Search Jira links/comments and GitHub PRs by CVE identifier and Jira key before
editing. If an existing PR already addresses the finding, record it and use the
[follow-up flow](follow-up-flow.md) instead of opening a duplicate.

## Implement and validate

Clone the upstream repository at the configured target branch and read its agent
instructions, contribution guide, and build/test instructions. Implement the smallest
safe fix. Group fixes for the same upstream repository and branch into one PR, listing
each CVE and Jira issue it resolves.

Run the repository's required validation and the `post_patch_commands` configured
for the target. Do not invent passing results: if required checks fail, diagnose and
fix them or stop that record. If the vulnerability has no defensible fix, leave its
Jira ticket open and request a team decision rather than making a speculative change.

## Push to the active identity's fork and open the PR

Identify the GitHub identity available to the active harness. Use its fork of the
target repository, creating that fork if needed. Never use another person's
`fork_url`, push to the upstream repository, or push a branch to the cve-automation
repository.

Push the validated branch only to the active identity's fork and open a PR whose base
is the configured upstream repository and branch. Include the CVE identifiers,
advisory or fixed version, Jira links, change summary, and validation results. Use
`gh` with the environment's existing authenticated session when needed; do not ask
for a specific credential variable or pasted token. Do not add or change PR labels.

After the PR exists, add its URL to the Jira issue using the Jira capability
available to the active harness. Keep the Jira key and CVE identifier in the PR title
or body as a second durable way to find the PR on later runs. Do not write tracking
state to `cves.yaml` or push anything to the cve-automation repository.
