# Fallback flow

Use this flow for a record the tool left in `failed` or `failed_to_rebase`, for a
record where no patch strategy applied, or when verification shows a tool-made fix is
wrong. The goal is the same end state as the tool's: a merged PR and a closed Jira
ticket, or a documented request for a team decision.

## Read the failure and the advisory

Read the record's justification to learn why the tool failed: which strategies ran,
which were inapplicable, and what error stopped them. Then read the advisory for the
CVE: the upstream advisory or OSV entry, the fixed version, and the upstream fixing
commit when one exists. A dependency bump beyond the tool's strategies, a source
change, or a Go toolchain or base-image bump for stdlib CVEs are all valid hand-made
fixes.

## Check for in-flight human work

Before writing any code, check whether a person is already fixing this CVE: the
linked Jira ticket's development links and remote PRs, and open PRs on the target
repository that reference the CVE. If work is already in flight, do not duplicate
it; record the existing PR in the report and let the follow-up flow track it.

## Implement, batched per repository and branch

Clone the target repository at the recorded branch and implement the fix. Batch
hand-made fixes: one PR per repository and branch covering every CVE you hand-patched
for it this run. Never open one PR per CVE for hand-made fixes; the volume of review
requests matters more than per-CVE isolation here.

Validate with the target repository's own instructions — its agent instructions,
Makefile targets, and CI expectations. Do not invent validation commands. If
validation fails, fix the change or stop; a PR that fails its own validation is not
a fix.

## Open the PR and prevent duplicate work

Open the PR from the target's fork, the same way the tool's fork mode does: push the
branch to the fork recorded in `targets.yaml` and open the PR from there. Never push a
branch to the target repository directly. Reference the CVE identifiers and the linked
Jira ticket in the description. Opening the PR does not require further approval; this
flow is authorized by the run itself. Link the PR on the Jira ticket so ticket-driven
flows can see it.

Then make sure the next run will not re-patch the same CVE: either add a record to
`cves.yaml` following the existing schema exactly — status `pending`, with `pr_url`,
`pr_branch`, and `base_commit` filled in — so the tool's monitor phase adopts the PR,
or extend the tool to track hand-made PRs. An untracked hand-made PR will resurface
as `new` on the next scan and produce a duplicate.

## When you cannot produce a fix

Do not guess and do not open a speculative PR. Present the CVE in the report with
everything that was tried — the tool's justification and your own investigation —
and request a team decision. Abandoning a CVE requires that explicit approval.
