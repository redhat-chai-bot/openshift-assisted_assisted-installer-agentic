# Follow-up flow

A morning run opens PRs whose CI will not finish during the run. After posting the
report, schedule a check-back for every PR opened or still open: every two to three
hours until the PR is merged or closed. Follow-ups report state changes only; never
repost an unchanged status.

## Each check-back

Fetch the PR state and its CI status, then act:

- Merged: verify the linked Jira ticket closed — the tool's monitor phase does this
  for tracked records; run it if the ticket is still open. Post a final one-line
  note and stop following this PR.
- Closed unmerged: post a final note with the close reason and return the CVE to the
  next morning run for reclassification.
- CI failed: comment `/retest` on the PR. Respect the tool's attempt cap for
  tool-made PRs; for hand-made PRs, track attempts yourself and stop retesting after
  ten failures, then report the PR as needing investigation.
- Needs rebase: run the tool's monitor phase, which rebases tracked PRs, or rebase
  directly for hand-made PRs.
- CI green but unmerged: apply the merge labels the tool's label rules prescribe; if
  labels are already set, the PR is waiting on merge automation or a human review.
- Green, labeled, and idle for more than a day: escalate in the channel — name the
  repository, the PR, and the reviewers or owning team, and ask for the missing
  review or approval.

## Limits

Do not merge PRs yourself; merging belongs to the repositories' label automation. Do
not retest beyond the attempt cap. Do not resolve a review thread or a requested
decision on the team's behalf; surface it and wait.
