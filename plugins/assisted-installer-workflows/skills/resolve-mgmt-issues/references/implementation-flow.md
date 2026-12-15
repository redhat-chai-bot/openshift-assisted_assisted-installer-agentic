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
transitioning it to `In Progress`, implementing the approved scope, opening a
PR under existing session permissions, and — once the attached PR merges —
transitioning the issue to the post-merge status defined below. It does not
authorize merging or deployment. If the requested fix has materially changed
since approval, present the changed scope and obtain renewed implementation
approval before proceeding.
A pending decision returns `awaiting_approval`; do not treat silence as consent.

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

## Transition out of dev-work status once the PR merges (final step)

The final step of the implementation flow is to move the issue out of a status
that indicates in-progress development work, once the PR attached to the issue
merges. Until this step has run, the issue is not resolved.

Implementation approval authorizes this transition. It does not authorize
merging the PR; merging remains the user's or the SDLC skill's separate
decision, and the PR must not be merged under this approval.

When the attached PR is confirmed merged — through the SDLC skill result, the
PR provider, or the user — transition the issue using a valid Jira transition
available for its issue type. If the issue is already in the target status,
verify and retain it rather than attempting a redundant transition. Do not
guess the transition: if no valid transition to the target status exists, or
the transition fails, report the issue as `blocked` and disclose the failure;
do not leave the gap unreported. Verify the issue's status after the
transition and include the PR link, merge state, target status, and
verification in the per-issue report.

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

If the PR has not merged yet when the flow reaches this step, do not merge
it. Report the post-merge transition as pending with its named target status;
the issue remains unresolved until this step runs. When the user later
confirms the merge, or the workflow is next invoked for the issue, perform and
verify the transition before reporting it complete. Never report an
implementation `complete` while its merged PR's issue remains in a status
indicating in-progress dev work.

Return the per-issue outcome to the base workflow for its aggregate report.
