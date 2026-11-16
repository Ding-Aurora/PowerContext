"""Validate and export real run evidence; never manufacture missing records."""
import hashlib
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET


REQUIRED = (
    "ingest.json", "database-query.json", "context.json", "minimax.json",
    "before.py", "after.py", "change.patch", "tests-before.json", "tests-after.json",
    "before.xml", "after.xml", "state-written.json", "state-verified.json", "resume.json",
    "spec-update.json",
)


def sha(path):
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def audit(directory):
    directory = Path(directory)
    missing = [name for name in REQUIRED if not (directory / name).is_file()]
    if missing:
        raise ValueError("Missing live evidence: " + ", ".join(missing))
    load = lambda name: json.loads((directory / name).read_text(encoding="utf-8"))
    before, after = load("tests-before.json"), load("tests-after.json")
    if before["exit_code"] != 1 or after["exit_code"] != 0:
        raise ValueError("Expected functional failure before and success after")
    if before["tests_sha256"] != after["tests_sha256"]:
        raise ValueError("Tests changed between before and after")
    for phase, record in (("before", before), ("after", after)):
        if record["code_sha256"] != sha(directory / f"{phase}.py"):
            raise ValueError(f"{phase} code snapshot does not match test record")
        report = ET.parse(directory / f"{phase}.xml").getroot()
        if not list(report.iter("testcase")) or list(report.iter("error")) or list(report.iter("skipped")):
            raise ValueError(f"Invalid {phase} test report")
        if phase == "after" and list(report.iter("failure")):
            raise ValueError("After report contains failures")
    if sha(directory / "before.py") == sha(directory / "after.py"):
        raise ValueError("No code modification")
    model = load("minimax.json")
    if model["generated_code"] != (directory / "after.py").read_text(encoding="utf-8"):
        raise ValueError("Candidate does not match recorded model output")
    if not model.get("messages") or not model.get("response_id"):
        raise ValueError("Missing MiniMax request or response identity")
    saved = load("state-verified.json")["entry"]
    restored = load("resume.json")["previous_state"]["hits"]
    if not any(hit["citation"] == saved["citation"] and hit["text"] == saved["text"] for hit in restored):
        raise ValueError("Verified PowerContext memory was not recovered")
    update = load("spec-update.json")
    if update["before_sha256"] == update["after_sha256"] or not update["retrieved_updated_content"]:
        raise ValueError("Specification update was not retrieved")
    return {"status": "evidence-consistent", "files": {name: sha(directory / name) for name in REQUIRED},
            "note": "Consistency checks do not replace clean-environment judge execution."}


def export(directory, destination):
    manifest = audit(directory)
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    for name in REQUIRED:
        shutil.copyfile(Path(directory) / name, destination / name)
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
