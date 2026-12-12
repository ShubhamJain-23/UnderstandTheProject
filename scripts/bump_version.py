#!/usr/bin/env python3
"""Single-source-of-truth SemVer manager, drift checker, and POSIX .skill packager."""

from __future__ import annotations

import argparse
import datetime
import re
import sys
import zipfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_DIR / "project-interview-coach"
VERSION_FILE = REPO_DIR / "VERSION"
SKILL_MD = SKILL_DIR / "SKILL.md"
CHANGELOG_MD = REPO_DIR / "CHANGELOG.md"
README_MD = REPO_DIR / "README.md"

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


def read_version() -> str:
    """Read the active SemVer string from VERSION."""
    return VERSION_FILE.read_text(encoding="utf-8").strip()


def check_consistency() -> list[str]:
    """Verify VERSION matches SKILL.md, CHANGELOG.md, and README.md."""
    v = read_version()
    errors: list[str] = []
    if not SEMVER_RE.match(v):
        errors.append(f"VERSION '{v}' is not valid SemVer X.Y.Z")

    skill_txt = SKILL_MD.read_text(encoding="utf-8")
    if not re.search(rf"^version:\s*{re.escape(v)}\s*$", skill_txt, flags=re.MULTILINE):
        errors.append(f"project-interview-coach/SKILL.md frontmatter missing 'version: {v}'")

    chg_txt = CHANGELOG_MD.read_text(encoding="utf-8")
    if f"## [{v}]" not in chg_txt:
        errors.append(f"CHANGELOG.md missing heading '## [{v}]'")

    if README_MD.exists() and f"v{v}" not in README_MD.read_text(encoding="utf-8"):
        errors.append(f"README.md missing 'v{v}'")

    return errors


def _bump_semver(current: str, target: str) -> str:
    if SEMVER_RE.match(target):
        return target
    major, minor, patch = (int(x) for x in current.split("."))
    if target == "major":
        return f"{major + 1}.0.0"
    if target == "minor":
        return f"{major}.{minor + 1}.0"
    if target == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"Unsupported bump target: {target}")


def package_skill() -> Path:
    """Build project-interview-coach.skill with POSIX paths and no __pycache__."""
    out_zip = REPO_DIR / "project-interview-coach.skill"
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath in sorted(SKILL_DIR.rglob("*")):
            if fpath.is_file() and "__pycache__" not in fpath.parts:
                rel = fpath.relative_to(REPO_DIR).as_posix()
                zf.write(fpath, rel)
    return out_zip


def apply_bump(target: str, note: str, do_package: bool) -> None:
    """Update VERSION, SKILL.md, CHANGELOG.md, README.md, and optionally rebuild .skill."""
    old = read_version()
    new = _bump_semver(old, target)
    today = datetime.date.today().isoformat()

    VERSION_FILE.write_text(new + "\n", encoding="utf-8")

    stxt = SKILL_MD.read_text(encoding="utf-8")
    if re.search(r"^version:\s*\S+", stxt, flags=re.MULTILINE):
        stxt = re.sub(r"^version:\s*\S+", f"version: {new}", stxt, count=1, flags=re.MULTILINE)
    else:
        stxt = stxt.replace("name: project-interview-coach\n", f"name: project-interview-coach\nversion: {new}\n", 1)
    SKILL_MD.write_text(stxt, encoding="utf-8")

    chg = CHANGELOG_MD.read_text(encoding="utf-8")
    if f"## [{new}]" not in chg:
        entry = f"## [{new}] - {today}\n### Changed\n- {note or 'Version bump.'}\n\n"
        anchor = re.search(r"^## \[", chg, flags=re.MULTILINE)
        if anchor:
            idx = anchor.start()
            chg = chg[:idx] + entry + chg[idx:]
        else:
            chg = chg.rstrip() + "\n\n" + entry
        CHANGELOG_MD.write_text(chg, encoding="utf-8")

    if README_MD.exists():
        rtxt = README_MD.read_text(encoding="utf-8")
        rtxt = rtxt.replace(f"v{old}", f"v{new}")
        README_MD.write_text(rtxt, encoding="utf-8")

    print(f"Bumped project-interview-coach: {old} -> {new}")
    if do_package:
        pkg = package_skill()
        print(f"Packaged {pkg}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage SemVer versioning for project-interview-coach.")
    parser.add_argument("target", nargs="?", help="major | minor | patch | X.Y.Z")
    parser.add_argument("--check", action="store_true", help="Verify all version references match VERSION")
    parser.add_argument("--note", default="", help="Changelog bullet for the new release")
    parser.add_argument("--package", action="store_true", help="Rebuild project-interview-coach.skill with POSIX paths")
    args = parser.parse_args(argv)

    if args.check:
        errs = check_consistency()
        if errs:
            print("VERSION DRIFT DETECTED:", file=sys.stderr)
            for err in errs:
                print(" -", err, file=sys.stderr)
            return 1
        print(f"OK: All files match version {read_version()}")
        return 0

    if args.package and not args.target:
        pkg = package_skill()
        print(f"Packaged {pkg} (v{read_version()})")
        return 0

    if not args.target:
        print(f"Current version: {read_version()}")
        return 0

    apply_bump(args.target, args.note, args.package)
    return 0


if __name__ == "__main__":
    sys.exit(main())
