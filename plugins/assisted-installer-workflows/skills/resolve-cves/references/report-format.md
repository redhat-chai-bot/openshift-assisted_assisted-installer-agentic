# Report format

Deliver a report for every run, including runs with no changes. Post it to the
configured team channel when available; otherwise return it to the caller. When the
reporting host supports a headline-and-thread split, separate them with a
`---THREAD_DETAILS---` delimiter, with the one-line headline before it and per-CVE
detail after it.

## Headline

Include the run date, scan source, CVEs found, PRs opened or merged, Jira tickets
closed, PRs needing attention, and any team action. When the complete scan and Jira
search find no open in-scope CVEs, deliver only an all-green message stating that
fact.

When a PR is ready for labels, explicitly ask the team to add `approved` and `lgtm`.
Do not imply that the agent added or will add labels.

## Thread details

Use one row per CVE with these columns: Jira ticket link (if any), CVE identifier,
repository and branch, affected module, current state, PR link, action taken, and
team action needed. Group rows by repository and branch. After the table, include:

- Team action: PRs that need `approved` and `lgtm` labels, or a decision for an
  ambiguous or unfixable CVE.
- Blockers: scans or integrations that did not complete, with the exact affected
  records.
- Follow-ups: each open PR and its next check-back time.

Keep the report factual. Follow-ups should mention state changes and current team
actions without repeating unchanged detail.
