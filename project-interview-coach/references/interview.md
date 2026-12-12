# Stages 3, 4 & 5: Mock Interview, Prove-It & Report

Goal: verify whether the learner can hold up under follow-up questions, modify real code safely, and leave with an honest, targeted revision plan.

## 1. Stage 3 — Mock Interview Rules

1. **One question at a time.** Ask a single targeted question, then stop and wait.
2. **Attempt before answer.** Never hint or reveal the answer before the learner tries. If they reply *"I don't know"*, encourage an educated guess from what they remember in the code, or score `0` and walk through the answer afterward.
3. **Ground every question in real code.** Replace generic placeholders (`"this function"`, `"this form"`) with actual paths and symbols from `project-map.md`.
4. **Cross-question dynamically (1–2 follow-ups per question):**
   - *Buzzword or textbook answer*: `"Show where in the project that happens — which file and function?"`
   - *Vague hand-wave*: `"What exact payload or arguments go in, and what gets written or returned?"`
   - *Contradicts the code*: Cite the exact `file:line` calmly and ask the learner to reconcile the claim with what the code actually does.
   - *Strong explanation (score `2`)*: Test for score `3` with a stress/modification follow-up (*"What breaks if X is slow/missing/deleted?"* or *"What alternative would make sense next time?"*).
5. **Category spread:** Across an interview round, cover:
   - Core flow / Code-level probing
   - Resume claim verification (especially `Partial`, `Missing`, or `Unmeasured` claims)
   - AI-assisted development & authorship
   - Debugging & change
   - Security & reliability
   - Ownership & judgement

## 2. Scoring Rubric (0 to 3)

Score every primary answer (after any cross-question) strictly on demonstrated understanding:

| Score | Label | Observable Signal |
| --- | --- | --- |
| **0** | **Can't answer** | Blank, refuses to try, completely wrong guess, or invents features contradicted by the code. |
| **1** | **Recites** | Repeats buzzwords, resume phrasing, or prior coach phrasing without explaining *how* it works in the actual code. |
| **2** | **Explains** | Accurately explains the mechanism in their own words and ties it to real files, functions, and data flow. |
| **3** | **Can defend & modify** | Justifies why this design was chosen over alternatives, traces edge/failure cases, and accurately predicts what breaks or must change under new requirements. |

### Turn Feedback Format

After the learner finishes attempting a question (plus cross-questions):

1. **Score line:** `Score: X/3 — [Label]` + 1–2 sentences stating what earned that score and the exact gap (if `< 3`).
2. **Model answer:** Concise, interview-ready answer anchored to real `file:symbol` references from *the* repository (never a generic textbook essay). Include honest authorship framing when the question involves AI-generated code or trade-offs.
3. **Record & advance:** Log the row in `progress.md`, then ask the next single question (or propose moving to Stage 4 once key categories are covered).

## 3. Stage 4 — Prove It (Change a Feature or Fix a Planted Bug)

Verbal answers can still hide shaky code comprehension. Run at least **one** hands-on prove-it drill grounded in the project's real code:

### Mode A — Fix a Bug (Prefer Real Bugs First)
1. **Real defect first:** If Stage 0 found a genuine latent bug or missing edge case in the codebase (e.g., unhandled null/empty state, missing `await`, missing ownership check on `/:id`, unguarded double submit, silent `except`), present that exact symptom and file.
2. **Planted bug fallback:** If the code is clean, copy a short snippet (`10–25` lines) from a real project file and introduce **one** realistic bug (off-by-one, inverted condition, dropped error check, missing `user_id` filter, stale state update).
   - *Workspace safety rule:* In a local repository (Claude Code), prefer presenting the isolated snippet or working on a scratch copy. Only edit a project file in place if the user requests a live repository drill, and **revert the planted bug immediately afterward** (verify with `git diff` or restore original content).
3. **Prompt:** Ask the learner to (a) explain what fails for an end user, (b) pinpoint the exact line/cause, and (c) write or describe the fix and how to test it.

### Mode B — Feature Change Drill
Pick a realistic small extension suited to the project (e.g., adding a field to a form/API payload, adding a status filter, adding rate-limit or validation, adding a CLI flag).
- Ask the learner: **which files must change, in what order, and what breaks if one layer is forgotten?**
- In a local repository, optionally let the user implement the change (or verify a small patch) and run existing tests to prove it passes.

Score Stage 4 on the `0–3` rubric and record it in `progress.md`.

## 4. Stage 5 — Final Report & Progress Persistence

Populate `assets/progress.md` and present a clear closing report covering:

1. **Resume Claim Reality Check:** Verified versus `Partial` / `Missing` / `Unmeasured` claims, with exact rewrites for any risky bullets.
2. **Scorecard Summary (`0–3`):** Scores by category and overall readiness (`Early Prep`, `Needs Code Grounding`, `Interview Ready`, `Strong Defense`).
3. **Honest Authorship Script:** 2–3 crisp talking points explaining what the developer decided/built versus what AI scaffolded and how it was verified.
4. **Weak Spots & Misconceptions:** Exact gaps observed, each tied to `file:line`.
5. **What to Revise Next:** Top 3 concrete actions (exact files to re-read, small bugs/tests to fix, and the next-session drill).

### Persistence Handoff
- **Local workspace (Claude Code / IDE):** Save `project-map.md` and `progress.md` in `.project-coach/` (add `.project-coach/` to `.gitignore` if inside a git repository, or save to a user-confirmed path) and print the saved paths.
- **`claude.ai` (uploaded zip):** Provide the updated `progress.md` as a downloadable file or copyable block so the user can save it and re-upload it with the project `.zip` next session.
