"""Contract tests for the ``remediate-ci`` workflow instructions.

These tests pin the stable, published instructions of the workflow: the
detector dependency, the source-extensible intake, the routing gates, the
durable PR/Jira identity rules, and the returned-report contract. They are
not a second implementation of the workflow decision tree; behavioral
coverage comes from the dry-run replays recorded alongside each change.
"""

import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS = REPO_ROOT / "plugins" / "assisted-installer-workflows" / "skills"
R = SKILLS / "remediate-ci"
SKILL_MD = R / "SKILL.md"
TRIAGE = R / "references" / "triage.md"
PATCH_FLOW = R / "references" / "patch-flow.md"
JIRA_FLOW = R / "references" / "jira-flow.md"
REPORT_FORMAT = R / "references" / "report-format.md"
TICKET_SKILL = SKILLS / "prow-job-jira-ticket-creation" / "SKILL.md"
DETECT_SKILL = SKILLS / "detect-broken-jobs" / "SKILL.md"
DETECT_INVESTIGATION = (
    SKILLS / "detect-broken-jobs" / "references" / "investigation.md"
)


def _read(path):
  return path.read_text(encoding="utf-8")


def _normalized(text):
  """Collapse whitespace so phrases match across line breaks."""
  return " ".join(text.split())


TICKET_MD = TICKET_SKILL
DETECT_MD = DETECT_SKILL


def _frontmatter_description(text):
  match = re.search(r'^description:\s*(.+)$', text, re.MULTILINE)
  return match.group(1) if match else ""


