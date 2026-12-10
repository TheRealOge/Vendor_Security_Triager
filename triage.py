"""
Vendor security questionnaire triager.

Reads a vendor's questionnaire answers (CSV), applies the rules in rules.py,
and writes a short triage report: flagged items, a suggested risk rating,
and follow-up questions for the vendor.

Usage:
    python triage.py sample_data/northwind_payments.csv
    python triage.py sample_data/northwind_payments.csv --as-of 2026-12-01
    python triage.py sample_data/northwind_payments.csv --llm   (optional AI summary)

The tool does the first pass. An analyst still reviews the evidence and makes
the decision.
"""

import argparse
import csv
import os
import sys
from datetime import date
from pathlib import Path

from rules import RULES, SEVERITY_POINTS, VAGUE_PHRASES


# ---------- 1. Read the questionnaire ----------

def load_questionnaire(path):
    """Return the vendor name and a dict of answers keyed by question ID."""
    answers = {}
    vendor = Path(path).stem.replace("_", " ").title()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            qid = row["id"].strip()
            if qid == "VENDOR":
                vendor = row["answer"].strip()
                continue
            answers[qid] = {
                "question": row["question"].strip(),
                "answer": row["answer"].strip(),
                "evidence": row.get("evidence", "").strip(),
            }
    return vendor, answers


# ---------- 2. Apply the rules ----------

NO_EVIDENCE = 'Answered "Yes" but gave no evidence.'


def months_between(earlier, later):
    return (later.year - earlier.year) * 12 + (later.month - earlier.month)


def check_rule(rule, item, as_of):
    """Return a reason string if the rule fails, otherwise None."""
    answer = item["answer"]
    low = answer.lower()

    if rule["type"] == "expect_yes":
        if not low.startswith("yes"):
            return f'Answered "{answer or "blank"}".'
        if rule.get("needs_evidence") and not item["evidence"]:
            return NO_EVIDENCE

    elif rule["type"] == "expect_no":
        if not low.startswith("no"):
            return f'Answered "{answer or "blank"}".'

    elif rule["type"] == "max_age_months":
        try:
            when = date.fromisoformat(answer)
        except ValueError:
            return f'Date missing or unreadable ("{answer or "blank"}").'
        age = months_between(when, as_of)
        if age > rule["limit"]:
            return f"{age} months old (limit {rule['limit']})."

    elif rule["type"] == "must_be_none":
        if low not in ("none", "no", "0"):
            return f"Vendor listed: {answer}"

    return None


def triage(answers, as_of):
    flags = []

    # Rule-based checks
    for rule in RULES:
        item = answers.get(rule["id"])
        if item is None:
            flags.append({**rule, "reason": "Question not answered."})
            continue
        reason = check_rule(rule, item, as_of)
        if reason == NO_EVIDENCE:
            # The vendor claims the control, but we can't sign off on a claim alone.
            flags.append({**rule, "reason": reason,
                          "finding": "Control claimed without supporting evidence."})
        elif reason:
            flags.append({**rule, "reason": reason})

    # Vague-answer check across every answer
    flagged_ids = {f["id"] for f in flags}
    for qid, item in answers.items():
        if qid in flagged_ids:
            continue
        hits = [p for p in VAGUE_PHRASES if p in item["answer"].lower()]
        if hits:
            flags.append({
                "id": qid, "severity": "Low",
                "finding": "Vague answer that cannot be verified.",
                "reason": f'Uses "{hits[0]}": {item["answer"]}',
                "follow_up": f'Please give a specific, evidenced answer to: "{item["question"]}"',
            })
    return flags


def risk_rating(flags):
    """High if any High flag or score of 8+; Medium at 3+; otherwise Low."""
    score = sum(SEVERITY_POINTS[f["severity"]] for f in flags)
    if any(f["severity"] == "High" for f in flags) or score >= 8:
        return "High", score
    if score >= 3:
        return "Medium", score
    return "Low", score


# ---------- 3. Optional AI summary ----------

def llm_summary(vendor, flags):
    """Ask Claude for a plain-English summary for the business owner.

    Needs the 'anthropic' package and an ANTHROPIC_API_KEY environment
    variable. If either is missing, the report is produced without it.
    """
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return "_AI summary skipped: ANTHROPIC_API_KEY is not set._"
    try:
        import anthropic
    except ImportError:
        return "_AI summary skipped: run `pip install anthropic` first._"

    findings = "\n".join(f"- [{f['severity']}] {f['id']}: {f['finding']} ({f['reason']})" for f in flags)
    prompt = (
        f"You are a third-party security risk analyst. Vendor: {vendor}.\n"
        f"Flagged findings from a questionnaire review:\n{findings}\n\n"
        "Write 3 to 5 sentences for a non-technical business owner: what the main risks are, "
        "what must be resolved before approval, and what can be accepted with conditions. "
        "Do not invent facts beyond the findings."
    )
    try:
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception as e:  # network, auth, etc.
        return f"_AI summary failed: {e}_"


# ---------- 4. Write the report ----------

def build_report(vendor, flags, as_of, summary=None):
    rating, score = risk_rating(flags)
    order = {"High": 0, "Medium": 1, "Low": 2}
    flags = sorted(flags, key=lambda f: order[f["severity"]])

    lines = [
        f"# Triage report: {vendor}",
        "",
        f"- **Review date:** {as_of.isoformat()}",
        f"- **Suggested risk rating:** {rating} (score {score})",
        f"- **Items flagged:** {len(flags)}",
        "",
        "> First-pass triage only. An analyst must review the evidence before any risk decision.",
        "",
    ]
    if summary:
        lines += ["## Summary for the business owner", "", summary, ""]

    lines += ["## Flagged items", "", "| Severity | ID | Finding | Why |", "|---|---|---|---|"]
    for f in flags:
        why = f["reason"].replace("|", "/")
        lines.append(f"| {f['severity']} | {f['id']} | {f['finding']} | {why} |")

    internal = [f for f in flags if f["follow_up"].startswith("Internal action")]
    external = [f for f in flags if f not in internal]

    lines += ["", "## Follow-up questions for the vendor", ""]
    lines += [f"{i}. ({f['id']}) {f['follow_up']}" for i, f in enumerate(external, 1)] or ["None."]
    if internal:
        lines += ["", "## Internal actions", ""]
        lines += [f"- ({f['id']}) {f['follow_up'].replace('Internal action: confirm', 'Confirm')}" for f in internal]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Triage a vendor security questionnaire.")
    parser.add_argument("questionnaire", help="Path to the vendor's questionnaire CSV")
    parser.add_argument("--as-of", help="Review date YYYY-MM-DD (default: today)")
    parser.add_argument("--llm", action="store_true", help="Add an AI-written summary (needs API key)")
    parser.add_argument("--out", default="reports", help="Folder for the report")
    args = parser.parse_args()

    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    vendor, answers = load_questionnaire(args.questionnaire)
    flags = triage(answers, as_of)
    summary = llm_summary(vendor, flags) if args.llm else None
    report = build_report(vendor, flags, as_of, summary)

    Path(args.out).mkdir(exist_ok=True)
    out_path = Path(args.out) / (Path(args.questionnaire).stem + "_triage.md")
    out_path.write_text(report, encoding="utf-8")

    rating, score = risk_rating(flags)
    print(f"{vendor}: {len(flags)} items flagged, suggested rating {rating} (score {score})")
    print(f"Report written to {out_path}")


if __name__ == "__main__":
    sys.exit(main())
