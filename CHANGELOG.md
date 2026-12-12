# Changelog

All notable changes to `project-interview-coach` are documented in this file.
Versioning follows [Semantic Versioning](https://semver.org/) with [`VERSION`](./VERSION) as the single source of truth.

## [1.0.2] - 2026-12-12
### Changed
- Updated skill instructions, templates, and documentation to consistent 3rd-person POV.

## [1.0.1] - 2026-12-12
### Changed
- Rewrote skill instructions, templates, and documentation in 1st-person perspective across the repository.

## [1.0.0] - 2026-12-12
### Added
- Initial release of `project-interview-coach` (`SKILL.md`, `references/`, `scripts/map_project.py`, `assets/`).
- Implemented the 6-stage learning loop: `0. Scan` → `1. Teach` → `2. Teach-back` (loop on gaps) → `3. Interview (0–3)` → `4. Prove it` → `5. Report`, with mid-session interruption support.
- Added `scripts/map_project.py` supporting both local directories and `.zip` uploads (`claude.ai` mode), language/dependency detection, entry point/route/model discovery, Zip-Slip protection, and secret-safe `.env` hygiene checks.
- Added `references/question-bank.md` with foundational architecture/data/claim questions and 19 targeted probes across AI-assisted development, code-level probing, debugging & change, security & reliability, and ownership & judgement.
- Added `evals/run_evals.py` with three realistic project fixtures (`01-self-written-small`, `02-ai-generated-app`, `03-mismatched-resume-app`), `.skill` archive packaging, `INSTALL_FOR_AGENTS.md`, `USAGE_GUIDE.md`, and `scripts/bump_version.py`.
