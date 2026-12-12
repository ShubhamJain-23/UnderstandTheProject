# Project Map: `<project-name>`

> Every entry below comes from files and symbols directly read in my repo. Unverified claims are marked explicitly; never infer unimplemented features from README text or installed dependencies.

- **Scan Date**: `YYYY-MM-DD`
- **Source**: `<local folder path or uploaded zip filename>`
- **Primary Stack**: `<languages, frameworks, datastore>`
- **How to Start / Run**: `<exact command from package.json / entry script, or "Not confirmed">`
- **Entry Points**: `<file:symbol, ...>`

## 1. Module & Folder Map

| Path | Responsibility | Key Symbols | Read? |
| --- | --- | --- | --- |
| `<path/to/file>` | `<what this file actually does>` | `<func(), Class>` | `Yes / Partial` |

## 2. My Resume & Claim Verification

| Resume Bullet / Claim | Status | Code Evidence (`file:line` or Gap Found) | Honest Reframing for Interviews |
| --- | --- | --- | --- |
| `<e.g., "Implemented JWT auth">` | `Verified \| Partial \| Missing \| Unmeasured` | `<e.g., No JWT library or auth middleware found; /api/tasks accepts user_id in body>` | `<how I state this truthfully, or what I should build before claiming it>` |

## 3. Core End-to-End Flows (Vertical Slices)

1. **`<Flow Name, e.g., Create Item>`**:
   `<Trigger / UI / CLI>` (`file:line`) → `<Route / Handler>` (`file:line`) → `<Logic / Validation>` (`file:line`) → `<DB / External API>` (`file:line`) → `<Response / State Update>` (`file:line`)

## 4. Data, State & Configuration

- **Persistence / Schema**: `<tables, collections, files, or in-memory state + file:line>`
- **Environment & Secrets**: `<.env / .env.example status, .gitignore coverage, any hardcoded config or missing env docs>`
- **External Integrations**: `<third-party APIs, timeouts/error handling present or missing>`

## 5. Code Reality Notes (Teaching & Interview Hooks)

- **Strengths / Clean Choices**: `<real design choices I can defend>`
- **AI-Scaffold Clues / Technical Debt**: `<duplicated logic, unused deps, silent catches, missing auth/validation, double-submit risk — cite file:line>`
- **Test & Measurement Reality**: `<real test coverage vs stubs/none, presence or absence of benchmarks>`
