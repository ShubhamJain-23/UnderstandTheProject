# Project Interview Question Bank

Always adapt placeholders (`this function`, `this form`, `this endpoint`) to real files, functions, and flows from `project-map.md`. Inspect the referenced code *before* asking so the learner's answer can be evaluated against reality.

---

## Part A — Core Foundational Questions

### Architecture & Startup
1. **In 60 seconds, what problem does this project solve, and how is the codebase organized to do it?**
   - *Code check*: Entry point(s) and top-level modules from `project-map.md`.
   - *Cross-question*: `"Walk through what runs first when the app starts."`
   - *1 vs 3*: `1` = reads README pitch; `3` = maps real directories/entry points to responsibilities and startup order.
2. **Why did you choose this stack/framework (`[framework/DB from manifest]`) over a simpler or alternative option?**
   - *Code check*: `package.json` / `pyproject.toml` dependencies + whether advanced framework features are actually used.
   - *Cross-question*: `"If this were rebuilt with half the dependencies, which one could be dropped first?"`
3. **Where does application state live, and what happens when the server restarts or the page refreshes?**
   - *Code check*: DB queries, in-memory dicts/globals, `localStorage`, session cookies.
   - *Cross-question*: `"What data is lost if the process crashes right now?"`

### Resume Claim Verification
4. **Your resume/description mentions `[claim]`. Where in the code is that implemented, and how does it work?**
   - *Code check*: Compare against Stage 0 Claim Audit (`Verified` / `Partial` / `Missing` / `Unmeasured`).
   - *Cross-question*: If `Partial` or `Missing`: `"Looking at [file], that piece isn't wired up yet — how would you answer if an interviewer asks to see it?"`

### Error Handling & Testing
5. **How did you test that this actually works, and what edge case is still untested?**
   - *Code check*: Real test files (`tests/`, `*.test.*`) versus empty/placeholder tests or manual testing only.
   - *Cross-question*: `"What happens if an empty string, negative number, or missing field is sent to [endpoint/command]?"`

---

## Part B — Targeted Probe Questions

### 1. AI-Assisted Development
- **Which AI tools did you use, and for which parts?**
  - *Code check*: Spot boilerplate scaffolds, mixed coding styles, or complex helper modules versus simple routes.
  - *Cross-question*: `"Point to one file written mostly by hand and one file AI helped most on — how can a reviewer tell?"`
  - *Honesty check*: Never coach the learner to deny AI use; help them explain *how* they directed, reviewed, and modified the output.
- **Tell me about a time the AI gave you wrong code. How did you notice?**
  - *Code check*: Look for leftover bug fixes, comments, workarounds, or edge cases that fail if untested.
  - *Cross-question*: `"What symptom showed up first, and what changed to fix it?"`
- **How did you verify code you didn't write yourself?**
  - *Code check*: Presence of unit/integration tests, curl/manual scripts, logging, type checks, or lack thereof.
  - *Cross-question*: `"Without tests covering [module], how was bad input verified?"`
- **Which AI suggestion did you reject, and why?**
  - *Code check*: Unused deps, simpler choices made over heavy abstractions, or places where AI over-complicated a route.
  - *Cross-question*: `"What would have gone wrong in the project if that suggestion had been kept?"`

### 2. Code-Level Probing
- **Trace one button click from the screen to the database and back.** *(Non-web adaptation: trace one CLI command / API request from input to storage and back.)*
  - *Code check*: Read the full vertical slice (`UI handler -> API route -> service/validation -> DB query -> response -> UI render`) before asking.
  - *Cross-question*: `"What exact HTTP method/route or function call happens in the middle, and what shape is the response?"`
- **What breaks if I delete this function?** *(Point to a real function `fn()` in `file:line`.)*
  - *Code check*: Grep/check all callers of `fn()` and any side effects. (Also effective to pick a dead/unused function if one exists to test whether the learner knows it is unused.)
  - *Cross-question*: `"Which user flow fails first, and what error appears?"`
- **Which part of your code are you least happy with?**
  - *Code check*: Long functions, duplicated handlers, hardcoded config, silent error blocks, missing tests.
  - *Cross-question*: `"How would [specific file/function] be refactored with two extra hours?"`
