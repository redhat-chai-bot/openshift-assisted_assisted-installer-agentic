# Follow-up flow

When the active harness provides a scheduler, schedule a check-back for every open PR
every two to three hours until it is merged or closed. Otherwise, return each open PR
and its next check-back time so a later run can resume. Reconstruct the PR list from
Jira links/comments and GitHub search on each run; do not depend on local state or
`cves.yaml`. Report state changes only.

## Each check-back

Read the PR state, review status, labels, and CI checks through the host's GitHub
integration, then act:

- Merged: verify the merged diff fixes the reported CVEs. Close the Jira ticket with
  the available Jira capability only after all CVEs associated with it are resolved.
  Add the merged PR link to the closure comment, deliver a final update through the
  configured reporting capability or return it, and stop following the PR.
- Closed unmerged: leave the Jira ticket open, record the close reason, deliver a
  final update or return it, and include the CVE in the next scan. If the ticket was
  closed without a merged fix, reopen it with an explanatory comment using the Jira
  capability.
- CI failed: check whether a `/retest` comment was already added for that failed run.
  If not, comment `/retest` on the PR using the GitHub integration or `gh pr comment`
  with the environment's authenticated session. Stop after ten unsuccessful retest
  attempts and report the PR as needing investigation.
- Needs rebase: rebase the work branch against the configured upstream base, validate
  it again, and push the update only to the active identity's fork. If it cannot be
  rebased safely, leave it open and report the blocker.
- CI green but unmerged: report the PR through the configured channel or return it to
  the caller, asking the team to add required `approved` and `lgtm` labels. Never add,
  remove, or modify labels. Do not merge the PR.
- Green, labeled, and idle for more than a day: report the PR and owning team through
  the configured channel or return the escalation; do not change labels or merge it.

## Limits

Do not push to an upstream repository, merge a PR, or mutate labels. Do not repeat
`/retest` for the same failed run or exceed the attempt limit. Surface unresolved
review requests and ambiguous Jira state instead of changing them on the team's
behalf.
