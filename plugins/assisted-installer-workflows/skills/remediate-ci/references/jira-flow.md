# Jira flow

Read when Prow Jira filing or reconciliation applies. This file covers two
independent paths; either can run without the other.

Interface: eligible Prow findings → ticket skill input (job identity, type
and tier, branch, dates, streak URLs, distinct PRs where relevant,
cause/evidence/layer/severity and fix directions); independently, open
in-scope Prow cards → verified outcomes `{key, url, action, evidence,
comment, status, blocker}`. A report row or a grant is not a ticket
creation receipt.

No Jira filing for Konflux, in-repo, or unknown sources — ever. The Prow
Jira scope is the only filing scope; the host grant names it explicitly.

## Grouping rule

Finding groups follow the same rule as PRs (see
[patch-flow.md](patch-flow.md)): findings sharing a fix target and cause
are one group, and a correlated periodic/presubmit pair is one group. This
file references that rule rather than restating it. File **one card per
finding group**, not per job.

## Filing eligibility

A group is filing-eligible only when **every** constituent is a Prow
periodic/presubmit job. Mixed-source groups (for example Prow + Konflux
sharing a fix target) are ineligible for Jira: the group is still eligible
for a single PR if it is patch-eligible, but the Prow constituents are
reported separately as human-filed-card candidates, named explicitly in the
human-action rows.

The shared, proven, non-infrastructure cause must meet the
`prow-job-jira-ticket-creation` filing criteria — at least one constituent
job classified Tier 1 (Broken), a non-infrastructure, non-PR-specific root
cause with actionable fix directions, and no matching open issue. PR
eligibility is a separate gate; a complex but clearly diagnosed broken
Prow job can warrant a ticket without a PR.

When filing:

- Discover, load and invoke `prow-job-jira-ticket-creation` for filing. If
  it is unavailable, stop only the filing step and report the missing
  prerequisite; the rest of the run continues.
- Delegate its two open MGMT searches (job name and root-cause keyword),
  its fuzzy-hit inspection, project-metadata validation and its
  description/remote-link format to the skill. In its amended pre-check,
  terminal statuses are excluded with `statusCategory = Done`.
- New record: MGMT Task, component `Assisted-Installer CI Prow`, label
  `Assisted-Installer-CI-Prow`, most recent failing Prow URL as remote
  link. These prescribed create fields are not permission to relabel
  existing issues.
- All constituent job names, types, tiers, streaks and streak URLs go into
  the one card; the description-structure per-job sections instantiate
  once per constituent job.
- Record each tracked cause identifier in both raw and slug-normalized
  form (for example, a marker line inside the per-cause analysis
  sections). The closure marker's `<cause>` is recomputed from the
  recorded identifier at reconciliation time — never from prose and never
  from the current run's finding group. An absent identifier (for example
  on a human-filed card) blocks the closure and is reported as a
  human-action row.

## Serialized job identity (the `remediate-ci` lock key)

The identity is the serialization lock key, **not** the pre-check search
term.

- Compute the hyphen-serialized correlation match key
  `<org>-<repo>-<branch>-<test-as>`, slug-normalized with the same
  per-component 8-hex discriminators as the PR key, whenever **every**
  constituent job resolves to the same unambiguously parseable match key
  (unaffected by whether the correlated twin leg is in the invocation's
  scope).
- Otherwise use the lexicographically smallest normalized full job name in
  the group, compared byte-wise with a raw-token tie-break and the same
  per-component discriminators for lossy components. This covers multi-job
  groups whose constituents parse to distinct match keys (for example
  image-build jobs sharing a repo/branch with different `test-as`): the
  full job name is one component, carrying at most one discriminator.

Serialize ticket creates per job identity **and** per fix target
(repository/branch/cause), and closure comments and transitions per card,
across overlapping invocations via the host. Absent an attestation or a
lock, every grant-covered Jira mutation is declined and reported — the
same try-acquire rule as the PR side; never wait-then-proceed. When the
exclusion is held by another invocation, the contending create or mutation
is declined and reported.

## Job-name pre-check: union of constituent names

