# cve-automation reference

`openshift-assisted/cve-automation` defines the current target scope and contains
useful CVE patch strategies. Treat it as a read-only reference during agent runs. Its
`make fetch`, `make patch`, `make patch-fork`, and `make monitor` commands depend on
environment credentials or push to configured forks, so this workflow does not run
them. It also does not write `cves.yaml` back to the tool repository.

## Read the configured scope

Read the default branch of `openshift-assisted/cve-automation` for its current
`targets.yaml`. Use only active targets and configured branches. The file provides
the upstream repository, Jira summary names, Jira projects, branch-to-release
mappings, auto-patch severity thresholds, configured Go base images, and
target-specific post-patch commands. A target is active unless its configuration
marks it inactive. Do not use its `fork_url` entries: they may name a maintainer's
fork, not the active harness's authenticated GitHub identity.

Scan every active configured repository branch directly; an agent run must not depend
on someone manually running `cve-automation` or on a copy of `cves.yaml`. The current
scanner processes Trivy vulnerability results for Go modules (`go.mod` targets). A
typical read-only scan of a checked-out target branch is:

```bash
trivy fs --scanners vuln --format json <checkout>
```

Search unresolved Jira tickets through the active harness's Jira capability. Match
CVE ID, target names, configured projects, and branch-to-release mappings. Treat
findings matched to an unresolved Jira ticket as actionable regardless of severity. For
findings with no unresolved Jira match, preserve the tool's policy: patch only when
`auto_patch_severity` is set for that target and the finding meets the threshold;
otherwise report it without creating a ticket or PR. For Jira-only CVEs, compare the
upstream advisory's affected/fixed versions with the target's Go module graph and
configured Go toolchain before acting. Search closed Jira history and PRs to
deduplicate; if a closed ticket matches a current finding, report the discrepancy
instead of silently reopening it or claiming it is fixed. Do not mark a CVE not
applicable based only on a missing Trivy result.

Keep scan results in the current run's working context. Do not require, update,
commit, or push `cves.yaml` as persistent agent state.

## GitHub operations and fork ownership

The active GitHub identity is the account authenticated through the current harness's
GitHub integration or local CLI session. Use it to search existing PRs and create a
target fork if one does not exist. Push work branches only to that fork; open PRs with
the target repository as the base. Never push to an upstream target or to a
`fork_url` configured for a different account.

Prefer the active host's semantic GitHub operations. If local git and `gh` are
needed, use the authenticated session already configured for that environment. For
example, `gh repo fork` can create the current identity's fork and `gh pr create` can
open a PR from it. Do not require a named credential environment variable, request,
export, or copy a token. If no authenticated GitHub write capability is available,
stop the affected write and report `blocked` rather than asking for credentials.

## Jira operations and durable tracking

Search and read tickets, add PR development links or comments, and transition tickets
using the Jira capability or already-authenticated Jira client available to the active
harness. Do not use the cve-automation Jira client or raw API credentials. After
opening a PR, add its URL to the matching Jira issue. Also put the CVE identifier and
Jira key in the PR title or body so later runs can find it through GitHub search if
Jira links are unavailable.

At the start of every run, reconstruct state from current scan results, Jira links
and comments, and PR search results. Search open, merged, and recently closed PRs by
CVE identifier and Jira key. This replaces pushing `cves.yaml` to `main`; a fresh
agent workspace must still be able to find work from Jira and GitHub.

## Labels and monitoring boundary

Read PR labels and CI state, but never add, remove, or modify labels. The team adds
`approved` and `lgtm` after receiving the report. Do not run `make monitor`: it can
apply merge labels and make Jira changes outside the active harness's Jira
integration. Use the workflow's [follow-up flow](follow-up-flow.md) to retest by PR
comment, rebase branches in the current identity's fork, report status, and close
Jira tickets only after a verified merge.
