# Usage Guide: `project-interview-coach`

Complete operational walkthrough for running `project-interview-coach` across local coding agents and `claude.ai`.

---

## 1. Required Inputs

For a high-signal session, the user provides three inputs up front:

1. **Project code:**
   - **Coding agent (Claude Code, Antigravity, Cursor, Windsurf, Codex CLI):** Open the project folder in the workspace.
   - **`claude.ai`:** Upload a `.zip` archive of the project.
2. **Claims & context:**
   - Resume bullets for the project, README summary, or target interview/viva type (e.g., *backend internship*, *capstone viva*, *full-stack role*).
3. **Prior `progress.md` (optional, for returning sessions):**
   - In local agents, the coach checks `.project-coach/progress.md`.
   - In `claude.ai`, the user re-uploads the `progress.md` saved from the previous session alongside the project `.zip`.

---

## 2. Starter Prompts

- **Full guided progression (recommended for AI-assisted projects):**
  > *"Coach me on this project using `project-interview-coach`. Here are my resume bullets: [paste bullets]. Start with a full code scan and claim check, then teach me the core flows before quizzing me."*
- **Resume audit + direct mock interview:**
  > *"Audit my resume bullets against this codebase, show anything that is missing or overclaimed, then run a mock interview with cross-questions and a prove-it bug fix."*
- **Viva / assignment defense prep:**
  > *"I have a project viva tomorrow. Walk through each key file in small steps, make me explain it back, and drill me on authorship and design choices."*
- **Resume an earlier session:**
  > *"Here is `progress.md` from the previous session plus the updated project. Pick up from the weak spots and run Stage 3/4 drills on them."*

---

## 3. Stage-by-Stage Execution

### Stage 0 — Scan & Resume Claim Check
The coach runs `scripts/map_project.py` (or scans the directory tree) and **reads the actual entry points, routes, models, config, and tests** before making any claims about the codebase.
- Produces a verified `project-map.md`.
- Classifies every resume or README claim as:
  - `Verified` (wired in real code at `file:line`)
  - `Partial` (e.g., library installed or helper written, never connected; or simpler substitute such as an in-memory `dict` instead of Redis)
  - `Missing` (absent from the codebase)
  - `Unmeasured` (claims such as *"62% lower latency"* without benchmark scripts or timing evidence)

### Stage 1 — Teach (Small Steps)
Instead of summarizing every file at once, the coach selects **one vertical slice** (e.g., creating a task, logging in, running a CLI command) and presents four concise beats:
1. **Big picture** (problem solved + input/output)
2. **End-to-end trace** across real files (`UI/CLI -> handler -> logic -> datastore -> response`)
3. **Code zoom-in** (`5–25` lines with `file:line` references)
4. **Design choice & trade-offs** (including inherited AI defaults)

### Stage 2 — Teach-Back (Learner Explains Back)
The coach stops and asks the learner to explain what occurred **in their own words** (without copying snippets or repeating buzzwords).
- If a step is skipped, state flow is confused, or vague phrases like *"middleware handles it"* appear, the coach points to the exact `file:line` and **loops back to Stage 1** for only that missing link.
- The coach also asks what the developer wrote versus what AI generated to build an honest authorship narrative.

### Stage 3 — Mock Interview (0–3 Scoring + Cross-Questions)
- **One question at a time.** The learner attempts an answer before seeing feedback or a model answer.
- The coach adapts questions from `references/question-bank.md` to actual project functions and files across six areas:
  - **Core architecture, data flow & resume claim verification**
  - **AI-assisted development** (tools used, caught AI mistakes, verification methods, rejected suggestions)
  - **Code-level probing** (trace a click, what breaks if a function is deleted, weakest code, repeated logic)
  - **Debugging & change** ("works locally, fails live", 10-second page load, adding a form field)
  - **Security & reliability** (where keys live / GitHub leaks, IDOR via URL ID, double-submit, slow/down 3rd-party API)
  - **Ownership & judgement** (intentional omissions, real-user feedback, measured claims, honest knowledge gaps)
