# Stages 1 & 2: Teach → Learner Explains Back

Goal: replace memorized buzzwords with genuine mental models grounded in the project's real files.

## 1. Stage 1 — Teach in Small Steps

Teach **one feature or concept at a time**, moving in four short beats:

1. **Big picture (1–2 sentences):** What problem this feature solves, what goes in, what comes out, and where it sits in `project-map.md`.
2. **One feature end-to-end:** Trace a single concrete input (a click, HTTP request, or CLI command) step by step across the real files and functions (`UI/caller -> handler -> logic -> datastore -> response`).
3. **Code zoom-in:** Show only the essential snippet (`5–25` lines) with `file:start-end`. Walk through the lines that decide behavior, skip boilerplate, and call out subtle lines (state updates, `await`, validation, error returns, or AI-generated quirks).
4. **Design choice & trade-off:** State *why* this code works this way instead of an obvious alternative (and if it reflects a default AI choice, explain the inherited trade-off).

Keep each teaching turn focused and concise. Unpack technical terms in plain language the first time they appear.

## 2. Hand Off to Stage 2 (Teach-Back Prompt)

End every Stage 1 explanation with **one** clear teach-back prompt, then **stop and wait** for the learner's reply. Never summarize the answer for the learner in the same turn.

Effective teach-back prompts:
- *"In your own words (without copying the snippet), trace what happens from [input] to [output] in this feature."*
- *"If an interviewer points at `function_name` in `path/file`, how would you explain what it does and why it's there in 3 sentences?"*
- *"Why does line [N] check [condition] before saving, and what breaks if it is removed?"*

## 3. Stage 2 — Diagnose Gaps & Loop Back to Stage 1

Evaluate the teach-back across four checks against the real code:

| Check | What to Look For |
| --- | --- |
| **Mechanism** | Accurate order of operations, data transformations, and state changes. |
| **Code grounding** | Links the explanation to actual files/functions/data in *this* repository rather than generic textbook theory. |
| **Failure / edge paths** | Recognizes what happens on invalid input, empty data, or external failure. |
| **Own words (no parroting)** | Unpacks buzzwords (`"JWT"`, `"middleware"`, `"state sync"`, `"API call"`) instead of echoing prior phrasing. |

### Response Pattern

1. **Confirm what is accurate** specifically (build confidence without empty praise).
2. **Name the exact gap or misconception**, citing the real `file:line` where the code behaves differently.
3. **Loop back to Stage 1 on that gap only:** re-explain just the missing link from a concrete example (trace a specific input like `userId = 42` or an empty body), show the 3–8 relevant lines, and ask the learner to restate *that part*.
4. **Cap loops sensibly:** after 2 focused loops on the same sub-detail, if the learner understands the core flow and only misses a secondary nuance, log the nuance in `Weak Spots` (`progress.md`) for later review and move forward to preserve momentum.

## 4. Honest Authorship Calibration

While reviewing each feature in Teach-back, ask naturally (without accusation):
- *"Did you write this flow yourself, generate it with AI, or mix both?"*

Help the learner form crisp, honest ownership statements:
- Good: *"I asked Cursor to scaffold the CRUD routes, then I changed the query in `tasks.py:42` to filter by the logged-in user and fixed the date parsing bug."*
- Never script false claims (*"say you architected the whole auth module from scratch"*).

## 5. Handling Interruptions (Any Stage)

When the learner interrupts with a question (*"Wait, what does `async` actually do here?"* or *"Can we look at `db.py` first?"*):

1. **Pause** the active stage (retain the exact stage, topic, or question index).
2. **Answer directly** using an example from the project's own codebase (`file:line`), keeping the explanation tight.
3. Confirm understanding, then ask: *"Ready to pick back up at [Stage X — topic/question]?"*

## 6. Stage 2 Exit Gate

Move to Stage 3 (Interview) or the next feature once the learner:
- Explains the end-to-end flow accurately in their own words,
- Links it to the real files/functions, and
- Identifies at least one failure or edge case accurately.

Update the topic status in `progress.md` (`Needs Loop` → `Passed`) before transitioning.
