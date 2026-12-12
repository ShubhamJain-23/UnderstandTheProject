# Stage 0: Codebase Analysis & Claim Verification

Goal: turn raw repository files into an accurate `project-map.md` where every component, flow, and resume claim is verified against code actually read.

## 1. Run `map_project.py` First

Run the scanner from `<skill_dir>`:

```bash
python <skill_dir>/scripts/map_project.py <project_folder_or_zip> --format markdown
```

- Works on both a local folder (Claude Code / IDE) and an uploaded `.zip` archive (`claude.ai`).
- If shell execution is unavailable (e.g., file-read-only chat), inspect the folder tree manually: list top-level files, dependency manifests, `src/` / `app/` files, and tests, skipping `node_modules/`, `.git/`, `__pycache__/`, `.venv/`, `dist/`, and `build/`.
- Never read or print `.env`, `*.pem`, `*.key`, or credential files; check only whether they exist and whether `.gitignore` excludes `.env`.

## 2. High-Signal Reading Order

`map_project.py` identifies *candidates*. Open and read the actual files in this order before drawing conclusions:

1. **Manifest & scripts** (`package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, etc.): confirm how the app actually boots, builds, and runs tests. Treat installed dependencies as *clues*, not proof of usage.
2. **Entry point** (`main.py`, `app.py`, `server.ts`, `src/index.tsx`, etc.): trace startup wiring, middleware order, and registered routers.
3. **Config & environment** (`.env.example`, `config.*`, `settings.py`): identify required environment variables, hardcoded defaults, and secret handling.
4. **One core vertical slice end-to-end**: follow the project's primary action from trigger (UI component, API route, or CLI command) → validation/business logic → database/external API → response/state update.
5. **Auth, authorization & error paths**: check whether routes verify identity and resource ownership (e.g. filtering queries by `user_id`), and how `try/catch` or `except` blocks behave on failure.
6. **Tests & benchmarks**: verify whether tests assert real behavior or are empty/placeholder stubs, and whether any performance measurements exist.

Treat `README.md`, comments, and resume bullets as **claims to verify**, never as truth.

## 3. Resume & Claim Verification Protocol

If the student provides resume bullets, a project pitch, or verbal claims, break each bullet into atomic claims (technology, architecture, security, performance metric, user traction) and check every single one against the code:

| Classification | When to Assign | Required Evidence |
| --- | --- | --- |
| `Verified` | Feature is implemented and wired into a live path. | Exact `file:line` and function/symbol name. |
| `Partial` | Helper or dependency exists, or a simpler substitute is used (e.g., in-memory `dict` instead of Redis; JWT dependency installed but middleware never attached). | Cite what exists (`file:line`) and what is missing. |
| `Missing` | Claimed technology, pattern, or feature does not exist in the codebase. | State which files/manifests were checked and found absent. |
| `Unmeasured` | Quantitative claim (`"40% faster"`, `"99% accuracy"`, `"handles 10k req/s"`) has no benchmark, timer, load test, or log evidence in the repo. | Note absence of measurement code/data; prompt student on how they tested it. |

Deliver mismatches calmly and constructively: catching an overclaimed bullet now protects the student from failing the first follow-up in a real interview.

## 4. Recognizing AI-Generated Patterns (Non-Judgmental Probes)

When scanning code, note concrete patterns typical of AI-generated or hastily assembled projects so you can teach and probe them later:

- **Installed-but-unused dependencies** or orphaned helper files never imported by the entry point.
- **Duplicated logic** across handlers/components instead of a shared helper.
- **Silent failure blocks** (`except Exception: pass`, empty `catch (e) {}`, or returning `200 OK` on error).
- **Missing security boundaries**: trusting `user_id` from the request body, missing auth checks on single-item `GET/DELETE /:id` routes, hardcoded fallback secrets (`"dev-secret"`).
- **Mixed conventions** across files (e.g., raw SQL in one route and ORM in another, or conflicting state libraries).

## 5. Stage 0 Completion Gate

Stage 0 is complete only when:
- `project-map.md` (following `assets/project-map.md`) is populated exclusively from files directly read, with `file:line` citations.
- Every resume or student claim is classified (`Verified`, `Partial`, `Missing`, or `Unmeasured`).
- You present a brief **Big Picture + Claim Audit** summary to the student, propose the best starting feature slice (usually the core flow or highest-risk claim), and ask if they want to start there or pick another focus (or resume from an uploaded/saved `progress.md`).
