# Implementation flow

Use this flow only for an issue whose explicitly approved outcome is
`implement`, and whose eligibility and requested scope still match the proposal
shown to the user. If the refresh shows that the issue no longer qualifies, the
fix is no longer relevant, or the approved scope materially changed, stop and
return to the base workflow to obtain explicit approval for the new outcome or
scope. Do not switch to the [close flow](close-flow.md) under implementation
approval.

## Confirm approval and Jira state

Verify that the issue-to-outcome record explicitly approves `implement`. This
approval authorizes assigning the issue to the approving user's Jira account,
transitioning it to `In Progress`, implementing the approved scope on the
repository's default branch, opening a PR under existing session permissions,
invoking an external backport skill and opening backport PR(s) when the
issue's Affects versions field specifies release branches, and — once the
master PR and every required backport PR have merged — transitioning the
issue to the post-merge status defined below. It does not authorize merging
any PR, and it does not authorize deployment. If the requested fix has
materially changed since approval, present the changed scope and obtain
renewed implementation approval before proceeding.
A pending decision returns `awaiting_approval`; do not treat silence as consent.

Read the issue's Affects versions field (`versions`) at refresh time and
record the affected versions; they decide whether a backport is required and
onto which branch(es). Fixes are always made on the repository's default
branch first; a card that names a specific version additionally requires a
backport to that version, and the issue is not resolved until the master PR
and every required backport PR have merged.

Before invoking the external SDLC skill, assign the issue to the approving user's
Jira account and transition it to `In Progress`. Do not guess the approver's Jira
identity or use another account. Verify both updates succeeded before starting
implementation. If the approver's identity, Jira write access, or a valid status
transition is unavailable, or either update fails, do not start implementation.
Report the issue as `blocked` and disclose any update that succeeded before the
failure.

## Invoke the SDLC skill

Load and invoke the chosen SDLC skill or workflow using its public contract. Pass
the issue key/URL, current context, repository, approved scope, authorization,
and constraints. Require it to:

- Follow repository instructions and isolate changes per issue.
- Base the fix on the repository's default branch, not on a release branch;
  the master/main fix always lands first.
- Implement the approved fix and validate it.
- Open a PR and verify passing CI on the latest PR revision before reporting
  completion.
- Inspect CI failures, resolve them within the approved scope, and recheck CI
  after fixes; report blockers it cannot resolve.

Require the PR link in its results. A `complete` status is sufficient
confirmation of passing CI; CI results need not be returned as evidence. Missing
or failed skill loading/invocation blocks that issue. Do not substitute a named
skill or implement its procedure yourself.

Wait for results; invocation alone is not success. Preserve partial work,
continue independent approved issues, and stop work dependent on failed
prerequisites. Do not automatically retry invocations, replace candidates, or
poll for more work.

## Backport to release branches (when Affects versions specifies versions)

If the issue's Affects versions field is empty, or no affected version maps
to a release branch, skip this section and note that no backport is required.

Otherwise, once the master PR is confirmed merged — through the SDLC skill
result, the PR provider, or the user — the fix must be backported to the
release branch for each affected version, and the backport PRs must merge
before the final step can run. The master PR is never the only PR in that
case, and the backport cannot start before the master PR merges.

Derive the release branch for each affected version from the repository's
release-branching convention (for assisted-installer components, an
`ACM 2.17.x` or `AI 2.17.x` version maps to `release-ocm-2.17` or `backplane-2.17`). If the branch
for an affected version cannot be determined unambiguously, or an affected
version has no corresponding release branch, stop and ask the user to name the
branch — do not guess, and do not silently skip the backport. If the affected
version names the stream under development on the default branch, no backport
is required for it; say so explicitly in the report.

Load and invoke an external backport skill using its public contract, in the
same way the SDLC skill is delegated. Discover appropriate external backport
skills through the host, honoring any caller-named skill; ask the user to
choose if multiple fit. If the required backport skill is unavailable, report
the issue as `blocked` and disclose that the master PR merged but the
backport is pending; do not substitute a named skill or implement the
backport procedure yourself. Pass the issue key/URL, current context,
repository, the merged master PR and its commit shas, the target branch(es)
derived from Affects versions, and the authorization and constraints. Require
it to:

- Cherry-pick or forward-port the master change onto each target release
  branch, keeping original authorship; open one backport PR per target
  branch.
- Follow repository instructions; resolve conflicts minimally and conservatively.
- Regenerate vendor directories, lockfiles, and sums with the project's own
  commands; never by hand; never drop or weaken a test.
- Run the checks the repository defines, fix only what the backport
  introduced, and verify passing CI on the latest backport revision of each
  PR before reporting completion; inspect CI failures, resolve them within
  the approved scope, and recheck CI after fixes; report blockers it cannot
  resolve.

Require the backport PR link(s) in its results. A `complete` status is
sufficient confirmation of passing CI. Wait for results; invocation alone is
not success. Implementation approval authorizes opening backport PRs, not
merging them; merging remains the user's or the skill's separate decision.

## Transition out of dev-work status once the PRs merge (final step)

The final step of the implementation flow is to move the issue out of a status
that indicates in-progress development work, once every PR produced by this
flow has merged — the master PR and, when Affects versions specified release
branches, every backport PR. Until this step has run, the issue is not
resolved.

Implementation approval authorizes this transition. It does not authorize
merging any PR; merging remains the user's or the skills' separate decision,
and no PR may be merged under this approval.

When every PR produced by this flow is confirmed merged — through the SDLC
and backport skills' results, the PR provider, or the user — transition the
issue using a valid Jira transition available for its issue type. If the
issue is already in the target status, verify and retain it rather than
attempting a redundant transition. Do not
guess the transition: if no valid transition to the target status exists, or
the transition fails, report the issue as `blocked` and disclose the failure;
do not leave the gap unreported. Verify the issue's status after the
transition and include every PR link, each merge state, the target status,
and the verification in the per-issue report.

The MGMT project configures different workflows per issue type, and `ON_QA`
exists only for some of them. Use this mapping when choosing the target
status:

| Issue type | Post-merge status |
| --- | --- |
| Bug | `ON_QA` |
| Weakness | `ON_QA` |
| Vulnerability | `ON_QA` |
| Epic | `Dev Complete` |
| Task, Sub-task, Story, Risk, Spike | `Closed` |

`Dev Complete` ("Development has completed and now awaits validation") is the
Epic analog of `ON_QA`. The remaining types have no `ON_QA`- or
`Dev Complete`-equivalent status; their workflows contain only `To Do`,
`In Progress`, `Code Review`, `Review`, and `Closed`, so `Closed` is the only
status that does not indicate in-progress dev work.

If any PR produced by this flow has not merged yet when the flow reaches
this step, do not merge it. Report the post-merge transition as pending with
its named target status and the outstanding PR(s); the issue remains
unresolved until this step runs. When the user later confirms the merge of
the outstanding PR(s), or the workflow is next invoked for the issue, perform
and verify the transition before reporting it complete. Never report an
implementation `complete` while a merged PR's issue, or an issue with a
merged master PR but unmerged backport PR(s), remains unresolved.

Return the per-issue outcome to the base workflow for its aggregate report.
