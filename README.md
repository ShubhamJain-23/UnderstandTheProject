# Project Interview Coach (`project-interview-coach` v1.0.2)

A skill that teaches a developer their **own coding project directly from the codebase**, verifies resume claims against actual implementation, and conducts a grounded mock interview—preventing surface memorization that fails on the first follow-up question.

> **Core design:** `Scan real code → Teach → Learner explains back (loop on gaps) → Interview (0–3) → Prove it → Report`

---

## Design Rationale

When projects are built with AI tools (Claude, Cursor, Copilot, ChatGPT, Antigravity) or tutorials, a Q&A assistant that simply *writes* interview answers encourages memorizing buzzwords. The moment an interviewer asks *"Show where that happens"* or *"What breaks if this function is deleted?"*, a memorized script falls apart.

`project-interview-coach` enforces five rules in every session:
1. **Ground everything in the code.** The coach cites real `file:line` paths and symbol names read directly from the repository. It never invents features; if a resume bullet claims `"JWT authentication"` or `"40% faster"` and the code lacks it or has no measurement, the coach reports the discrepancy explicitly.
2. **Teach in small steps.** The coach explains one concept in plain language, displays the relevant code snippet, and asks the learner to restate it before advancing.
3. **Attempt before answer.** The learner attempts an answer first; the coach then gives feedback, a score, and a grounded model answer, asking one interview question at a time.
4. **Score each answer from 0 to 3:**
   - `0` — **Can't answer** (blank, wrong guess, or contradicts the code)
   - `1` — **Recites** (repeats buzzwords or prior phrasing without mechanism)
   - `2` — **Explains** (own words tied to real files, functions, and data flow)
   - `3` — **Can defend and modify** (justifies trade-offs, traces failure modes, predicts changes)
5. **Maintain honest authorship.** The coach helps the learner articulate what they designed or wrote versus what AI generated and how it was verified or modified.

---

## The 6-Stage Learning Flow

```text
Project code + resume bullet (+ optional progress.md)
        ↓
0. Scan       → map_project.py + real code read → project-map.md + Resume Claim Audit
1. Teach      → big picture → one feature end to end → code zoom-in → design choices
2. Teach-back → learner explains in own words; coach catches gaps (loop to 1 on gaps)
3. Interview  → one question at a time + adaptive cross-questions + 0–3 scoring
4. Prove it   → fix a real/planted bug or trace a small feature change
5. Report     → verified vs mismatched claims, weak spots, honest authorship notes, progress.md
```

The learner can **interrupt with a question at any stage**; the coach pauses, answers using the project's actual code, and resumes from the paused point.

---

## Repository Layout

```text
UnderstandTheProject/
├── project-interview-coach/         # Installable skill folder
│   ├── SKILL.md                     # Flow, core rules, environment modes, file-loading map
│   ├── references/
│   │   ├── analysis.md              # Stage 0 codebase reading order & claim verification
│   │   ├── teaching.md              # Stages 1–2 teach / explain-back loop & interruptions
│   │   ├── interview.md             # Stages 3–5 interview flow, 0–3 rubric, prove-it & report
│   │   └── question-bank.md         # Core questions + 19 targeted probes across 5 categories
│   ├── scripts/
│   │   └── map_project.py           # Zero-dep scanner for folders and .zip uploads
│   └── assets/
│       ├── project-map.md           # Template for Stage 0 output
│       └── progress.md              # Template for cross-session scores & weak spots
├── project-interview-coach.skill    # Packaged archive for claude.ai / Antigravity import
├── VERSION                          # Single-source-of-truth SemVer (1.0.1)
├── CHANGELOG.md                     # Release history
├── INSTALL_FOR_AGENTS.md            # Automated & manual setup for coding agents
├── USAGE_GUIDE.md                   # Complete user guide, prompts & walkthrough
├── scripts/
│   └── bump_version.py              # Version drift checker, SemVer bumper & .skill packager
└── evals/                           # Automated test suite + 3 realistic fixture projects
    ├── run_evals.py
    └── fixtures/
        ├── 01-self-written-small/
        ├── 02-ai-generated-app/
        └── 03-mismatched-resume-app/
```

---

## Quick Start

