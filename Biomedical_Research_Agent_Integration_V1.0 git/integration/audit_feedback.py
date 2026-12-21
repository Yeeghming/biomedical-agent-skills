"""Run the frozen Toolkit's C06 synthetic example and wrap its actual stdout."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("toolkit_dir", type=Path)
parser.add_argument("template", type=Path)
parser.add_argument("output_dir", type=Path)
args = parser.parse_args()
identity = json.loads(args.template.read_text(encoding="utf-8-sig"))
if identity.get("schema") != "biomedical-workbench/agent-feedback" or identity.get("version") != 1:
    parser.error("A workbench feedback template is required")
argv = [sys.executable, "-B", "toolkit.py", "data-audit", "example/visits.csv",
        "--key", "subject", "--key", "visit", "--rules", "example/audit_rules.json"]
run = subprocess.run(argv, cwd=args.toolkit_dir, capture_output=True, check=True)
audit = json.loads(run.stdout)
args.output_dir.mkdir(parents=True, exist_ok=True)
(args.output_dir / "c06-raw.json").write_bytes(run.stdout)
result = {
    **identity,
    "status": "completed",
    "completed": ["Ran the frozen C06 data-audit command on the bundled synthetic visits fixture."],
    "deliverables": ["integration/demo/c06-raw.json"],
    "evidence": ["Frozen Toolkit V0.5.1 stdout, retained without transformation."],
    "tests": ["CLI exit status 0; stdout parsed as JSON."],
    "verification": ["Technical checks only. Review duplicate keys and rule findings in the raw JSON."],
    "filesForGPT": ["integration/demo/c06-raw.json"],
}
(args.output_dir / "c06-feedback.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print("C06 exit 0; raw JSON preserved. Result keys:", ", ".join(audit))

