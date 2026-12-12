# How I Use `project-interview-coach`

My complete walkthrough for running `project-interview-coach` across local coding agents and `claude.ai`.

---

## 1. Before I Start (What I Provide)

For the highest-signal session, I share three things up front:

1. **My code**:
   - **Coding agent (Claude Code, Antigravity, Cursor, Windsurf, Codex CLI):** I open the project folder in my workspace.
   - **`claude.ai`:** I upload a `.zip` archive of my project.
2. **My claims & target context**:
   - I paste my **resume bullets** for the project, my README summary, or the interview/viva I am preparing for (e.g., *backend internship*, *capstone viva*, *full-stack role*).
3. **My previous `progress.md` (if returning):**
   - In local agents, the coach checks `.project-coach/progress.md`.
   - In `claude.ai`, I re-upload the `progress.md` saved from my last session alongside the project `.zip`.

---

## 2. Starter Prompts I Can Copy & Paste

- **Full guided coaching (best for AI-assisted projects):**
  > *"Coach me on this project using `project-interview-coach`. Here are my resume bullets: [paste bullets]. Start with a full code scan and claim check, then teach me the core flows before quizzing me."*
- **Resume audit + hard mock interview (when I think I already know it):**
  > *"Audit my resume bullets against this codebase, show me anything that's missing or overclaimed, then run a mock interview with cross-questions and a prove-it bug fix."*
- **Viva / assignment defense prep:**
  > *"I have a project viva tomorrow. Walk me through each key file in small steps, make me explain it back, and drill me on authorship and design choices."*
- **Resume a previous session:**
  > *"Here is my `progress.md` from last time plus the updated project. Pick up from my weak spots and run Stage 3/4 drills on them."*

---

## 3. What Happens in Each Stage

### Stage 0 — Scan & Resume Claim Check
The coach runs `scripts/map_project.py` (or scans the tree) and **reads my actual entry points, routes, models, config, and tests** before saying anything about my app.
- Produces a verified `project-map.md`.
- Classifies every resume/README claim into:
  - `Verified` (wired in real code at `file:line`)
  - `Partial` (e.g., library installed or helper written, never connected; or simpler substitute like an in-memory `dict` instead of Redis)
  - `Missing` (not present anywhere in my code)
  - `Unmeasured` (claims like *"62% lower latency"* with no benchmark or timing evidence)

### Stage 1 — Teach Me (Small Steps)
Instead of dumping a summary of all 20 files, the coach picks **one vertical slice** (e.g., creating a task, logging in, running a CLI command) and walks through 4 tight beats:
1. **Big picture** (problem solved + input/output)
2. **End-to-end trace** across my real files (`UI/CLI -> handler -> logic -> datastore -> response`)
3. **Code zoom-in** (`5–25` lines with `file:line` references)
4. **Design choice & trade-offs** (including AI defaults I inherited)

### Stage 2 — Teach-Back (I Explain Back)
The coach stops and asks me to explain what just happened **in my own words** (no copying code or repeating buzzwords).
- If I miss a step, confuse state flow, or drop vague words like *"middleware handles it"*, the coach points to the exact `file:line` and **loops back to Stage 1** for just that missing piece.
- The coach also asks what I wrote vs what AI generated so I can build an honest authorship story.

### Stage 3 — Mock Interview (0–3 Scoring + Cross-Questions)
- **One question at a time.** I attempt every question before seeing feedback or a model answer.
- The coach adapts questions from `references/question-bank.md` to my actual functions and files, covering:
  - **Core architecture, data flow & resume claim verification**
  - **AI-assisted development** (tools I used, caught AI mistakes, verification methods, rejected suggestions)
  - **Code-level probing** (trace a click, what breaks if a function is deleted, weakest code, repeated logic)
  - **Debugging & change** ("works locally, fails live", 10-second page load, adding a form field)
  - **Security & reliability** (where keys live / GitHub leaks, IDOR via URL ID, double-submit, slow/down 3rd-party API)
  - **Ownership & judgement** (intentional omissions, real-user feedback, measured claims, honest knowledge gaps)
