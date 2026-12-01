# Report format

Every run posts a report, including runs where nothing changed. The report has a
channel headline and thread details; when the host supports a headline-and-thread
split, separate them with a `---THREAD_DETAILS---` delimiter, with the headline
before it and the details after it.

## Headline

One line in the channel with the run date and the counts that matter: new CVEs
found, PRs opened (tool-made and hand-made), PRs merged, Jira tickets closed, PRs
needing attention, and decisions requested. When the scan completed and no open CVE
records exist, post only the all-green message: state that there are zero open CVEs
and stop; do not post empty sections.

## Thread details

A table with one row per open CVE record, in this order of columns: Jira ticket
link, CVE identifier, repository, branch, and module, state after this run, PR link,
action taken this run, and what is needed from the team, if anything. Group rows by
repository and branch. After the table, include:

- Decisions requested: not-applicable or won't-fix proposals with their evidence,
  CVEs where every approach failed, and approval requests for PRs that need a human
  review or label.
- Blockers: anything that stopped a phase or a record, with the error.
- Follow-ups scheduled: each tracked PR and when its next check-back runs.

Keep the thread factual and per-record; the headline carries the summary. Do not
repeat unchanged information between runs beyond the table rows the team needs for
context.
