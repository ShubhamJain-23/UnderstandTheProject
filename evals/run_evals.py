#!/usr/bin/env python3
"""Automated verification suite for project-interview-coach."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVALS_DIR.parent
SKILL_DIR = ROOT_DIR / "project-interview-coach"
MAP_SCRIPT = SKILL_DIR / "scripts" / "map_project.py"
FIXTURES_DIR = EVALS_DIR / "fixtures"

sys.path.insert(0, str(ROOT_DIR / "scripts"))
from bump_version import check_consistency  # noqa: E402

EXPECTED_QUESTIONS = [
    "Which AI tools did you use, and for which parts?",
    "Tell me about a time the AI gave you wrong code. How did you notice?",
    "How did you verify code you didn't write yourself?",
    "Which AI suggestion did you reject, and why?",
    "Trace one button click from the screen to the database and back.",
    "What breaks if I delete this function?",
    "Which part of your code are you least happy with?",
    "Where is the same logic repeated?",
    "A user says login works on your laptop but not on the live site. Where do you look first?",
    "This page takes 10 seconds to load. How do you find the cause?",
    "Add a new field to this form. Which files must change?",
    "Where are your API keys and passwords stored? Are any in GitHub?",
    "Can one user see another's data by changing an ID in the URL?",
    "What happens if the submit button is clicked twice?",
    "What happens if a third-party API is slow or down?",
    "What did you deliberately leave out, and why?",
    "Has a real person used it? What did they say?",
    "How did you measure any improvement you claim on your resume?",
    "What is one thing you don't understand fully yet?",
]


def run_mapper(target: Path, fmt: str = "json") -> tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(MAP_SCRIPT), str(target), "--format", fmt],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout, proc.stderr


def test_skill_structure_and_content() -> None:
    expected_files = [
        SKILL_DIR / "SKILL.md",
        SKILL_DIR / "references" / "analysis.md",
        SKILL_DIR / "references" / "teaching.md",
        SKILL_DIR / "references" / "interview.md",
        SKILL_DIR / "references" / "question-bank.md",
        SKILL_DIR / "scripts" / "map_project.py",
        SKILL_DIR / "assets" / "project-map.md",
        SKILL_DIR / "assets" / "progress.md",
    ]
    for path in expected_files:
        assert path.is_file(), f"Missing skill file: {path}"

    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "name: project-interview-coach" in skill_text
    assert (
        "description: Teaches students their own coding project from the actual code, then runs a mock interview on it."
        in skill_text
    )
    assert "claude.ai" in skill_text and "progress.md" in skill_text

    qbank = (SKILL_DIR / "references" / "question-bank.md").read_text(encoding="utf-8")
    for question in EXPECTED_QUESTIONS:
        assert question in qbank, f"Missing prompt question in question-bank.md: {question}"

    print("[PASS] Skill layout, frontmatter, and 19 required questions verified")


def test_fixture_self_written() -> None:
    target = FIXTURES_DIR / "01-self-written-small"
    code, out, err = run_mapper(target, "json")
    assert code == 0, f"Mapper failed: {err}"
    data = json.loads(out)

    langs = {x["language"] for x in data["languages"]}
    assert "Python" in langs, f"Expected Python in languages, got {langs}"
    assert any(ep["file"] == "expenses/cli.py" for ep in data["entry_points"]), data["entry_points"]
    assert "tests/test_cli.py" in data["tests"], data["tests"]
    assert data["capability_clues"].get("testing") == ["pytest"], data["capability_clues"]
    assert not data["env_hygiene"]["committed_env_warning"]
    print("[PASS] Fixture 01 (small self-written CLI) scanned accurately")


def test_fixture_ai_generated_and_secret_safety() -> None:
    target = FIXTURES_DIR / "02-ai-generated-app"
    for fmt in ("json", "markdown"):
        code, out, err = run_mapper(target, fmt)
        assert code == 0, f"Mapper failed ({fmt}): {err}"
        assert "fixture_do_not_expose_value" not in out, f"Secret leaked in {fmt} output!"

    code, out, _ = run_mapper(target, "json")
    data = json.loads(out)
    route_lines = {f"{r['file']}:{r['line']}" for r in data["routes"]}
    assert any(loc.startswith("server.js:") for loc in route_lines), data["routes"]
    assert len([r for r in data["routes"] if r["file"] == "server.js"]) >= 4, data["routes"]
    assert data["env_hygiene"]["committed_env_warning"] is True, data["env_hygiene"]
    assert ".env" in data["env_hygiene"]["secret_files_skipped"], data["env_hygiene"]
    print("[PASS] Fixture 02 (mostly AI-generated app) routes, env warning, and secret redaction verified")


def test_fixture_mismatched_resume() -> None:
    target = FIXTURES_DIR / "03-mismatched-resume-app"
    code, out, err = run_mapper(target, "json")
    assert code == 0, f"Mapper failed: {err}"
    data = json.loads(out)

    all_deps = {
        dep.lower()
        for m in data["manifests"]
        for dep in m.get("dependencies", []) + m.get("dev_dependencies", [])
    }
    assert "fastapi" in all_deps
    assert "pyjwt" not in all_deps and "redis" not in all_deps and "bcrypt" not in all_deps
    assert not any("dockerfile" in d.lower() or "workflows" in d.lower() for d in data["docs_and_infra"])
    assert any("app.py:" in f"{r['file']}:{r['line']}" for r in data["routes"])
    print("[PASS] Fixture 03 (mismatched resume claims) dependency/infra reality captured for Stage 0")


def test_zip_mode_and_zip_slip_guard() -> None:
    src = FIXTURES_DIR / "01-self-written-small"
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        valid_zip = tmp_dir / "student_upload.zip"
        with zipfile.ZipFile(valid_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for item in src.rglob("*"):
                if item.is_file():
                    rel = item.relative_to(src).as_posix()
                    zf.write(item, f"expense-cli-main/{rel}")
            # Noise directory inside zip should be skipped cleanly
            zf.writestr("expense-cli-main/node_modules/fake/index.js", "console.log('noise');")

        code, out, err = run_mapper(valid_zip, "json")
        assert code == 0, f"Zip scan failed: {err}"
        data = json.loads(out)
        assert data["source_type"] == "zip"
        assert any(ep["file"] == "expenses/cli.py" for ep in data["entry_points"]), data["entry_points"]
        assert not any("node_modules" in line for line in data["tree"])

        bad_zip = tmp_dir / "malicious.zip"
        with zipfile.ZipFile(bad_zip, "w") as zf:
            zf.writestr("../../outside.txt", "evil")
        bad_code, _, bad_err = run_mapper(bad_zip, "json")
        assert bad_code != 0 and "Unsafe zip member path" in bad_err, (bad_code, bad_err)

    print("[PASS] Zip upload mode (claude.ai simulation) and Zip-Slip protection verified")


def test_skill_package() -> None:
    pkg_path = ROOT_DIR / "project-interview-coach.skill"
    assert pkg_path.is_file(), f"Missing packaged archive: {pkg_path}"
    expected_entries = {
        "project-interview-coach/SKILL.md",
        "project-interview-coach/references/analysis.md",
        "project-interview-coach/references/teaching.md",
        "project-interview-coach/references/interview.md",
        "project-interview-coach/references/question-bank.md",
        "project-interview-coach/scripts/map_project.py",
        "project-interview-coach/assets/project-map.md",
        "project-interview-coach/assets/progress.md",
    }
    with zipfile.ZipFile(pkg_path, "r") as zf:
        names = set(zf.namelist())
    assert expected_entries == names, f"Archive mismatch: extra={names - expected_entries}, missing={expected_entries - names}"
    print("[PASS] Packaged .skill archive verified (exact 8 POSIX entries)")


def test_version_consistency() -> None:
    errs = check_consistency()
    assert not errs, f"Version drift detected: {errs}"
    print("[PASS] Version consistency across VERSION, SKILL.md, CHANGELOG.md, and README.md verified")


def main() -> int:
    test_version_consistency()
    test_skill_structure_and_content()
    test_skill_package()
    test_fixture_self_written()
    test_fixture_ai_generated_and_secret_safety()
    test_fixture_mismatched_resume()
    test_zip_mode_and_zip_slip_guard()
    print("ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
