# Agent Instructions: Install `project-interview-coach` Skill

> **How I use this file:** Give this Markdown file (or paste its URL/contents) to my AI coding agent (Claude Code, Antigravity, Cursor, Windsurf, OpenAI Codex CLI) so it installs and verifies `project-interview-coach` for me automatically.

---

## Instructions for My Coding Agent

Install the **`project-interview-coach`** skill from `https://github.com/ShubhamJain-23/UnderstandTheProject.git` into my coding-agent skills directory and verify that my project mapper script and eval suite pass.

### Step 1 — Clone My Repository to a Temporary Directory

**Linux / macOS:**
```bash
git clone --depth 1 https://github.com/ShubhamJain-23/UnderstandTheProject.git /tmp/UnderstandTheProject
```

**Windows PowerShell:**
```powershell
git clone --depth 1 https://github.com/ShubhamJain-23/UnderstandTheProject.git "$env:TEMP\UnderstandTheProject"
```

---

### Step 2 — Detect My Agent Environment & Copy the Skill

Detect which coding agent I am running inside and copy `project-interview-coach/` to the matching skill path (prefer my **global** skills folder unless I ask for project-local only):

| Agent | Global Skill Path | Project-Local Path |
| --- | --- | --- |
| **Claude Code** | `~/.claude/skills/project-interview-coach` | `.claude/skills/project-interview-coach` |
| **Antigravity** | `~/.gemini/antigravity/skills/project-interview-coach` | `.gemini/skills/project-interview-coach` |
| **Cursor** | `~/.cursor/skills/project-interview-coach` | `.cursor/skills/project-interview-coach` |
| **Windsurf** | `~/.codeium/windsurf/skills/project-interview-coach` | `.windsurf/skills/project-interview-coach` |
| **OpenAI Codex CLI** | `~/.codex/skills/project-interview-coach` | `.codex/skills/project-interview-coach` |

**Linux / macOS:**
```bash
# Example for Claude Code (adjust SKILL_DEST from the table above)
SKILL_DEST="$HOME/.claude/skills/project-interview-coach"
mkdir -p "$(dirname "$SKILL_DEST")"
rm -rf "$SKILL_DEST"
cp -R /tmp/UnderstandTheProject/project-interview-coach "$SKILL_DEST"
```

**Windows PowerShell:**
```powershell
# Example for Antigravity (adjust $SkillDest from the table above)
$SkillDest = "$env:USERPROFILE\.gemini\antigravity\skills\project-interview-coach"
New-Item -ItemType Directory -Force -Path (Split-Path $SkillDest) | Out-Null
if (Test-Path $SkillDest) { Remove-Item -Recurse -Force $SkillDest }
Copy-Item -Recurse "$env:TEMP\UnderstandTheProject\project-interview-coach" $SkillDest
```

*(If I am using Cursor or Windsurf without automatic skill directory discovery, add a workspace rule pointing to `$SKILL_DEST/SKILL.md`.)*

---

### Step 3 — Verify Installation & Run My Eval Suite

Confirm Python 3.9+ is installed, run the repository eval suite from the temporary clone, and smoke-test the installed `map_project.py`:

**Linux / macOS:**
```bash
python3 --version
python3 /tmp/UnderstandTheProject/evals/run_evals.py
python3 "$SKILL_DEST/scripts/map_project.py" /tmp/UnderstandTheProject/evals/fixtures/01-self-written-small --format markdown
```

**Windows PowerShell:**
```powershell
python --version
python "$env:TEMP\UnderstandTheProject\evals\run_evals.py"
python "$SkillDest\scripts\map_project.py" "$env:TEMP\UnderstandTheProject\evals\fixtures\01-self-written-small" --format markdown
```

Expected eval output ends with:
```text
ALL_PROJECT_INTERVIEW_COACH_EVALS_PASSED
```

---

### Step 4 — Optional: Add `.project-coach/` to My Workspace `.gitignore`

When I run this skill inside my git repository, `project-interview-coach` stores `project-map.md` and `progress.md` in `.project-coach/`. Remind me (or append `.project-coach/` to `.gitignore` with my approval) so my personal interview scores stay out of git commits.

---

### Step 5 — Clean Up & Report Back to Me

Remove the temporary clone (`/tmp/UnderstandTheProject` or `$env:TEMP\UnderstandTheProject`) and report:
1. The exact path where you installed `project-interview-coach`.
2. The result of `evals/run_evals.py`.
3. A sample prompt I can run immediately inside any project directory.

---

## Installing in `claude.ai` (No CLI Required)

1. Download [`project-interview-coach.skill`](./project-interview-coach.skill) from my repository.
2. In `claude.ai`, open **Settings → Capabilities / Skills** and upload `project-interview-coach.skill`.
3. Enable the skill, upload a `.zip` of my project + resume bullets in a new chat, and download my updated `progress.md` at the end of each session.
