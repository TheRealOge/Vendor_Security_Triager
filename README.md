# Vendor Security Questionnaire Triager

A small Python tool that does the first pass on a vendor security questionnaire. It flags weak, missing, vague or unsupported answers. It also suggests a risk rating and drafts the follow-up questions to send back to the vendor.

## The problem

A third-party security review starts with an analyst reading every questionnaire answer and every SOC 2 report to find what matters. That reading is slow, and it is inconsistent: two analysts can miss different things. Answers like "we follow industry standard practices" can pass a busy review unchallenged. As vendor volume grows, the first pass becomes the bottleneck.

## What it does

1. **Reads** a vendor's questionnaire answers from a CSV file.
2. **Applies rules** from `rules.py`. A rule can expect a "Yes" (MFA, encryption, 72-hour breach notification) or a "No" (our data used to train AI models). It can check a date is recent enough (SOC 2 report period, last pen test), or flag a list for review (auditor exceptions, CUECs).
3. **Checks the evidence.** A "Yes" on a critical control with no evidence attached is flagged as an unsupported claim.
4. **Flags vague answers** in any question ("periodically", "where applicable", "planned").
5. **Scores** the findings by severity and suggests a rating of High, Medium or Low.
6. **Writes a report** with the flagged items, follow-up questions for the vendor, and internal actions (for example, assigning owners for CUECs).
7. **Optional AI summary.** With `--llm` and an Anthropic API key, it asks Claude for a plain-English summary for the business owner. The model only sees the findings, never the raw questionnaire, and it is told not to add facts.

## Quick start

Requires Python 3.9+. No packages are needed for the core tool.

```bash
python triage.py sample_data/northwind_payments.csv --as-of 2026-12-09
python triage.py sample_data/bluepeak_analytics.csv --as-of 2026-12-09
```

Reports are written to `reports/`. Two fictional vendors are included:

| Vendor | Result | Why |
|---|---|---|
| Northwind Payments | High, 9 items flagged | MFA claimed without evidence, possible AI training on our data, no 72-hour breach notice, SOC 2 18 months old with 2 exceptions, pen test 22 months old |
| BluePeak Analytics | Low, 1 item flagged | Clean answers with evidence; one CUEC needs an internal owner |

Optional AI summary:

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your_key
python triage.py sample_data/northwind_payments.csv --llm
```

## Adding a rule

Open `rules.py`, copy an existing entry, and change the ID, type, severity, finding and follow-up. For example, to require a SOC 2 bridge letter, or flag vendors hosting data outside Canada. Nothing else needs to change.

## Input format

A CSV with columns `id, question, answer, evidence`. An optional first row with `id` set to `VENDOR` gives the vendor's name. Rule IDs (for example `IAM-01`) must match the question IDs in the CSV.

## Limits

- **This is triage, not a risk decision.** An analyst still reads the evidence, applies judgement and signs off.
- Rules only check what they are written to check. A well-worded answer can still be wrong.
- The vague-answer check is keyword-based, so it can miss vague answers or flag reasonable ones.
- The AI summary can misread findings. It is a drafting aid for the business owner, not an input to the rating.
- All data in `sample_data/` is fictional.

## Possible next steps

- Read answers directly from a GRC platform or ticketing system export.
- Pull SOC 2 report period, exceptions and CUECs from the report PDF.
- Weight the rating by vendor tier (data sensitivity and criticality).
- Track turnaround time per review to show bottlenecks on a dashboard.