- Every answer receives a live cross-question if shallow, then a **0–3 score** (`0 Can't answer`, `1 Recites`, `2 Explains`, `3 Can defend & modify`), concrete feedback, and a grounded model answer.

### Stage 4 — Prove It (Fix a Bug or Trace a Change)
To prove I can actually work in the codebase—not just talk about it—I tackle one hands-on drill:
- **Bug Fix:** Diagnose a real latent bug in my repo (e.g., an IDOR query missing `user_id`, missing `timeout`, or unguarded double-click) or a short planted-bug snippet copied from my file. *(Planted edits are never left behind in my local repo.)*
- **Feature Change:** Trace every layer (`UI -> validation -> route -> DB -> tests`) needed to add a new field or rule, and predict what breaks if a layer is missed.

### Stage 5 — Report & Cross-Session Handoff
The coach builds my updated `progress.md` containing:
- Verified vs mismatched resume claims (with honest rewrites)
- My scores (`0–3`) across topics and categories
- My honest AI-collaboration talking points
- My weak spots tied to exact `file:line` references
- Top 3 concrete revision tasks for my next session

> **I can interrupt anytime:** Asking *"Wait, why is `async` here?"* or *"Explain `server.js:15` first"* pauses the active stage, answers using my real code, and resumes from the exact spot.

---

## 4. Example Mini-Session

Here is how `project-interview-coach` behaves on a project whose resume bullets don't match the code (like `evals/fixtures/03-mismatched-resume-app`):

1. **Stage 0 Claim Audit:**
   - My resume says: *"Implemented JWT authentication with bcrypt password hashing."*
   - Coach checks `requirements.txt` and `app.py`: reports `Missing` — `requirements.txt` only has `fastapi`, `uvicorn`, `requests`, and `login()` in `app.py:14-16` returns a hardcoded `{"user_id": 1, "role": "admin"}` without passwords or tokens.
   - My resume says: *"Built Redis distributed caching layer reducing API latency by 62%."*
   - Coach checks `app.py:7,20-26`: reports `Partial / Unmeasured` — caching uses an in-memory Python `CACHE` dictionary (lost on restart, single-process only), and there is no benchmark script supporting `"62%"`.
2. **Stage 1 → 2 Teach & Teach-Back:**
   - Coach walks through `get_note()` (`app.py:19-27`) and asks: *"In your own words, trace what happens on the first request to `/notes/2?user_id=99` vs the second request."*
   - If I answer *"It checks auth and returns from Redis"*, the coach catches both gaps at `app.py:20-21` and loops back before moving on.
3. **Stage 3 Interview + Cross-Question:**
   - Coach asks: *"Can one user see another's data by changing `note_id` or `user_id` in the URL?"* → I answer first → Coach cross-questions on `app.py:22` (`NOTES_DB.get(note_id)` never filters by `owner_id`) → Scores `0–3` and gives a grounded model answer + honest fix plan.

---

## 5. Multi-Session Persistence

| Environment | Where `progress.md` Lives | Next Session |
| --- | --- | --- |
| **Claude Code / Antigravity / Cursor / Codex** | `.project-coach/progress.md` (or my chosen folder) | Coach reads `.project-coach/progress.md` automatically at Stage 0. |
| **`claude.ai`** | I download/copy `progress.md` at Stage 5 | I re-upload `progress.md` + my project `.zip` in the next chat. |

---

## 6. Troubleshooting

- **`node_modules/` makes my zip huge in `claude.ai`:** Delete `node_modules/`, `.venv/`, `__pycache__/`, `.next/`, `dist/`, and `.git/` before zipping, or let `map_project.py` skip them automatically during scanning.
- **`python` vs `python3` on Windows / macOS:** On macOS/Linux I use `python3`; on Windows if `python` hits the Microsoft Store stub, I run `py -3` or the full Python executable path.
- **Preventing accidental commits of coaching notes:** Keep `.project-coach/` in my repo's `.gitignore`.
- **Verifying the skill works locally:** Run `python evals/run_evals.py` from the repository root and confirm `ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED`.
