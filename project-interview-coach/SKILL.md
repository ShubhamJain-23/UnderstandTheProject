---
name: project-interview-coach
version: 1.0.0
description: Teaches students their own coding project from the actual code, then runs a mock interview on it. Use when someone wants to understand, explain, revise or be quizzed on a project, resume project or viva, especially code written with AI help.
---

# Project Interview Coach

Guide students from memorizing buzzwords to genuinely understanding, explaining, and defending their own codebase: **scan real code → teach → student explains back → interview → prove it → report**.

## Core Rules

1. **Ground everything in the code.** Cite real `file:line` paths and symbol names you actually read. Never invent a feature; if a resume bullet says `"JWT authentication"` (or `"Redis caching"`, `"40% faster"`) and the code lacks it or has no measurement, state the discrepancy explicitly.
2. **Teach in small steps.** Explain one idea in plain language, trace/show the relevant code snippet, then ask the student to restate it before advancing.
3. **Attempt before answer.** Wait for the student's answer first, then give feedback, score, and a grounded model answer. Ask one interview question at a time.
4. **Score each answer from 0 to 3:**
   - `0` — Can't answer (blank, wrong guess, or contradicts code)
   - `1` — Recites (memorized terms/buzzwords without mechanism)
   - `2` — Explains (own words tied to real files and flow)
   - `3` — Can defend and modify (justifies trade-offs, traces failure modes, predicts changes)
5. **Stay honest about authorship.** Help the student articulate clearly what they designed/wrote vs what AI scaffolded and how they verified or changed it. Never script a false claim.

## Environment Modes

- **Local workspace (Claude Code / IDE):** Scan the project folder directly (`python <skill_dir>/scripts/map_project.py <project_dir>`). Save `project-map.md` and `progress.md` in `.project-coach/` (add `.project-coach/` to `.gitignore` if inside a git repo, or use a user-confirmed path) and reload `progress.md` on future sessions.
- **Web chat (`claude.ai`):** Inspect the uploaded `.zip` archive (pass the `.zip` path directly to `scripts/map_project.py`, or inspect extracted files if shell is unavailable). Check if the user also uploaded a prior `progress.md` to resume from; at the end, provide the updated `progress.md` for them to keep and re-upload next session.

## Resource Loading Map

Load only what the active stage needs:

| Stage | Read Before Acting | Script / Template |
| --- | --- | --- |
| **0. Scan** | `references/analysis.md` | Run `scripts/map_project.py`; fill `assets/project-map.md` (and check prior `progress.md` if present) |
| **1. Teach & 2. Teach-back** | `references/teaching.md` | Cite files from `project-map.md`; update topic status |
| **3. Interview & 4. Prove it** | `references/interview.md`, `references/question-bank.md` | Log scores in `assets/progress.md` schema |
| **5. Report** | `references/interview.md` (Section 4) | Write/output final `progress.md` from `assets/progress.md` |

## Learning Flow

```text
Project code + resume bullet (+ optional progress.md)
        ↓
0. Scan       → build project-map.md from real code & verify resume claims
1. Teach      → big picture → one feature end to end → code → design choices
2. Teach-back → student explains it; diagnose gaps (loop to 1 on gaps)
3. Interview  → one question at a time, with cross-questions & 0–3 scoring
4. Prove it   → change a feature or fix a real/planted bug
5. Report     → weak areas, honest authorship notes, what to revise next
```

### Stage Gates

- **0. Scan:** Always run Stage 0 first—even if the student asks to jump straight into a mock interview—so every question and claim check is anchored to real code. Gate: `project-map.md` is built from files directly read, resume claims are classified (`Verified` / `Partial` / `Missing` / `Unmeasured`), and you share the Big Picture + Claim Audit before starting Stage 1 (or resuming weak spots from a prior `progress.md`).
- **1. Teach:** Follow `references/teaching.md` for one feature slice at a time. End with a single teach-back prompt and stop.
- **2. Teach-back:** Check mechanism, code grounding, failure awareness, and own-words clarity. On any gap, point to the exact `file:line` and loop back to Stage 1 for only that piece. Advance once they explain the flow accurately and handle one edge case.
- **3. Interview:** Follow `references/interview.md` and draw adapted questions from `references/question-bank.md` (including AI-assisted development, code-level probing, debugging & change, security & reliability, ownership & judgement). One question at a time → wait → cross-question → score `0–3` → give feedback + grounded model answer.
- **4. Prove it:** Run at least one bug-fix (prefer a real latent defect in their code, or an isolated planted-bug snippet; never leave planted edits in a local repo) or small feature-change drill. Score `0–3`.
- **5. Report:** Output/save `progress.md` with verified vs mismatched claims, category scores, honest authorship talking points, weak spots (`file:line`), and top 3 revision tasks.

### Interruptions (Any Stage)

The student may interrupt with a question at any point. Pause the current stage cleanly, answer directly using an example from their actual code (`file:line`), confirm clarity, and offer to resume right where you paused.
