# Report format

Deliver one Markdown report for every run, including runs with no findings
and runs that cannot act. Unlike a workflow that specifies a delivery
destination for its report, the host owns delivery of the returned Markdown —
this is intentional. This file names no destination; the host decides what
happens with the report.

No file output is required or produced, and no tracking files are read or
written. The GitHub pull requests and Jira tickets found along the way are
the durable records.

## Tracked work

'Tracked work' is defined by component or label: open MGMT cards carrying
component `Assisted-Installer CI Prow` or label `Assisted-Installer-CI-Prow`,
including cards missing one of the two (surfaced by the component-only
secondary and label-only tertiary enumeration queries). Mis-filed cards
with neither component nor label are outside the reconciliation denominator;
they may surface via the filing pre-check's job-name search when their job
fails, otherwise they are a disclosed coverage limit in the report.

## Headline

Include in the headline: the run date and UTC window, the detection sources
actually covered (for example Prow periodic 7-day and presubmit 14-day, or
`prow` only), the repository/branch filters applied, inventory completeness,
counts of failures analyzed, counts by CI source and by primary class,
manual investigations, PRs opened **this run** / merged **in the report
interval**, already-open PRs, tickets created/reused/closed, outcome
counts, and blockers.

When a complete run finds nothing and no tracked work exists, deliver one
short all-green headline scoped to actual coverage only (never "all CI is
green" when only a Prow scan ran), retaining the applicable trend counts.

## Detail rows

One row per finding — distinct job/branch/cause findings, **not** individual
failing runs (a correlated periodic/presubmit pair counts as one; rows
sharing a failing-run URL count once per distinct job/branch/cause;
deduplicate rows with overlapping URLs; count an unresolved mixed group
once):

`source | job | repo/branch | class | cause / confidence / complexity | evidence and validation | PR/Jira links and state | action taken | human next step`

- Detection-only and uninvestigated findings are shown as distinct rows,
  never merged into remediated counts.
- Reconciliation-only records (an existing card verified recovered, a
  carried-forward PR) are separate from new findings.
- Show zeros for known empty counts; show unknown/partial counts for
  incomplete retrieval rather than a rounded number.
- Link every created PR for human approval, and report `PR #X still
  requires review` for each existing open PR with its actual number.
- Group complex/uncertain failures and blocked operations visibly; name
  the missing capability and the specific records affected.

## Historical outcomes (reconstructed each run)

Reconstruct weekly UTC cohorts of remediation PRs by open date as half-open
intervals — `[report_time - 7d, report_time)` (current) and
`[report_time - 14d, report_time - 7d)` (prior) — with the same in-scope
filters, deduplicated by repository+PR across cohorts. Search PR body
markers across in-scope fix targets plus confirmed Jira-linked/matched PRs
(including older open PRs), following the same stable-components discipline
(org/repo/branch/cause tokens; source/representative are positive signals
only); any residual key-drift miss is reported as an `unknown` count,
never silently excluded.

Count only PRs authored by session identities or corroborated by a Jira
link — cohort counts include only session-authored or Jira-corroborated
marker PRs. Current-run `existing` classification may rest on diff
corroboration, while cohort attribution intentionally requires session
authorship or Jira-link provenance — so an `existing` PR can be absent from
outcome counts. Attribute by the affected source repository/job/branch, not
`openshift/release` alone. Use merge timestamps for the separate
merged-this-week count.

Carry PRs found by the search but older than 14 days (open or otherwise
out of both intervals) into the current cohort for visibility only: an
explicit carried-forward count, excluded from the current cohort's
denominator and success rate, classified under the same classification
rules (merged + verified recovery → `verified_recovered`; closed unmerged
→ `not_recovered`; open or no conclusive post-merge run → `pending`).
Never silently drop one.

For each cohort as of the report time, classify:

- `verified_recovered` — a merged applicable fix plus same-job recovery
  (a green run of the same job/branch exercising the fixed failing step).
- `not_recovered` — closed unmerged, or a confirmed same cause still
  failing after merge. "Post-merge red run" means the fixed failing
  step/test exercising the affected job/branch, not an unrelated-cause
  failure.
- `pending` — open, or no conclusive post-merge run.
- Inaccessible history is reported as `unknown`.

Report the verified success rate as
`verified_recovered / (verified_recovered + not_recovered)`, with the
numerator, denominator, `pending` and `unknown` counts shown. A zero
denominator reports `N/A`; incomplete history is explicitly labeled
incomplete with no definitive trend claimed. Expose recurring jobs and
classes across cohorts and repeated failures after fixes; PR acceptance
alone is not remediation success. Show coverage limits for unmarked
historical work. The cohorts are reconstructed from GitHub and Jira on
each run — they are valid even with a fresh workspace, with no local
ledger, ticket for non-Prow jobs, or PR labels.

Note in the report when the cohort classification bar and the card-closure
bar diverge (the cohort's weaker bar vs the closure recovery-anchored
window): a flaky/multi-cause fix may count `pending` in the cohort while
its card stays open for lack of sustained recovery.

## See also

- [triage.md](triage.md) — finding intake, evidence reads and gates.
- [patch-flow.md](patch-flow.md) — PR search, validation, creation,
  follow-ups.
- [jira-flow.md](jira-flow.md) — Prow ticket filing and reconciliation.
