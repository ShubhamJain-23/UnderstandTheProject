# Coaching Progress: `<project-name>`

> **Next-session handoff:**
> - **In `claude.ai`**: Save this `progress.md` and re-upload it alongside the project `.zip` in the next session to resume where the previous session ended.
> - **In Claude Code / local workspace**: Keep this file in the project folder (or `.project-coach/progress.md`, gitignored) so the coach reloads scores and weak spots automatically.

## Session Metadata

- **Project**: `<project-name>`
- **Last Updated**: `YYYY-MM-DD`
- **Sessions Completed**: `1`
- **Mode**: `<local folder | uploaded zip>`
- **Target Interview / Context**: `<e.g., SWE intern interview | university viva | portfolio walkthrough>`
- **Current Stage**: `<0-Scan | 1-Teach | 2-Teach-back | 3-Interview | 4-Prove-it | 5-Report>`
- **Current Focus**: `<feature/topic paused at, or "Ready for next drill">`

## Scoring Key (0–3)

- `0` — **Can't answer**: blank, wrong guess, or contradicts actual code
- `1` — **Recites**: repeats buzzwords or prior coach phrasing without mechanism
- `2` — **Explains**: explains *how* it works in the learner's own words tied to real files
- `3` — **Can defend & modify**: justifies trade-offs, handles failure modes, predicts changes accurately

## Resume Claim Audit Snapshot

| Claim | Status (`Verified / Partial / Missing / Unmeasured`) | Action Needed |
| --- | --- | --- |
| `<claim summary>` | `<status>` | `<keep as-is / rewrite bullet / implement in code>` |

## Topics Covered (Teach → Explain Back)

| Topic / Feature | Files | Teach-Back Status | Authorship (`Self / AI / Mixed`) | Notes / Remaining Gap |
| --- | --- | --- | --- | --- |
| `<topic>` | `<file1, file2>` | `Not Started \| Needs Loop \| Passed` | `<what the author wrote vs what AI helped with>` | `<short note>` |

## Mock Interview Log (Stage 3)

| Date | Category | Question Summary | Score (0–3) | Evidence / Missing Piece |
| --- | --- | --- | --- | --- |
| `YYYY-MM-DD` | `<Category>` | `<question asked>` | `<0-3>` | `<what worked or what was missed>` |

## Prove-It Challenges (Stage 4)

| Date | Challenge | Type (`Bug Fix / Feature Change`) | Score (0–3) | Files & Verification Notes |
| --- | --- | --- | --- | --- |
| `YYYY-MM-DD` | `<challenge summary>` | `<type>` | `<0-3>` | `<files touched / test result>` |

## Weak Spots & Misconceptions

- `<Topic / Gap>` (`file:line`) — `<exact misconception or missing link observed>`

## Honest Authorship Talking Points

- `<Feature / Layer>`: `<truthful 1-2 sentence explanation of AI role + human decisions and verification>`

## What to Revise Next (Stage 5 Action Plan)

1. **Read & trace**: Open `<file:lines>` and trace `<specific flow>` without looking at notes.
2. **Code drill / fix**: `<concrete small fix, test, or missing check to implement or trace>`.
3. **Next session start**: `<exact stage/question/topic to resume first>`.
