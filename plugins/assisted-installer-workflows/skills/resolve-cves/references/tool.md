# cve-automation tool reference

The cve-automation tool scans the assisted-installer repositories for CVEs, patches
them by bumping Go dependencies, opens and maintains PRs, and closes the linked Jira
tickets. It is a tool, not an oracle: its output is evidence to verify, and it may be
fixed or extended when it is wrong or insufficient.

## Repository and scope

Clone `openshift-assisted/cve-automation` from its default branch for each run; do
not reuse a stale clone. The repository README documents setup, and its `Dockerfile`
documents the full toolchain.

`targets.yaml` defines the scope and must not be widened without a team decision:

- The target repositories: assisted-service, assisted-installer,
  assisted-installer-agent, assisted-image-service, image-based-install-operator,
  and cluster-api-provider-openshift-assisted.
- Per repository: the Jira summary name tokens, the Jira projects (OCPBUGS, ACM,
  MGMT), the branches with their Jira branch-name mappings, fork URLs, post-patch
  commands, PR label rules, and an active flag.

## State file

`cves.yaml` is the single source of truth, committed to the tool repository. It holds
one record per repository, branch, CVE, module, and dependency. Read it after every
phase; act on states, never on assumptions.

| State | Meaning | Set by |
| --- | --- | --- |
| `new` | Detected and not yet patched. | Fetch. |
| `pending` | A PR is open; `pr_url`, `pr_branch`, and `base_commit` are recorded. | Patch. |
| `done` | The PR merged and the CVE is resolved. | Monitor. |
| `failed` | A patch attempt failed; a justification is recorded. | Patch. |
| `failed_to_rebase` | The PR was closed after a rebase failure and the CVE is reset for retry. | Monitor. |
| `not_applicable` | Not fixable by dependency bump; a reason is recorded. | Fetch or patch. |
| `inactive` | The target is marked inactive. | Fetch. |
| `needs_review` | Requires human judgment. | Fetch. |

Records also carry the linked Jira ticket, the strategy justification explaining why
each patch strategy applied or did not apply, and any reason a CVE was marked not
applicable. Read the justification before declaring a patch failure.

## Environment

The tool needs: git, uv with Python 3.13, Trivy, Go, and the `gh` CLI. It needs
credentials as environment variables: `JIRA_USER_EMAIL` and `JIRA_API_TOKEN` for
Jira, and either the GitHub App set (`GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`,
`GITHUB_APP_INSTALLATION_ID`) or a `GH_TOKEN`. Verify the environment before running;
a missing toolchain or credential is `blocked`, not a partial run.

Run the patcher in fork mode. Fork mode pushes fix branches to the fork recorded in
each target's `fork_url` and opens PRs from that fork, instead of pushing branches to
the target repository directly; it requires a `GH_TOKEN` with push access to the
forks. Before patching, verify every target in scope has a `fork_url`; if one is
missing, create the fork and record it in `targets.yaml` first. A missing fork or
fork credential is `blocked` for patching, not a reason to push to the target
repository directly.

## Commands

Each phase is a one-shot batch command run from the repository root. All support a
dry run and accept target filters.

- Fetch: `make fetch`. Trivy-scans every target repository and branch, matches Jira
  tickets in the configured projects, decides which records are auto-patchable, and
  updates `cves.yaml`.
- Patch: `make patch-fork`, which runs the patcher with fork mode enabled. Patches
  every record in `new` within the severity threshold, runs the target's post-patch
  commands, opens one PR per CVE and module from the target's recorded fork, and
  updates `cves.yaml` to `pending` or `failed`.
- Monitor: `make monitor`. For every `pending` record: rebases dirty PRs, retests
  failing CI within its own attempt cap, adds the merge labels when CI is green,
  marks merged PRs `done`, and closes a linked Jira ticket once all of its CVEs are
  done. Also checks Go stdlib CVEs against the project Go version.
- Single CVE: `run_single_cve.py --cve-id <id> --repo <repo> --branch <branch>`
  runs fetch and patch for one CVE in one process, useful when investigating a
  single record.

## Verifying results

After each phase, cross-check `cves.yaml` against reality before reporting: the PR
behind a `pending` record must exist and target the recorded branch; a `done` record
must have a merged PR; a closed ticket must be closed. The tool records a
justification for every failure; read it instead of inferring the cause. The tool
never merges PRs itself; merging happens through repository label automation.

## Modifying the tool

Fixes and extensions go through PRs against the tool repository, following its own
contribution instructions: run its lint, format, type-check, and test commands before
opening the PR. Never commit credentials or local state into the repository. When a
hand-made PR needs tracking in `cves.yaml`, follow the existing record schema exactly
so the monitor phase can adopt it.
