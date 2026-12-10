# Triage report: Northwind Payments (fictional)

- **Review date:** 2026-12-09
- **Suggested risk rating:** High (score 19)
- **Items flagged:** 9

> First-pass triage only. An analyst must review the evidence before any risk decision.

## Flagged items

| Severity | ID | Finding | Why |
|---|---|---|---|
| High | IAM-01 | Control claimed without supporting evidence. | Answered "Yes" but gave no evidence. |
| High | DATA-03 | Vendor may use our data to train AI models. | Answered "Only anonymized data where applicable". |
| High | IR-01 | No commitment to notify us of a security incident within 72 hours. | Answered "We follow industry standard notification practices". |
| Medium | IAM-02 | SSO (SAML or OIDC) is not supported for customer access. | Answered "Planned for next year". |
| Medium | SOC2-02 | SOC 2 report period ended more than 12 months ago. | 18 months old (limit 12). |
| Medium | SOC2-03 | The service auditor noted exceptions. | Vendor listed: 2 exceptions: terminated user access not removed within SLA; change approvals missing for 3 of 25 samples |
| Medium | PT-01 | No external penetration test in the last 12 months. | 22 months old (limit 12). |
| Low | SOC2-04 | The report lists complementary user entity controls (CUECs) we must operate. | Vendor listed: Customer manages user provisioning; customer reviews access quarterly |
| Low | BCP-01 | Vague answer that cannot be verified. | Uses "periodically": Periodically |

## Follow-up questions for the vendor

1. (IAM-01) Confirm MFA coverage for workforce, admin and remote access, and provide your IdP policy screenshot.
2. (DATA-03) Will our data be used to train or fine-tune any AI model? We require a contractual opt-out.
3. (IR-01) Confirm you will notify us within 72 hours of detecting an incident affecting our data, and name the contact.
4. (IAM-02) Can the integration support SAML or OIDC SSO with our identity provider? If not, how are customer accounts provisioned and removed?
5. (SOC2-02) Provide a bridge letter covering the gap since the report period ended.
6. (SOC2-03) For each exception, describe root cause, remediation and the date it was closed.
7. (PT-01) Provide the executive summary of your most recent external penetration test and the remediation status of high findings.
8. (BCP-01) Please give a specific, evidenced answer to: "How often is your disaster recovery plan tested?"

## Internal actions

- (SOC2-04) Confirm the owning team for each CUEC before approval.