### Option A — AI Coding Agents (Claude Code, Antigravity, Cursor, Windsurf, Codex CLI)

Pass [`INSTALL_FOR_AGENTS.md`](./INSTALL_FOR_AGENTS.md) to a coding agent:
> *"Follow `INSTALL_FOR_AGENTS.md` from `https://github.com/ShubhamJain-23/UnderstandTheProject` to install and verify `project-interview-coach`."*

Or install manually by copying `project-interview-coach/` into the agent's skills directory:

| Agent | Global Skill Path | Project-Local Path |
| --- | --- | --- |
| **Claude Code** | `~/.claude/skills/project-interview-coach` | `.claude/skills/project-interview-coach` |
| **Antigravity** | `~/.gemini/antigravity/skills/project-interview-coach` | `.gemini/skills/project-interview-coach` |
| **Cursor** | `~/.cursor/skills/project-interview-coach` | `.cursor/skills/project-interview-coach` |
| **Windsurf** | `~/.codeium/windsurf/skills/project-interview-coach` | `.windsurf/skills/project-interview-coach` |
| **OpenAI Codex CLI** | `~/.codex/skills/project-interview-coach` | `.codex/skills/project-interview-coach` |

Once installed, open a project workspace and invoke the skill:
> *"Use `project-interview-coach` on this repo. Here are my resume bullets: [paste bullets]. Scan the code and run a full coaching session through a mock interview."*

Progress is saved locally in `.project-coach/progress.md` (gitignored) so subsequent sessions resume from recorded weak spots.

---

### Option B — `claude.ai` (Browser / Zip Upload)

1. Upload [`project-interview-coach.skill`](./project-interview-coach.skill) in **claude.ai → Settings → Capabilities / Skills**.
2. Start a chat and attach:
   - A `.zip` archive of the project folder (excluding `node_modules/` and `.venv/` keeps uploads small; `map_project.py` also skips them automatically).
   - Resume bullets (and `progress.md` when continuing from a prior session).
3. At Stage 5 (or whenever pausing), download the generated `progress.md` and re-upload it with the project `.zip` in the next session.

---

## Direct Scanner Usage (`map_project.py`)

`map_project.py` depends only on the Python standard library (Python 3.9+) and accepts either a **folder path** or a **`.zip` file**:

```bash
# Scan a local project folder as Markdown
python project-interview-coach/scripts/map_project.py /path/to/project --format markdown

# Scan an uploaded zip archive as JSON
python project-interview-coach/scripts/map_project.py /path/to/project.zip --format json

# Limit tree depth or write output to a file
python project-interview-coach/scripts/map_project.py . --max-depth 3 --out project-scan.md
```

`map_project.py` extracts structural metadata safely (never reading `.env`, `*.pem`, `*.key`, or credential files):
- Filtered folder tree (`node_modules`, `.git`, `__pycache__`, `.venv`, `dist`, `build`, etc. excluded)
- Language breakdown (file counts and line counts)
- Parsed manifests (`package.json`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml`, `composer.json`) and dependency capability clues flagged for code verification
- Candidate entry points, HTTP routes/endpoints, data models/schemas, test files, docs/infra files, and `.env` / `.gitignore` hygiene alerts

---

## Verification & Automated Tests

Run the automated evaluation suite against all three test fixtures (small self-written CLI, mostly AI-generated Express API, and mismatched-resume FastAPI app) plus `.skill` packaging, version consistency, and Zip-Slip security tests:

```bash
python evals/run_evals.py
```

Expected output ends with `ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED`.

For detailed stage walkthroughs, starter prompts, and multi-session workflows, see [`USAGE_GUIDE.md`](./USAGE_GUIDE.md).

---

## Versioning & Release Management

This project follows **Semantic Versioning (`MAJOR.MINOR.PATCH`)** with [`VERSION`](./VERSION) as the single source of truth and [`CHANGELOG.md`](./CHANGELOG.md) tracking every release.

```bash
# Check that SKILL.md, VERSION, CHANGELOG.md, and README.md match
python scripts/bump_version.py --check

# Bump version (major | minor | patch | X.Y.Z), update CHANGELOG.md, and rebuild .skill package
python scripts/bump_version.py patch --note "Describe change" --package
```
