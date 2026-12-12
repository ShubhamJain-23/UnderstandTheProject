# Project Interview Coach (`project-interview-coach` v1.0.1)

I built this skill so I genuinely understand my **own coding project from the actual code**, catch any resume claims my code doesn't back up, and drill through a realistic mock interview—instead of memorizing surface answers and failing at the first follow-up.

> **Core design:** `Scan real code → Teach me → I explain back (loop on gaps) → Interview (0–3) → Prove it → Report`

---

## Why I Built This

When I build projects with AI tools (Claude, Cursor, Copilot, ChatGPT, Antigravity) or follow tutorials, an assistant that just *writes* interview answers causes me to memorize buzzwords. The moment an interviewer asks *"Show me where that happens"* or *"What breaks if I delete this function?"*, the memorized answer falls apart.

`project-interview-coach` enforces five strict rules on every session:
1. **Ground everything in my code.** Cite real `file:line` paths and symbol names read directly from my repo. Never invent features; if my resume bullet says `"JWT authentication"` or `"40% faster"` and my code lacks it or has no measurement, call out the mismatch directly.
2. **Teach me in small steps.** Explain one concept in plain language, trace/show the real snippet, and make me restate it before moving on.
3. **Let me attempt before answering.** Wait for my answer first, then give feedback, a score, and a grounded model answer. Ask me one interview question at a time.
4. **Score each of my answers from 0 to 3:**
   - `0` — **Can't answer** (blank, wrong guess, or contradicts my code)
   - `1` — **Recites** (repeats buzzwords or coach phrasing without mechanism)
   - `2` — **Explains** (my own words tied to real files, functions, and data flow)
   - `3` — **Can defend and modify** (justifies trade-offs, traces failure modes, predicts changes)
5. **Keep my authorship honest.** Help me explain clearly what I designed/wrote vs what AI generated and how I verified or changed it.

---

## The 6-Stage Learning Flow

```text
My project code + resume bullet (+ optional progress.md)
        ↓
0. Scan       → map_project.py + real code read → project-map.md + Resume Claim Audit
1. Teach      → big picture → one feature end to end → code zoom-in → design choices
2. Teach-back → I explain in my own words; catch my gaps (loop back to 1 on gaps)
3. Interview  → one question at a time + adaptive cross-questions + 0–3 scoring
4. Prove it   → fix a real/planted bug or trace a small feature change
5. Report     → verified vs mismatched claims, weak spots, honest authorship notes, progress.md
```

I can **interrupt with a question at any stage**; the coach pauses, answers using my actual code, and picks back up right where we stopped.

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
├── VERSION                          # Single-source-of-truth SemVer (1.0.0)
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

### Option A — Use with My AI Coding Agents (Claude Code, Antigravity, Cursor, Windsurf, Codex CLI)

Tell my coding agent:
> *"Follow [`INSTALL_FOR_AGENTS.md`](./INSTALL_FOR_AGENTS.md) from `https://github.com/ShubhamJain-23/UnderstandTheProject` to install and verify `project-interview-coach` for me."*

Or install manually by copying `project-interview-coach/` into my agent's skills folder:

| Agent | Global Skill Path | Project-Local Path |
| --- | --- | --- |
| **Claude Code** | `~/.claude/skills/project-interview-coach` | `.claude/skills/project-interview-coach` |
| **Antigravity** | `~/.gemini/antigravity/skills/project-interview-coach` | `.gemini/skills/project-interview-coach` |
| **Cursor** | `~/.cursor/skills/project-interview-coach` | `.cursor/skills/project-interview-coach` |
| **Windsurf** | `~/.codeium/windsurf/skills/project-interview-coach` | `.windsurf/skills/project-interview-coach` |
| **OpenAI Codex CLI** | `~/.codex/skills/project-interview-coach` | `.codex/skills/project-interview-coach` |

Once installed, I open my project folder and prompt:
> *"Use `project-interview-coach` on this repo. Here are my resume bullets: [paste bullets]. Scan my code and coach me through to a mock interview."*

My progress is saved locally in `.project-coach/progress.md` (gitignored) so future sessions resume right from my weak spots.

---

### Option B — Use in `claude.ai` (Browser / Zip Upload)

1. Upload [`project-interview-coach.skill`](./project-interview-coach.skill) in **claude.ai → Settings → Capabilities / Skills**.
2. Start a chat and upload:
   - A `.zip` of my project folder (skipping `node_modules/` / `.venv/` keeps uploads tiny; `map_project.py` also skips them automatically).
   - My resume bullets (and `progress.md` if I am continuing from an earlier session).
3. At Stage 5 (or whenever I pause), download the generated `progress.md` and re-upload it with my `.zip` next session.

---

## Direct Scanner Usage (`map_project.py`)

`map_project.py` uses only the Python standard library (Python 3.9+) and accepts either a **folder path** or a **`.zip` file**:

```bash
# Scan a local project folder as Markdown
python project-interview-coach/scripts/map_project.py /path/to/my/project --format markdown

# Scan an uploaded zip archive as JSON
python project-interview-coach/scripts/map_project.py /path/to/project.zip --format json

# Limit tree depth or save output to a file
python project-interview-coach/scripts/map_project.py . --max-depth 3 --out project-scan.md
```

What `map_project.py` extracts safely (without ever reading `.env`, `*.pem`, `*.key`, or credential files):
- Filtered folder tree (`node_modules`, `.git`, `__pycache__`, `.venv`, `dist`, `build`, etc. excluded)
- Language breakdown (file counts and line counts)
- Parsed manifests (`package.json`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml`, `composer.json`) and dependency capability clues flagged for code verification
- Candidate entry points, HTTP routes/endpoints, data models/schemas, test files, docs/infra files, and `.env` / `.gitignore` hygiene alerts

---

## Verification & Automated Tests

Run my built-in eval suite against all three test fixtures (small self-written CLI, mostly AI-generated Express API, and mismatched-resume FastAPI app) plus `.skill` packaging and Zip-Slip security checks:

```bash
python evals/run_evals.py
```

Expected output ends with `ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED`.

For full usage walkthroughs, copy-paste starter prompts, and multi-session workflows, see [`USAGE_GUIDE.md`](./USAGE_GUIDE.md).

---

## Versioning & Release Management

This project follows **Semantic Versioning (`MAJOR.MINOR.PATCH`)** with [`VERSION`](./VERSION) as the single source of truth and [`CHANGELOG.md`](./CHANGELOG.md) tracking every release.

```bash
# Check that SKILL.md, VERSION, CHANGELOG.md, and README.md match
python scripts/bump_version.py --check

# Bump version (major | minor | patch | X.Y.Z), update CHANGELOG.md, and rebuild .skill package
python scripts/bump_version.py patch --note "Describe change" --package
```