- Shallow answers receive targeted cross-questions, followed by a **0–3 score** (`0 Can't answer`, `1 Recites`, `2 Explains`, `3 Can defend & modify`), concrete feedback, and a grounded model answer.

### Stage 4 — Prove It (Fix a Bug or Trace a Change)
To confirm working code comprehension rather than verbal recall alone, the learner completes one practical drill:
- **Bug Fix:** Diagnose a real latent bug in the repository (e.g., an IDOR query missing `user_id`, missing `timeout`, or unguarded double-click) or an isolated planted-bug snippet copied from a real file. *(Planted edits are never left behind in a local repository.)*
- **Feature Change:** Trace every layer (`UI -> validation -> route -> DB -> tests`) required to add a new field or rule, and predict what breaks if a layer is missed.

### Stage 5 — Report & Cross-Session Handoff
The coach generates an updated `progress.md` containing:
- Verified versus mismatched resume claims (with honest rewrites)
- Scores (`0–3`) across topics and categories
- Honest AI-collaboration talking points
- Weak spots tied to exact `file:line` references
- Top 3 revision actions for the next session

> **Interruptions:** The learner can interrupt at any point (e.g., *"Wait, why is `async` here?"* or *"Explain `server.js:15` first"*). The coach pauses, answers using the project's actual code, and resumes from the paused point.

---

## 4. Example Mini-Session

This example illustrates how `project-interview-coach` handles a repository whose resume bullets do not match the code (such as `evals/fixtures/03-mismatched-resume-app`):

1. **Stage 0 Claim Audit:**
   - Resume bullet: *"Implemented JWT authentication with bcrypt password hashing."*
   - Coach inspects `requirements.txt` and `app.py`: flags `Missing` — `requirements.txt` contains only `fastapi`, `uvicorn`, and `requests`, while `login()` in `app.py:14-16` returns a hardcoded `{"user_id": 1, "role": "admin"}` without passwords or tokens.
   - Resume bullet: *"Built Redis distributed caching layer reducing API latency by 62%."*
   - Coach inspects `app.py:7,20-26`: flags `Partial / Unmeasured` — caching uses an in-memory Python `CACHE` dictionary (lost on restart, single-process only), and no benchmark script backs `"62%"`.
2. **Stage 1 → 2 Teach & Teach-Back:**
   - Coach traces `get_note()` (`app.py:19-27`) and asks the learner to walk through the first request to `/notes/2?user_id=99` versus the second request in their own words.
   - If the learner replies *"It checks auth and returns from Redis"*, the coach pinpoints both gaps at `app.py:20-21` and loops back before advancing.
3. **Stage 3 Interview + Cross-Question:**
   - Coach asks: *"Can one user see another's data by changing `note_id` or `user_id` in the URL?"* → Learner attempts first → Coach cross-questions on `app.py:22` (`NOTES_DB.get(note_id)` never checks `owner_id`) → Scores `0–3` and supplies a grounded model answer and fix plan.

---

## 5. Multi-Session Persistence

| Environment | Where `progress.md` Lives | Next Session |
| --- | --- | --- |
| **Claude Code / Antigravity / Cursor / Codex** | `.project-coach/progress.md` (or chosen path) | Coach reads `.project-coach/progress.md` automatically at Stage 0. |
| **`claude.ai`** | User downloads or copies `progress.md` at Stage 5 | User re-uploads `progress.md` + project `.zip` in the next chat. |

---

## 6. Troubleshooting

- **Large `.zip` uploads in `claude.ai`:** Remove `node_modules/`, `.venv/`, `__pycache__/`, `.next/`, `dist/`, and `.git/` before zipping, or let `map_project.py` exclude them during scanning.
- **`python` vs `python3` across platforms:** macOS/Linux environments typically use `python3`; Windows environments hitting the Microsoft Store `python` stub can invoke `py -3` or the full Python executable path.
- **Preventing accidental commits of coaching artifacts:** Keep `.project-coach/` listed in `.gitignore`.
- **Verifying local skill behavior:** Run `python evals/run_evals.py` from the repository root and confirm `ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED`.