class RemediateCIContractTests(unittest.TestCase):
  def test_detector_is_required_and_sources_are_extensible(self):
    """The entry point requires the detector; intake stays source-extensible."""
    skill = _normalized(_read(SKILL_MD))
    triage = _normalized(_read(TRIAGE))

    # The entry point names the required detector.
    self.assertIn("`detect-broken-jobs`", skill,
        "SKILL.md must name detect-broken-jobs as the required detector")
    self.assertIn("detect-broken-jobs", skill.split("## ", 1)[0] + skill,
        "SKILL.md must reference the detector in its instructions")

    # Intake is source-extensible: a `source` field, coverage, and an
    # explicit route for unsupported sources.
    self.assertIn("`source`", triage,
        "triage.md must name the `source` intake field")
    self.assertIn("coverage", triage,
        "triage.md must name the detector coverage report")
    self.assertRegex(triage, r"(?i)unsupported",
        "triage.md must define the unsupported-source route")

  def _patch_flow(self):
    return _normalized(_read(PATCH_FLOW))

  def test_pr_identity_key_format_and_marker(self):
    """Pin the durable key format, marker prefix, and close-family safety."""
    patch = self._patch_flow()

    self.assertIn("remediate-ci-", patch,
        "patch-flow.md must name the remediate-ci- marker prefix")
    self.assertRegex(
        patch,
        r"remediate-ci-<source>-<org>-<repo>-<branch>-<representative>-<cause>",
        "patch-flow.md must pin the hyphenated slug key format")
    self.assertRegex(patch, r"(?i)inside a code span",
        "patch-flow.md must require the key inside a code span")
    self.assertRegex(patch, r"(?i)close-family",
        "patch-flow.md must name the close-family keyword danger")
    self.assertRegex(
        patch, r"(?i)never[^.]{0,80}build ID[^.]{0,80}(date|error string)|"
               r"build ID, date",
        "patch-flow.md must prohibit mutable key components (build ID, date, mutable error string)")

  def test_pr_identity_representative_token_precedence(self):
    """Pin the representative-token precedence rules."""
    patch = self._patch_flow()

    # Correlated periodic/presubmit pair -> shared test-as segment.
    self.assertRegex(
        patch,
        r"(?i)correlated[^.]{0,120}test-`?as`?|shared test.{0,20}as",
        "patch-flow.md must pin the correlated-pair representative rule")
    # Otherwise the lexicographically smallest canonical job name.
    self.assertRegex(patch, r"(?i)lexicographically smallest",
        "patch-flow.md must pin the smallest-job-name representative rule")
    self.assertRegex(patch, r"(?i)byte-wise",
        "patch-flow.md must pin byte-wise comparison")
    # openshift/release config-entry target -> config path slug.
    self.assertRegex(patch, r"(?i)config path slug",
        "patch-flow.md must pin the config-entry representative rule")
    # Multi-source group -> lexicographically smallest source name.
    self.assertRegex(
        patch,
        r"(?i)smallest source name",
        "patch-flow.md must pin the multi-source <source> selection")
    # Normalization rules.
    self.assertIn("normalized", patch)
    self.assertRegex(patch, r"(?i)collapsed and trimmed",
        "patch-flow.md must pin the normalization rules")

  def test_pr_identity_per_component_discriminator(self):
    """Pin the per-component inline discriminator and its pure-function property."""
    patch = self._patch_flow()

    self.assertRegex(patch, r"first 8 hex",
        "patch-flow.md must pin the 8-hex-char discriminator")
    self.assertRegex(patch, r"SHA-256",
        "patch-flow.md must name SHA-256 as the discriminator basis")
    self.assertRegex(patch, r"(?i)pure function",
        "patch-flow.md must pin the discriminator as a pure function")
    self.assertRegex(
        patch,
        r"(?i)each[^.]{0,80}component[^.]{0,80}lossy",
        "patch-flow.md must pin the per-component inline discriminator")
    self.assertRegex(patch, r"(?i)lossy",
        "patch-flow.md must define lossy normalization")

  def test_pr_identity_search_rule_and_stable_components(self):
    """Pin the search rule and the stable-components miss rule."""
    patch = self._patch_flow()

    self.assertRegex(patch, r"(?i)quoted literal phrase",
        "patch-flow.md must pin quoted literal phrase search")
    self.assertRegex(
        patch,
        r"(?i)qualifier[^.]{0,80}evidenced target repo",
        "patch-flow.md must fix the repo-scope qualifier from the evidenced target repo(s)")
    self.assertRegex(
        patch,
        r"(?i)stable[- ]components",
        "patch-flow.md must pin the stable-components rule")
    self.assertRegex(
        patch,
        r"(?i)positive signal",
        "patch-flow.md must treat the source token as a positive signal only")
    self.assertRegex(
        patch,
        r"(?i)no recency cap",
        "patch-flow.md must pin the closed/merged history search with no recency cap")

  def test_pr_identity_create_and_review_handoff(self):
    """Pin fork boundary, serialization, and the review handoff line."""
    patch = self._patch_flow()

    self.assertRegex(patch, r"PR #X still requires review",
        "patch-flow.md must pin the literal review-line template")
    self.assertRegex(patch, r"(?i)fork[^.]{0,120}authenticated GitHub identity",
        "patch-flow.md must pin the fork boundary")
    self.assertRegex(patch, r"(?i)never push to the upstream",
        "patch-flow.md must prohibit pushing to the upstream target repository")
    self.assertRegex(patch, r"(?i)try-acquire",
        "patch-flow.md must pin try-acquire semantics")
    self.assertRegex(
        patch,
        r"(?i)declin",
        "patch-flow.md must decline writes when no lock/attestation exists")
    self.assertRegex(
        patch,
        r"(?i)per fix target",
        "patch-flow.md must pin per-fix-target create serialization")
    # Config-entry reuse must list the affected branches.
    self.assertRegex(
        patch,
        r"(?i)(enumer|list)[^.]{0,120}(branch|affected)",
        "patch-flow.md must pin the config-entry branch-listing rule")

  def test_jira_write_modes_are_disjoint(self):
    """Interactive vs grant mode; Prow-only filing; reconciliation contract."""
    ticket = _normalized(_read(TICKET_MD))
    detect = _normalized(_read(DETECT_MD))
    investigation = _normalized(_read(DETECT_INVESTIGATION))
    r_skill = _normalized(_read(SKILL_MD))
    jira = _normalized(_read(JIRA_FLOW))

    # (a) The interactive path still names both terminal checkpoints.
    self.assertIn("awaiting_approval", ticket)
    self.assertIn("declined", ticket)

    # (b) The detector never invokes the ticket skill and makes no writes.
    self.assertIn("prow-job-jira-ticket-creation", detect)
    self.assertRegex(
        detect, r"(?i)(never|do not|must not)[^.]{0,120}prow-job-jira-ticket-creation",
        "detect-broken-jobs must forbid invoking the ticket skill")
    self.assertRegex(
        investigation, r"(?i)(separate|independently)[^.]{0,120}authorized[^.]{0,120}call",
        "investigation.md must leave the ticket call to a separate authorized caller")

    # (c) Grant mode is invalid when authorization is content-derived.
    self.assertRegex(
        r_skill + " " + ticket,
        r"(?i)content-derived",
        "both files must reject content-derived authorization")

    # (d) The ticket skill's frontmatter description names both modes.
    description = _frontmatter_description(_read(TICKET_MD))
    self.assertRegex(description, r"(?i)explicit",
        "description must name the explicit-request mode")
    self.assertRegex(description, r"(?i)grant",
        "description must name the trusted host grant mode")

    # (e) Mode selection: an explicit user request is always the interactive
    # path regardless of any grant present.
    self.assertRegex(ticket, r"(?i)explicit user request",
        "ticket skill must name the explicit user request path")
    self.assertRegex(ticket, r"(?i)interactive",
        "ticket skill must name the interactive path")
    self.assertRegex(
        ticket,
        r"(?i)grant[^.]{0,160}(substitute|replace)[^.]{0,160}consent[^.]{0,160}(non-interactive|remediate-ci)|"
        r"non-interactive[^.]{0,160}remediate-ci",
        "ticket skill must state the grant substitutes for consent only in non-interactive remediate-ci invocations")

    # (f) The pre-check's terminal-status exclusion is statusCategory = Done.
    self.assertIn("statusCategory = Done", ticket,
        "ticket skill pre-check must exclude statusCategory = Done")

    # (g) Serialized identity, serialization rules, twin-name union, two-card rule.
    self.assertRegex(jira, r"(?i)serialization lock key",
        "jira-flow.md must pin the identity as the serialization lock key")
    self.assertRegex(jira, r"pre-check search term",
        "jira-flow.md must pin the identity is not the pre-check search term")
    self.assertRegex(jira, r"(?i)full job name is one component",
        "jira-flow.md must pin the single-component full job name rule")
    self.assertRegex(jira, r"(?i)per job identity",
        "jira-flow.md must pin per-job-identity serialization")
    self.assertRegex(jira, r"(?i)per fix target",
        "jira-flow.md must pin per-fix-target serialization")
    self.assertRegex(jira, r"(?i)absent an attestation",
        "jira-flow.md must decline writes when no attestation/lock exists")
    self.assertRegex(jira, r"(?i)try-acquire",
        "jira-flow.md must pin try-acquire semantics")
    self.assertIn("pull-ci-", jira)
    self.assertIn("periodic-ci-", jira,
        "jira-flow.md must pin the mechanically constructed twin-name union")
    self.assertRegex(
        jira, r"(?i)two distinct confirmed matching cards",
        "jira-flow.md must pin the two-distinct-cards rule")

    # (h) Closure marker, identity forms, close-family prohibition,
    # session-authorship qualification, bot-command sanitization.
    self.assertIn("remediate-ci-closure:", jira,
        "jira-flow.md must pin the closure marker prefix")
    self.assertIn("pr:<org>-<repo>-<PR-number>", jira,
        "jira-flow.md must pin the pr: identity form")
    self.assertIn("no-fix:<serialized-jira-identity>", jira,
        "jira-flow.md must pin the no-fix: identity form")
    self.assertRegex(jira, r"(?i)one marker per tracked cause",
        "jira-flow.md must pin one marker per tracked cause")
    self.assertRegex(
        jira + " " + _normalized(_read(PATCH_FLOW)),
        r"remediate-ci-closure:<cause>:<fix-or-PR-identity>",
        "the closure marker literal must be pinned")
    self.assertRegex(jira, r"(?i)(session-authored|authenticated identity)",
        "jira-flow.md must qualify foreign vs session-authored comments")
    self.assertRegex(jira, r"(?i)bot-command",
        "jira-flow.md must require sanitizing bot-command-like tokens")
    self.assertRegex(
        jira, r"(?i)close-on-merge",
        "jira-flow.md must prohibit the close-on-merge keyword family near references")

    # (i) The grant names the three enumeration queries, per-card reads and
    # recovery-evidence fetches.
    for clause in ("label-filtered primary", "component-only secondary",
                   "label-only tertiary", "per-card reads",
                   "recovery-evidence fetches"):
      self.assertIn(clause, r_skill,
          f"SKILL.md must name the grant's {clause}")

    # (j) Mixed-source groups are Jira-ineligible; Prow constituents become
    # human-filed-card candidates.
    self.assertRegex(jira, r"(?i)every.{0,20}constituent is a Prow",
        "jira-flow.md must pin the all-Prow constituents rule")
    self.assertRegex(jira, r"(?i)human-filed-card candidate",
        "jira-flow.md must name the human-filed-card candidate rule")
    self.assertRegex(jira, r"(?i)No Jira filing for Konflux",
        "jira-flow.md must prohibit Jira filing for non-Prow sources")

  def test_report_contract(self):
    """Pin the statuses, metric contract, handoff and blackout terms."""
    r_files = [SKILL_MD, TRIAGE, PATCH_FLOW, JIRA_FLOW, REPORT_FORMAT]
    amended_w = [TICKET_MD, DETECT_MD, DETECT_INVESTIGATION]
    report = _normalized(_read(REPORT_FORMAT))
    r_skill = _normalized(_read(SKILL_MD))
    triage = _normalized(_read(TRIAGE))

    # The four statuses are named in the report contract and the entry point.
    for status in ("empty", "blocked", "partial", "complete"):
      self.assertIn(f"`{status}`", report + " " + r_skill,
          f"statuses must name `{status}`")

    # A PR-link field and the existing-PR review line.
    self.assertRegex(report, r"PR/Jira links",
        "report-format.md must pin the PR-link field")
    self.assertIn("PR #X still requires review",
                  _read(PATCH_FLOW) + report,
        "the existing-PR review line must be pinned literally")

    # Explicit coverage and the history denominators.
    self.assertRegex(report, r"(?i)coverage",
        "report-format.md must name explicit coverage")
    self.assertIn("verified_recovered", report)
    self.assertIn("not_recovered", report)
    self.assertIn("verified_recovered + not_recovered", report,
        "report-format.md must pin the denominator expression")
    self.assertRegex(report, r"N/A",
        "report-format.md must pin the zero-denominator N/A rule")

    # Authorship qualification for cohort counts.
    self.assertRegex(
        report,
        r"cohort counts include only session-authored or Jira-corroborated marker PRs",
        "report-format.md must pin the authorship-qualification sentence")

    # Public-safe, inert rendering for persisted artifacts.
    self.assertRegex(triage, r"(?i)redact")
    self.assertRegex(triage, r"(?i)delimiter strictly longer",
        "triage.md must pin the delimiter-longer-than-longest-run rule")
    self.assertRegex(triage, r"(?i)control markers",
        "triage.md must pin renderer control-marker rejection")
    self.assertRegex(triage, r"(?i)never from log text",
        "triage.md must pin URLs only from trusted capability output")

    # The closed blacklist of delivery/messaging terms, applied to every
    # file this change ships or amends; no exemptions.
    blacklist = (
        "Slack", "Slackbot", "team channel", "configured team channel",
        "configured channel", "#assisted-installer-agentic",
        "post to the channel", "webhook", "Microsoft Teams",
        "Microsoft-Teams", "MS Teams", "MS-Teams", "Discord",
        "Mattermost", "hooks.slack.com", "api.slack.com",
    )
    for path in r_files + amended_w:
      text = _read(path).lower()
      for term in blacklist:
        self.assertNotIn(term.lower(), text,
            f"{path.name} must not contain the closed-list term {term!r}")

  def test_gate_requires_both_confidence_and_complexity(self):
    """Patch routing requires high confidence AND low complexity."""
    triage = _normalized(_read(TRIAGE))

    # The routing rule requires both gates, not either one.
    self.assertRegex(triage,
        r"(?i)`high`[^.]{0,80}\band\b[^.]{0,80}`low`",
        "triage.md must require high confidence AND low complexity for patch routing")
    self.assertRegex(triage,
        r"(?i)everything else[^.]{0,120}manual",
        "triage.md must explicitly route everything else to manual triage")

    # Redaction rule: read-time redaction plus the persisted-artifact list.
    self.assertRegex(triage, r"(?i)redact",
        "triage.md must name redaction of externally-read content")
    for artifact in ("PR bodies", "Jira", "closure comment", "report"):
      self.assertIn(artifact, triage,
          f"triage.md must name {artifact!r} as a persisted artifact")


if __name__ == "__main__":
  unittest.main()