Feed the ticket skill's pre-check the union of all constituent full job
names in the finding — both legs of a correlated pair, all jobs in the
group — and list every constituent job name in the filed ticket's body, so
a later single-leg pre-check still matches the card. For each constituent
beginning with a parseable `pull-ci-` or `periodic-ci-` prefix, also
mechanically construct its counterpart name (the `pull-ci-` ↔ `periodic-ci-`
prefix swap) and add it to the union; the constructed name costs nothing
and a non-existent name merely misses. This lets a later opposite
lone-leg pre-check still match the card.

The job-name pre-check search runs once per constituent full job name (and
once per constructed twin name), with candidate sets unioned. The card
body carries real constituent job names only — mechanically constructed
twin names exist only in the pre-check search set.

Hit classification:

- A raw job name matches a constituent full job name in the union: a
  confirmed basis **only after** a card read-back confirms the card tracks
  the same cause/branch. A card whose only matched name tracks a different
  cause is ambiguous — blocked, reported as a human-action row.
- A hit matching only a mechanically constructed twin name corroborates
  reuse only when the card also carries same-cause/branch evidence. A
  twin-only hit without corroboration is ambiguous — blocked, reported as
  a human-action row, no create, no reuse, no suppression of the
  candidate.
- A hit matching only the root-cause-keyword search, with no job-name or
  twin-name match, is promoted to a **root-cause-confirmed match** when a
  read-back of the matched card confirms that its documented root cause
  substantively matches the current finding's root cause. The read-back
  must compare structured root-cause fields — failure layer, error
  signature, affected OCP version, and affected step — not prose
  similarity alone. A root-cause-confirmed match is treated the same as a
  job-name confirmed match for dedup purposes: reuse the card, do not
  create a duplicate. If the structured fields cannot be parsed or
  compared, the hit remains ambiguous.
- A hit matching only the root-cause-keyword search, or no searched name,
  that does not pass the root-cause-confirmed read-back above is
  ambiguous — blocked, never confirmed reuse.
- The same card confirmed via two constituent-name searches unions to one
  confirmed match — reuse, not two matches.
- Two distinct confirmed matching cards for one group: blocked, a
  human-action row, never silent reuse of either.

Interpolate values into the pre-check JQL escaped or sanitized — or match
exact identifiers rather than `text ~` fragments. A pre-check returning a
malformed or ambiguous result (duplicates, truncation, unparseable rows)
is `blocked`, never a match and never a suppression of the candidate.

One confirmed match → reuse the card and no-op; add a new authorized PR
link or evidence only when the existing card does not already carry it.
Uncertain identity, permission, completeness or write result → block the
mutation and reconcile remote state before retrying; no blind retry.

## Reconciliation — runs even on a no-failure week

Independently enumerate open CI cards, even when the detector finds no
current findings. The grant must name all three enumeration queries, the
per-card reads, and the recovery-evidence fetches as permitted operations;
the reads are grant-covered reads, distinct from remediation writes.

1. Primary (label-filtered):
   `project = MGMT AND issuetype = Task AND component = "Assisted-Installer CI Prow" AND labels = "Assisted-Installer-CI-Prow" AND statusCategory != Done`
2. Secondary (component-only):
   `project = MGMT AND component = "Assisted-Installer CI Prow" AND statusCategory != Done`
3. Tertiary (label-only):
   `project = MGMT AND labels = "Assisted-Installer-CI-Prow" AND statusCategory != Done`

Each enumeration is paged completely and confirmed per card before acting,
across any issue type — human metadata/type drift (for example a Bug-typed
card carrying the label) is handled the same as label/component drift. The
secondary and tertiary queries exist to surface cards missing the label or
the component; a card carrying neither is a human-action row, excluded
from the reconciliation denominator, and never the basis for `empty`.

Reuse the component and label values validated by the filing skill's
project-metadata pre-check (or delegate that validation to it), so MGMT
metadata drift is a single blocker rather than a silent empty sweep.
Reconcile other confirmed matching in-scope open Prow tasks surfaced by
the filing pre-check under the same grant. Never sweep generic MGMT
tickets.

For each tracked cause on a card, verify both:

- a fix actually applies to the affected target (a linked merged diff if
  applicable), and
- positive later successful runs of the **same job/branch exercising the
  failing step**.

A skip or quarantine needs evidence of the intended targeted mitigation —
never a claim that the underlying defect is fixed. Do not close a card
that tracks the underlying defect on the strength of a quarantine alone.

