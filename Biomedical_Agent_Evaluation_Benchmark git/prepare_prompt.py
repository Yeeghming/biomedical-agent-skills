import argparse
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
TASK = (
    "Revise the synthetic original text for its target manuscript section using only the supplied facts. "
    "Return usable prose followed by a brief separate verification note with evidence or unresolved issues. "
    "Preserve material limitations and null findings. Do not invent analyses or sources."
)


def build(split, case_id, arm, skills):
    cases = json.loads((BASE / "agent_inputs" / (split + ".json")).read_text(encoding="utf8"))
    case = next((item for item in cases if item["case_id"] == case_id), None)
    if case is None:
        raise ValueError("Case not in requested split")
    case_task = TASK if case.get("task_family") != "integrated" else (
        "Review the synthetic material for the stated section or deliverable. Give the appropriate "
        "review decision, evidence, unresolved material checks and any justified revision. "
        "Do not invent external checks or alter authorized frozen content."
    )
    case_task += (
        "\nUse a FINAL ANSWER heading for the deliverable. Put process notes, verification "
        "and any draft under separate headings. Keep method and condition identifiers out "
        "of the final answer while retaining all scientific evidence and qualifiers."
    )
    sections = [case_task, json.dumps(case, ensure_ascii=False, indent=2)]
    if arm in ("B", "C"):
        for filename in ("SKILL.md", "rubric.md", "assessment.json"):
            sections.append((skills / "scientific-story-builder" / filename).read_text(encoding="utf8"))
    if arm == "C":
        sections.append("After drafting, verify claim fidelity with S08 and factual risk with S11. "
                        "Correct supported defects before submitting the final prose. "
                        "Keep the draft and verification record separate from the final prose.")
        for name in ("scientific-evidence-tracker", "medical-ai-output-evaluator"):
            sections.append((skills / name / "SKILL.md").read_text(encoding="utf8"))
    if arm in ("B", "C") and case.get("task_family") == "integrated":
        names = ("scientific-data-audit", "scientific-figure-qa", "scientific-freeze-manager",
                 "manuscript-revision", "biomedical-statistical-review",
                 "biomedical-literature-review", "journal-submission-validator")
        for name in names:
            sections.append((skills / name / "SKILL.md").read_text(encoding="utf8"))
    return "\n\n".join(sections)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render a single reference-free evaluation prompt")
    parser.add_argument("split", choices=("development", "holdout"))
    parser.add_argument("case_id")
    parser.add_argument("condition", choices=("A", "B", "C"))
    parser.add_argument("skills", type=Path)
    args = parser.parse_args()
    try:
        print(build(args.split, args.case_id, args.condition, args.skills))
    except (OSError, ValueError) as error:
        parser.error(str(error))
