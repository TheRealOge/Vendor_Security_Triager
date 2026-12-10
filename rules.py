"""
Triage rules.

Each rule checks one questionnaire answer and says how serious a problem is.
To add a rule, copy one of the entries below and change it. No other file
needs to change.

Rule types:
  expect_yes      The answer must be "Yes". Anything else is flagged.
  expect_no       The answer must be "No". Anything else is flagged.
  max_age_months  The answer is a date (YYYY-MM-DD). Flag it if it is older
                  than the limit, or missing.
  must_be_none    The answer should be "None". Anything else (for example a
                  list of auditor exceptions) is flagged for review.

Severity: High, Medium or Low.
needs_evidence: if True and the vendor says "Yes" but gives no evidence,
the claim is flagged as unsupported.
"""

RULES = [
    # Identity and access
    {"id": "IAM-01", "type": "expect_yes", "severity": "High", "needs_evidence": True,
     "finding": "MFA is not enforced for all user and admin access.",
     "follow_up": "Confirm MFA coverage for workforce, admin and remote access, and provide your IdP policy screenshot."},
    {"id": "IAM-02", "type": "expect_yes", "severity": "Medium", "needs_evidence": False,
     "finding": "SSO (SAML or OIDC) is not supported for customer access.",
     "follow_up": "Can the integration support SAML or OIDC SSO with our identity provider? If not, how are customer accounts provisioned and removed?"},

    # Data protection
    {"id": "DATA-01", "type": "expect_yes", "severity": "High", "needs_evidence": True,
     "finding": "Customer data is not encrypted at rest.",
     "follow_up": "Describe encryption at rest (algorithm, key management, who holds the keys)."},
    {"id": "DATA-02", "type": "expect_yes", "severity": "High", "needs_evidence": False,
     "finding": "Data in transit is not protected with TLS 1.2 or higher.",
     "follow_up": "Confirm minimum TLS version on all external and internal connections."},
    {"id": "DATA-03", "type": "expect_no", "severity": "High", "needs_evidence": False,
     "finding": "Vendor may use our data to train AI models.",
     "follow_up": "Will our data be used to train or fine-tune any AI model? We require a contractual opt-out."},

    # Assurance
    {"id": "SOC2-01", "type": "expect_yes", "severity": "High", "needs_evidence": True,
     "finding": "No SOC 2 Type II report available.",
     "follow_up": "Provide a current SOC 2 Type II report or an equivalent independent assurance report."},
    {"id": "SOC2-02", "type": "max_age_months", "limit": 12, "severity": "Medium", "needs_evidence": False,
     "finding": "SOC 2 report period ended more than 12 months ago.",
     "follow_up": "Provide a bridge letter covering the gap since the report period ended."},
    {"id": "SOC2-03", "type": "must_be_none", "severity": "Medium", "needs_evidence": False,
     "finding": "The service auditor noted exceptions.",
     "follow_up": "For each exception, describe root cause, remediation and the date it was closed."},
    {"id": "SOC2-04", "type": "must_be_none", "severity": "Low", "needs_evidence": False,
     "finding": "The report lists complementary user entity controls (CUECs) we must operate.",
     "follow_up": "Internal action: confirm the owning team for each CUEC before approval."},
    {"id": "PT-01", "type": "max_age_months", "limit": 12, "severity": "Medium", "needs_evidence": False,
     "finding": "No external penetration test in the last 12 months.",
     "follow_up": "Provide the executive summary of your most recent external penetration test and the remediation status of high findings."},

    # Incident response and third parties
    {"id": "IR-01", "type": "expect_yes", "severity": "High", "needs_evidence": True,
     "finding": "No commitment to notify us of a security incident within 72 hours.",
     "follow_up": "Confirm you will notify us within 72 hours of detecting an incident affecting our data, and name the contact."},
    {"id": "TP-01", "type": "expect_yes", "severity": "Medium", "needs_evidence": False,
     "finding": "Sub-processors are not disclosed.",
     "follow_up": "Provide your current sub-processor list, including hosting location for each."},
]

# Phrases that sound like an answer but say nothing an analyst can verify.
VAGUE_PHRASES = [
    "best practice", "industry standard", "as needed", "where applicable",
    "in progress", "planned", "tbd", "n/a", "we take security seriously",
    "periodically", "as appropriate",
]

SEVERITY_POINTS = {"High": 3, "Medium": 2, "Low": 1}