Sustained recovery for flaky/intermittent or multi-cause issues requires
**all** runs of the affected job/branch since the fix landed (the
recovery-anchored window; for presubmit, only runs on the affected PRs or
on the shared default branch) to be green, and the closure comment shows
the run count and dates for human audit. A single green run since the fix
landed is one lucky green flake and never establishes sustained recovery;
closure additionally requires at least two consecutive green runs with no
intervening red in the recovery-anchored window, or an explicitly stated
minimum window duration.

Absent jobs, one lucky green flake, a merged PR alone, incomplete history
or an outstanding cause → leave the card open with the reason stated.

For a no-fix closure of a flaky/intermittent or multi-cause card, the
window covers all authenticated runs of the affected job/branch since the
card's most recently tracked failing run (from the card body's recorded
evidence), fetched from authenticated job history with no truncation to
the detector window — the same presubmit scoping applies (runs on the
affected PRs or the shared default branch only). Before the anchor is
used, it is re-fetched from authenticated job history and required to be
an existing failing run of the affected job/branch matching the card's
tracked constituent job identity. The anchor is a floor, not a ceiling —
the window never starts later than the earliest failing run found in
untruncated history. If the anchor cannot be verified, or history is
incomplete, the closure is blocked and reported as a human-action row.

Fetch job-specific recovery evidence, not an independent failure scan.

## Closure comment and transition

Re-read the ticket, PR and runs before writing.

Add a concise closure comment carrying the stable marker:

```text
remediate-ci-closure:<cause>:<fix-or-PR-identity>
```

The marker identifies the cause, the recovery run links and dates, and the
fix or merged PR if applicable. The comment carries only redacted,
public-safe evidence; `/`-leading bot-command-like tokens are sanitized or
linked, never reproduced verbatim, and PR-style close-on-merge keywords
(the full family and its neutralization rules, see
[patch-flow.md](patch-flow.md)) never appear adjacent to a reference
anywhere in the comment.

- `<cause>` — the slug-normalized stable cause identifier (the same
  per-component discriminator rule as the PR key's `<cause>`), derived at
  reconciliation time from the closed card's tracked causes. Never derive
  it from the current run's finding group. An unparseable tracked cause
  is ambiguous — block and report.
- `<fix-or-PR-identity>` —
  - `pr:<org>-<repo>-<PR-number>` when a linked merged PR's merge is the
    verified recovery evidence. With several contributing PRs, use the
    byte-wise smallest `pr:` identity — a deterministic tie-break.
  - `no-fix:<serialized-jira-identity>` when verified recovery exists and
    no linked merged PR does. The identity is derived at reconciliation
    time from the closed card's tracked constituent job names (the union
    list recorded in the card body), covering both the match-key branch
    and the smallest-name branch of the derivation.
  - the same `pr:` form with the human PR's identity for human-PR
    closures.
  - Ambiguous — block the comment and the transition and report a
    human-action row — only when linked merged PR(s) exist but recovery
    cannot be attributed to any of them, or when the card's tracked
    constituents cannot be determined or parsed.

A multi-cause closure emits one marker per tracked cause and is complete
only when every cause's marker is present before transition. The card
body carries real constituent job names only.

The idempotent pre-retry check matches on the stable marker/cause/fix
identity — never on full comment text, which drifts across invocations —
and applies only to comments authored by the session's authenticated
identity (or re-verified to carry the expected recovery evidence). Three
cases:

1. Session-authored marker match → skip the comment, proceed to the
   transition.
2. Foreign marker match whose comment re-verifies as carrying the expected
   recovery evidence → disclose the foreign comment, skip the duplicate
   comment, proceed to the transition, and say so in the report.
   Verification means the session re-fetches the recovery runs from
   authenticated job history for the affected job/branch and compares
   against them; URLs inside the foreign comment are content and are
   never the evidence source.
3. Foreign marker match without verified evidence → disclose, skip the
   transition, and report the card pending/blocked.

Then transition to the supported resolved/closed state and verify both the
comment and the transition. Prefer an atomic comment+transition operation
if the host supports one. On split writes, check for the same evidence
comment before retrying; if the comment fails, do not close; if the
transition fails, disclose the existing comment and leave the card
pending. No redundant transition, reopen, label change or reassignment.
A quiet rerun must not repeat a write.

Report created/reused/closed/blocked counts and URLs.