- **Where is the same logic repeated?**
  - *Code check*: Identify 2 real files/blocks in the repository that duplicate validation, formatting, auth checks, or fetch calls.
  - *Cross-question*: `"If the rule changes tomorrow, how many places have to be updated — and how could one shared helper replace them?"`

### 3. Debugging and Change
- **A user says login works on your laptop but not on the live site. Where do you look first?** *(Adapt to core app flow if the project has no login.)*
  - *Code check*: Check CORS origins, cookie `Secure`/`SameSite`, env vars, localhost URLs hardcoded in client code, DB connection strings, HTTPS/proxy headers.
  - *Cross-question*: `"In the actual config ([file]), which exact setting or URL would fail in production?"`
- **This page takes 10 seconds to load. How do you find the cause?** *(Adapt to slow command/endpoint for non-UI projects.)*
  - *Code check*: Look for N+1 DB queries in loops, unindexed lookups, synchronous blocking calls, sequential awaits, uncached external API calls, or huge payloads.
  - *Cross-question*: `"Looking at [route/function], which step inside it could dominate those 10 seconds, and how would it be measured before optimizing?"`
- **Add a new field to this form. Which files must change?** *(Adapt to "Add a new parameter/flag/field to [endpoint/CLI/model]".)*
  - *Code check*: Trace UI form/CLI parser, client state/API payload, backend validation/schema, DB model/migration, response/render, and tests.
  - *Cross-question*: `"What breaks if the frontend/CLI and database are updated, but the validation schema in [file] is forgotten?"`

### 4. Security and Reliability
- **Where are your API keys and passwords stored? Are any in GitHub?**
  - *Code check*: Check `map_project.py` env hygiene flags (`.env` versus `.gitignore`, `.env.example`, hardcoded keys/secrets in source). Never read or print `.env` secret values.
  - *Cross-question*: `"If a key had been committed once and deleted in a later commit, is it safe? What should happen next?"`
- **Can one user see another's data by changing an ID in the URL?**
  - *Code check*: Inspect `GET/PUT/DELETE /:id` routes or queries to see whether ownership (`WHERE id = ? AND user_id = current_user.id`) is enforced or missing (IDOR).
  - *Cross-question*: `"Look at [route in file:line] — does it check who owns that ID, or only that the user is logged in (or not even that)?"`
- **What happens if the submit button is clicked twice?** *(Adapt to repeated API request / webhook / script re-run.)*
  - *Code check*: Check button disabled/loading state on frontend, idempotency keys, DB unique constraints, or duplicate row creation on backend.
  - *Cross-question*: `"In [UI/route file], what prevents two identical rows or charges from being created?"`
- **What happens if a third-party API is slow or down?** *(Adapt to DB/filesystem/external service failure if no third-party API.)*
  - *Code check*: Check `timeout=` arguments on `requests`/`fetch`, `try/catch` handling, fallback responses, and user-facing error states.
  - *Cross-question*: `"In [file:line], is there a timeout on that call? What status code or UI state appears if it hangs for 30 seconds?"`

### 5. Ownership and Judgement
- **What did you deliberately leave out, and why?**
  - *Code check*: Look at `TODO`s, README "Future work", or obvious missing features (pagination, email reset, roles) to distinguish deliberate scope cuts from forgotten gaps.
  - *Cross-question*: `"With one extra week, which omitted feature matters most for a real user?"`
- **Has a real person used it? What did they say?**
  - *Code check*: Look for real usage clues (seed data versus real UX edge-case handling, feedback fixes, docs).
  - *Cross-question*: `"What surprised the author when someone else tried it—or if nobody has yet, what is the first friction point a stranger would hit?"`
- **How did you measure any improvement you claim on your resume?**
  - *Code check*: Check Stage 0 `Unmeasured` claims (`"faster"`, `"95% accuracy"`, `"reduced latency"`). Look for benchmark scripts, timing logs, or eval datasets.
  - *Cross-question*: `"Without a benchmark script in the repository, what exact honest wording should replace that bullet—or how could it be measured in 30 minutes?"`
- **What is one thing you don't understand fully yet?**
  - *Code check*: Pick a tricky area (async concurrency, ORM lazy loading, JWT refresh, React re-renders, webpack/build config) the learner seemed shaky on during Stages 1–3.
  - *Cross-question*: `"Let's zoom into [file:line] for two minutes to close that gap."`
