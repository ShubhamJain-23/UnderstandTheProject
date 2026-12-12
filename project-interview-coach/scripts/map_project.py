#!/usr/bin/env python3
"""Scan a project folder or .zip archive and emit a grounded structural map.

Produces either Markdown (default) or JSON containing:
- folder tree (with noise/vendor directories filtered)
- language file & line counts
- parsed dependency manifests & capability clues (marked to verify in code)
- candidate entry points, routes/endpoints, data models, tests, and env hygiene flags

Standard-library only. Never reads or prints contents of .env or secret key files.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]


IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".nox",
    ".venv",
    "venv",
    "env",
    ".conda",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".parcel-cache",
    "target",
    "bin",
    "obj",
    "vendor",
    "coverage",
    ".coverage",
    "htmlcov",
    ".idea",
    ".vscode",
    ".cache",
    "Pods",
    "DerivedData",
    ".gradle",
    ".project-coach",
}

SECRET_EXACT_NAMES = {
    ".env",
    ".env.local",
    ".env.development",
    ".env.production",
    ".env.staging",
    ".env.test",
    "id_rsa",
    "id_ed25519",
    ".npmrc",
    ".pypirc",
}

SECRET_EXTENSIONS = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}

ENV_EXAMPLE_NAMES = {".env.example", ".env.sample", ".env.template"}

LANGUAGE_BY_EXT = {
    ".py": "Python",
    ".pyw": "Python",
    ".ipynb": "Jupyter Notebook",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript (JSX)",
    ".ts": "TypeScript",
    ".mts": "TypeScript",
    ".tsx": "TypeScript (TSX)",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SASS",
    ".sql": "SQL",
    ".prisma": "Prisma Schema",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".c": "C",
    ".h": "C/C++ Header",
    ".cpp": "C++",
    ".hpp": "C++ Header",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".dart": "Dart",
    ".sh": "Shell",
    ".bash": "Shell",
    ".ps1": "PowerShell",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".json": "JSON",
    ".jsonl": "JSON Lines",
    ".toml": "TOML",
    ".xml": "XML",
    ".md": "Markdown",
    ".tf": "Terraform",
    ".graphql": "GraphQL",
    ".gql": "GraphQL",
}

LANGUAGE_BY_NAME = {
    "Dockerfile": "Docker",
    "Makefile": "Makefile",
    "Procfile": "Procfile",
}

ENTRY_FILENAMES = {
    "main.py",
    "app.py",
    "server.py",
    "run.py",
    "manage.py",
    "wsgi.py",
    "asgi.py",
    "cli.py",
    "__main__.py",
    "index.js",
    "index.mjs",
    "index.ts",
    "server.js",
    "server.ts",
    "app.js",
    "app.ts",
    "main.js",
    "main.ts",
    "app.jsx",
    "app.tsx",
    "App.jsx",
    "App.tsx",
    "main.go",
    "main.rs",
    "Program.cs",
    "Application.java",
    "Main.java",
}

ENTRY_PATH_PATTERNS = (
    re.compile(r"(^|/)src/(main|index|app|server)\.(js|ts|jsx|tsx|py)$"),
    re.compile(r"(^|/)(src/)?app/page\.(js|jsx|ts|tsx)$"),
    re.compile(r"(^|/)(src/)?app/layout\.(js|jsx|ts|tsx)$"),
    re.compile(r"(^|/)(src/)?pages/index\.(js|jsx|ts|tsx)$"),
)

ROUTE_PATTERNS = (
    re.compile(r"@(?:app|router|bp|blueprint)\.(?:get|post|put|patch|delete|route)\b"),
    re.compile(r"\b(?:app|router)\.(?:get|post|put|patch|delete|use)\s*\("),
    re.compile(r"\bexport\s+(?:async\s+)?function\s+(?:GET|POST|PUT|PATCH|DELETE)\b"),
    re.compile(r"@(?:Get|Post|Put|Patch|Delete|RequestMapping)\b"),
    re.compile(r"\b(?:http\.HandleFunc|r\.(?:GET|POST|PUT|DELETE))\s*\("),
    re.compile(r"\bpath\s*\(\s*['\"]"),
)

MODEL_PATTERNS = (
    re.compile(r"^\s*class\s+\w+\s*\([^)]*(?:BaseModel|db\.Model|models\.Model|SQLModel|Base)\b"),
    re.compile(r"^\s*CREATE\s+TABLE\b", re.IGNORECASE),
    re.compile(r"^\s*model\s+\w+\s*\{", re.MULTILINE),
    re.compile(r"\bnew\s+(?:mongoose\.)?Schema\s*\("),
    re.compile(r"\b(?:pgTable|sqliteTable|mysqlTable)\s*\("),
)

ENTRYPOINT_CODE_PATTERNS = (
    re.compile(r"""if\s+__name__\s*==\s*['"]__main__['"]\s*:"""),
    re.compile(r"\buvicorn\.run\s*\("),
    re.compile(r"\bapp\.listen\s*\("),
    re.compile(r"\b(?:ReactDOM\.)?createRoot\s*\("),
    re.compile(r"\bfunc\s+main\s*\(\s*\)"),
)

CAPABILITY_KEYWORDS: dict[str, dict[str, str]] = {
    "web_framework": {
        "fastapi": "FastAPI",
        "flask": "Flask",
        "django": "Django",
        "starlette": "Starlette",
        "express": "Express",
        "fastify": "Fastify",
        "hono": "Hono",
        "next": "Next.js",
        "react": "React",
        "vue": "Vue",
        "svelte": "Svelte",
        "@nestjs/core": "NestJS",
        "gin-gonic/gin": "Gin",
        "axum": "Axum",
        "actix-web": "Actix Web",
    },
    "database_orm": {
        "sqlalchemy": "SQLAlchemy",
        "sqlmodel": "SQLModel",
        "psycopg2": "PostgreSQL (psycopg2)",
        "psycopg2-binary": "PostgreSQL (psycopg2)",
        "psycopg": "PostgreSQL (psycopg)",
        "asyncpg": "PostgreSQL (asyncpg)",
        "pymongo": "MongoDB (pymongo)",
        "motor": "MongoDB (motor)",
        "sqlite3": "SQLite",
        "prisma": "Prisma",
        "@prisma/client": "Prisma Client",
        "drizzle-orm": "Drizzle ORM",
        "mongoose": "Mongoose",
        "pg": "node-postgres",
        "better-sqlite3": "better-sqlite3",
        "typeorm": "TypeORM",
    },
    "cache_queue": {
        "redis": "Redis",
        "ioredis": "Redis (ioredis)",
        "@upstash/redis": "Upstash Redis",
        "celery": "Celery",
        "bullmq": "BullMQ",
        "dramatiq": "Dramatiq",
    },
    "auth_security": {
        "pyjwt": "PyJWT",
        "python-jose": "python-jose",
        "passlib": "passlib",
        "bcrypt": "bcrypt",
        "bcryptjs": "bcryptjs",
        "jsonwebtoken": "jsonwebtoken",
        "jose": "jose",
        "next-auth": "NextAuth",
        "@clerk/nextjs": "Clerk",
        "better-auth": "Better Auth",
        "passport": "Passport",
        "helmet": "Helmet",
        "cors": "CORS",
    },
    "ai_llm": {
        "openai": "OpenAI SDK",
        "anthropic": "Anthropic SDK",
        "google-generativeai": "Google Generative AI",
        "google-genai": "Google GenAI",
        "@google/genai": "Google GenAI",
        "langchain": "LangChain",
        "langgraph": "LangGraph",
        "llama-index": "LlamaIndex",
        "ai": "Vercel AI SDK",
        "@ai-sdk/openai": "Vercel AI SDK (OpenAI)",
        "@ai-sdk/anthropic": "Vercel AI SDK (Anthropic)",
        "transformers": "HuggingFace Transformers",
        "torch": "PyTorch",
        "scikit-learn": "scikit-learn",
    },
    "testing": {
        "pytest": "pytest",
        "unittest": "unittest",
        "jest": "Jest",
        "vitest": "Vitest",
        "mocha": "Mocha",
        "playwright": "Playwright",
        "@playwright/test": "Playwright",
        "cypress": "Cypress",
    },
}

MAX_TEXT_SCAN_BYTES = 512 * 1024
MAX_ZIP_FILES = 10000
MAX_ZIP_BYTES = 200 * 1024 * 1024


@dataclass
class ScanResult:
    project_name: str
    source_type: str
    root_path: str
    total_files: int = 0
    total_lines: int = 0
    ignored_dirs_seen: list[str] = field(default_factory=list)
    tree_lines: list[str] = field(default_factory=list)
    tree_truncated: bool = False
    languages: list[dict[str, Any]] = field(default_factory=list)
    manifests: list[dict[str, Any]] = field(default_factory=list)
    capability_clues: dict[str, list[str]] = field(default_factory=dict)
    entry_points: list[dict[str, Any]] = field(default_factory=list)
    routes: list[dict[str, Any]] = field(default_factory=list)
    models: list[dict[str, Any]] = field(default_factory=list)
    tests: list[str] = field(default_factory=list)
    docs_and_infra: list[str] = field(default_factory=list)
    env_hygiene: dict[str, Any] = field(default_factory=dict)


def _configure_stdio() -> None:
    """Use UTF-8 stdout/stderr when supported so tree output works on Windows."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def is_secret_file(path: Path) -> bool:
    """Return True for files whose contents must never be read or printed."""
    name = path.name
    lower = name.lower()
    if lower in ENV_EXAMPLE_NAMES:
        return False
    if lower in SECRET_EXACT_NAMES or lower.startswith(".env."):
        return True
    if path.suffix.lower() in SECRET_EXTENSIONS:
        return True
    if "secret" in lower and path.suffix.lower() in {".json", ".yaml", ".yml", ".toml"}:
        return True
    if lower.startswith("credentials") and path.suffix.lower() == ".json":
        return True
    return False


def is_probably_binary(path: Path) -> bool:
    """Sniff leading bytes to skip binary files quickly."""
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" in chunk
    except OSError:
        return True


def detect_language(path: Path) -> str | None:
    """Map a file path to a human-readable language label."""
    if path.name in LANGUAGE_BY_NAME:
        return LANGUAGE_BY_NAME[path.name]
    ext = path.suffix.lower()
    if ext in LANGUAGE_BY_EXT:
        return LANGUAGE_BY_EXT[ext]
    if path.name.startswith("Dockerfile"):
        return "Docker"
    return None


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> Path:
    """Extract a zip archive safely while skipping ignored noise directories."""
    total_bytes = 0
    extracted_count = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            member_posix = PurePosixPath(info.filename)
            if info.is_dir():
                continue
            if member_posix.is_absolute() or ".." in member_posix.parts:
                raise ValueError(f"Unsafe zip member path rejected: {info.filename}")
            if any(part in IGNORED_DIRS for part in member_posix.parts):
                continue

            extracted_count += 1
            total_bytes += info.file_size
            if extracted_count > MAX_ZIP_FILES or total_bytes > MAX_ZIP_BYTES:
                raise ValueError("Zip archive exceeds safety scan limits.")

            target = (dest_dir / Path(*member_posix.parts)).resolve()
            dest_resolved = dest_dir.resolve()
            if dest_resolved not in target.parents and target != dest_resolved:
                raise ValueError(f"Zip slip path rejected: {info.filename}")

            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, target.open("wb") as dst:
                while True:
                    buf = src.read(65536)
                    if not buf:
                        break
                    dst.write(buf)

    entries = [p for p in dest_dir.iterdir() if p.name != "__MACOSX"]
    if len(entries) == 1 and entries[0].is_dir():
        return entries[0]
    return dest_dir


def build_tree(
    root: Path,
    max_depth: int,
    max_entries: int,
    ascii_only: bool,
) -> tuple[list[str], bool]:
    """Render a bounded directory tree skipping ignored folders."""
    tee = "|-- " if ascii_only else "├── "
    elbow = "\\-- " if ascii_only else "└── "
    pipe = "|   " if ascii_only else "│   "
    blank = "    "

    lines: list[str] = [f"{root.name}/"]
    count = 0
    truncated = False

    def walk(directory: Path, prefix: str, depth: int) -> None:
        nonlocal count, truncated
        if depth > max_depth or truncated:
            return
        try:
            children = sorted(
                directory.iterdir(),
                key=lambda p: (not p.is_dir(), p.name.lower()),
            )
        except OSError:
            return

        visible: list[Path] = []
        for child in children:
            if child.is_dir() and child.name in IGNORED_DIRS:
                continue
            visible.append(child)

        for idx, child in enumerate(visible):
            if count >= max_entries:
                lines.append(f"{prefix}... (tree truncated at {max_entries} entries)")
                truncated = True
                return
            is_last = idx == len(visible) - 1
            connector = elbow if is_last else tee
            suffix = "/" if child.is_dir() else ""
            lines.append(f"{prefix}{connector}{child.name}{suffix}")
            count += 1

            if child.is_dir():
                if depth == max_depth:
                    sub_count = sum(
                        1
                        for p in child.rglob("*")
                        if p.is_file() and not any(part in IGNORED_DIRS for part in p.parts)
                    )
                    if sub_count > 0:
                        next_prefix = prefix + (blank if is_last else pipe)
                        lines.append(f"{next_prefix}... ({sub_count} files inside)")
                        count += 1
                else:
                    walk(child, prefix + (blank if is_last else pipe), depth + 1)

    walk(root, "", 1)
    return lines, truncated


def _clean_dep_name(raw: str) -> str:
    """Extract normalized package name from a requirement line."""
    spec = raw.split(";")[0].split("#")[0].strip()
    if not spec or spec.startswith(("-", "git+", "http://", "https://")):
        return ""
    match = re.match(r"^([A-Za-z0-9_.\-@/]+)", spec)
    return match.group(1) if match else ""


def parse_package_json(path: Path, rel: str) -> dict[str, Any]:
    """Parse dependencies, scripts, and entry fields from package.json."""
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"file": rel, "type": "npm", "error": str(exc)}

    deps = sorted((data.get("dependencies") or {}).keys())
    dev_deps = sorted((data.get("devDependencies") or {}).keys())
    scripts = data.get("scripts") or {}
    entry_fields = {}
    for key in ("main", "module", "bin"):
        if key in data:
            entry_fields[key] = data[key]
    return {
        "file": rel,
        "type": "npm",
        "name": data.get("name"),
        "dependencies": deps,
        "dev_dependencies": dev_deps,
        "scripts": scripts,
        "entry_fields": entry_fields,
        "workspaces": data.get("workspaces"),
    }


def parse_requirements_txt(path: Path, rel: str) -> dict[str, Any]:
    """Parse package names from pip requirements*.txt."""
    deps: list[str] = []
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            name = _clean_dep_name(line)
            if name:
                deps.append(name)
    except OSError as exc:
        return {"file": rel, "type": "pip", "error": str(exc)}
    return {"file": rel, "type": "pip", "dependencies": sorted(set(deps))}


def parse_pyproject_toml(path: Path, rel: str) -> dict[str, Any]:
    """Parse dependencies and scripts from pyproject.toml."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    deps: list[str] = []
    dev_deps: list[str] = []
    scripts: dict[str, str] = {}
    name: str | None = None

    if tomllib is not None:
        try:
            data = tomllib.loads(raw)
            project = data.get("project") or {}
            name = project.get("name")
            for item in project.get("dependencies") or []:
                dep = _clean_dep_name(str(item))
                if dep:
                    deps.append(dep)
            for grp in (project.get("optional-dependencies") or {}).values():
                for item in grp or []:
                    dep = _clean_dep_name(str(item))
                    if dep:
                        dev_deps.append(dep)
            scripts = {str(k): str(v) for k, v in (project.get("scripts") or {}).items()}
            poetry = (data.get("tool") or {}).get("poetry") or {}
            if not name and poetry.get("name"):
                name = poetry.get("name")
            for pkg in (poetry.get("dependencies") or {}).keys():
                if pkg.lower() != "python":
                    deps.append(pkg)
            for pkg in (poetry.get("dev-dependencies") or {}).keys():
                dev_deps.append(pkg)
        except Exception:
            pass
    else:
        for match in re.finditer(r'["\']([A-Za-z0-9_.\-]+)(?:[=<>!~\[\s"\'])', raw):
            deps.append(match.group(1))

    return {
        "file": rel,
        "type": "pyproject",
        "name": name,
        "dependencies": sorted(set(deps)),
        "dev_dependencies": sorted(set(dev_deps)),
        "scripts": scripts,
    }


def parse_go_mod(path: Path, rel: str) -> dict[str, Any]:
    """Parse module name and required packages from go.mod."""
    deps: list[str] = []
    module_name = None
    in_block = False
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.split("//")[0].strip()
        if not line:
            continue
        if line.startswith("module "):
            module_name = line.split()[1]
        elif line == "require (":
            in_block = True
        elif line == ")":
            in_block = False
        elif in_block:
            deps.append(line.split()[0])
        elif line.startswith("require "):
            parts = line.split()
            if len(parts) >= 2:
                deps.append(parts[1])
    return {"file": rel, "type": "go", "name": module_name, "dependencies": sorted(set(deps))}


def parse_cargo_toml(path: Path, rel: str) -> dict[str, Any]:
    """Parse package dependencies from Cargo.toml."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    deps: list[str] = []
    name = None
    if tomllib is not None:
        try:
            data = tomllib.loads(raw)
            name = (data.get("package") or {}).get("name")
            deps.extend((data.get("dependencies") or {}).keys())
            deps.extend((data.get("dev-dependencies") or {}).keys())
        except Exception:
            pass
    return {"file": rel, "type": "cargo", "name": name, "dependencies": sorted(set(deps))}


def parse_pom_xml(path: Path, rel: str) -> dict[str, Any]:
    """Parse artifact dependencies from Maven pom.xml."""
    deps: list[str] = []
    try:
        root = ET.fromstring(path.read_text(encoding="utf-8", errors="replace"))
        for dep in root.iter():
            if dep.tag.endswith("dependency"):
                group_id = ""
                artifact_id = ""
                for child in dep:
                    if child.tag.endswith("groupId") and child.text:
                        group_id = child.text.strip()
                    elif child.tag.endswith("artifactId") and child.text:
                        artifact_id = child.text.strip()
                if artifact_id:
                    deps.append(f"{group_id}:{artifact_id}" if group_id else artifact_id)
    except ET.ParseError as exc:
        return {"file": rel, "type": "maven", "error": str(exc)}
    return {"file": rel, "type": "maven", "dependencies": sorted(set(deps))}


def parse_manifest(path: Path, rel: str) -> dict[str, Any] | None:
    """Dispatch dependency manifest parsing by filename."""
    name = path.name
    if name == "package.json":
        return parse_package_json(path, rel)
    if name.startswith("requirements") and name.endswith(".txt"):
        return parse_requirements_txt(path, rel)
    if name == "pyproject.toml":
        return parse_pyproject_toml(path, rel)
    if name == "go.mod":
        return parse_go_mod(path, rel)
    if name == "Cargo.toml":
        return parse_cargo_toml(path, rel)
    if name == "pom.xml":
        return parse_pom_xml(path, rel)
    if name == "composer.json":
        try:
            data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
            deps = sorted((data.get("require") or {}).keys())
            return {"file": rel, "type": "composer", "dependencies": deps}
        except Exception as exc:
            return {"file": rel, "type": "composer", "error": str(exc)}
    if name in {"Gemfile", "Pipfile", "setup.py", "setup.cfg", "build.gradle", "build.gradle.kts"} or path.suffix == ".csproj":
        return {"file": rel, "type": "manifest_present", "dependencies": []}
    return None


def classify_capabilities(manifests: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Infer capability clues solely from declared manifest dependencies."""
    all_deps: set[str] = set()
    for manifest in manifests:
        for dep in manifest.get("dependencies", []) + manifest.get("dev_dependencies", []):
            all_deps.add(dep.lower())

    clues: dict[str, list[str]] = {}
    for category, mapping in CAPABILITY_KEYWORDS.items():
        found = [label for pkg, label in mapping.items() if pkg in all_deps]
        if found:
            clues[category] = sorted(set(found))
    return clues


def is_test_file(rel_posix: str, name: str) -> bool:
    """Return True if path matches standard test file naming or folder conventions."""
    lower_rel = rel_posix.lower()
    lower_name = name.lower()
    if any(seg in {"tests", "__tests__", "test", "spec"} for seg in lower_rel.split("/")[:-1]):
        return True
    if lower_name.startswith("test_") and lower_name.endswith(".py"):
        return True
    if lower_name.endswith("_test.py") or lower_name.endswith("_test.go"):
        return True
    if ".test." in lower_name or ".spec." in lower_name:
        return True
    return False


def scan_project(
    root: Path,
    source_type: str,
    display_name: str,
    max_depth: int,
    max_tree_entries: int,
    ascii_only: bool,
) -> ScanResult:
    """Walk the project root and assemble a ScanResult."""
    result = ScanResult(
        project_name=display_name,
        source_type=source_type,
        root_path=str(root),
    )
    ignored_seen: set[str] = set()
    lang_files: dict[str, int] = defaultdict(int)
    lang_lines: dict[str, int] = defaultdict(int)
    entry_seen: set[tuple[str, str]] = set()
    env_files: list[str] = []
    secret_files: list[str] = []
    gitignore_lines: list[str] = []

    result.tree_lines, result.tree_truncated = build_tree(
        root, max_depth=max_depth, max_entries=max_tree_entries, ascii_only=ascii_only
    )

    for dirpath, dirnames, filenames in os.walk(root):
        kept_dirs = []
        for d in sorted(dirnames):
            if d in IGNORED_DIRS:
                ignored_seen.add(d)
            else:
                kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            rel = fpath.relative_to(root).as_posix()
            result.total_files += 1

            lower_name = fname.lower()
            if lower_name == ".gitignore":
                try:
                    gitignore_lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError:
                    pass

            if lower_name in ENV_EXAMPLE_NAMES:
                env_files.append(rel)

            if is_secret_file(fpath):
                secret_files.append(rel)
                if lower_name == ".env" or lower_name.startswith(".env."):
                    env_files.append(rel)
                continue

            if lower_name.startswith("readme") or lower_name in {
                "dockerfile",
                "docker-compose.yml",
                "docker-compose.yaml",
                "vercel.json",
                "netlify.toml",
                "fly.toml",
                "render.yaml",
                "procfile",
            } or rel.startswith(".github/workflows/"):
                result.docs_and_infra.append(rel)

            manifest = parse_manifest(fpath, rel)
            if manifest is not None:
                result.manifests.append(manifest)
                for key, val in (manifest.get("entry_fields") or {}).items():
                    target_val = str(val)
                    if (rel, f"package.json {key}: {target_val}") not in entry_seen:
                        entry_seen.add((rel, f"package.json {key}: {target_val}"))
                        result.entry_points.append(
                            {"file": rel, "line": None, "reason": f"package.json {key}: {target_val}"}
                        )

            if is_test_file(rel, fname):
                result.tests.append(rel)

            if fname in ENTRY_FILENAMES or any(pat.search(rel) for pat in ENTRY_PATH_PATTERNS):
                if (rel, "entry filename/path") not in entry_seen:
                    entry_seen.add((rel, "entry filename/path"))
                    result.entry_points.append({"file": rel, "line": None, "reason": "standard entry filename"})

            lang = detect_language(fpath)
            try:
                size = fpath.stat().st_size
            except OSError:
                continue

            if size > MAX_TEXT_SCAN_BYTES or is_probably_binary(fpath):
                if lang:
                    lang_files[lang] += 1
                continue

            try:
                lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue

            result.total_lines += len(lines)
            if lang:
                lang_files[lang] += 1
                lang_lines[lang] += len(lines)

            if lang in {"Markdown", "JSON", "YAML", "TOML", "XML"}:
                continue

            for lineno, line in enumerate(lines[:1000], start=1):
                if any(pat.search(line) for pat in ENTRYPOINT_CODE_PATTERNS):
                    key = (rel, "runtime entry marker")
                    if key not in entry_seen:
                        entry_seen.add(key)
                        result.entry_points.append(
                            {"file": rel, "line": lineno, "reason": line.strip()[:100]}
                        )
                if len(result.routes) < 60 and any(pat.search(line) for pat in ROUTE_PATTERNS):
                    result.routes.append({"file": rel, "line": lineno, "snippet": line.strip()[:120]})
                if len(result.models) < 40 and any(pat.search(line) for pat in MODEL_PATTERNS):
                    result.models.append({"file": rel, "line": lineno, "snippet": line.strip()[:120]})

    result.ignored_dirs_seen = sorted(ignored_seen)
    result.languages = [
        {"language": lang, "files": lang_files[lang], "lines": lang_lines[lang]}
        for lang in sorted(lang_files, key=lambda k: (-lang_files[k], -lang_lines[k], k))
    ]
    result.capability_clues = classify_capabilities(result.manifests)

    gitignore_ignores_env = any(
        line.strip() in {".env", ".env*", "*.env", "/.env"}
        for line in gitignore_lines
        if line.strip() and not line.strip().startswith("#")
    )
    result.env_hygiene = {
        "has_gitignore": bool(gitignore_lines) or (root / ".gitignore").exists(),
        "gitignore_ignores_env": gitignore_ignores_env,
        "env_files_present": sorted(set(env_files)),
        "secret_files_skipped": sorted(set(secret_files)),
        "committed_env_warning": (".env" in env_files and not gitignore_ignores_env),
    }
    return result


def format_markdown(scan: ScanResult) -> str:
    """Format ScanResult as concise Markdown ready for Stage 0 analysis."""
    parts: list[str] = [
        f"# Project Scan: `{scan.project_name}`",
        "",
        f"- **Source type**: `{scan.source_type}`",
        f"- **Scanned path**: `{scan.root_path}`",
        f"- **Files scanned**: {scan.total_files} ({scan.total_lines} lines across text files)",
        f"- **Ignored directories skipped**: {', '.join(scan.ignored_dirs_seen) if scan.ignored_dirs_seen else 'none'}",
        "",
        "## Folder Tree",
        "```text",
        *scan.tree_lines,
        "```",
        "",
        "## Languages",
    ]
    if scan.languages:
        parts.extend(["| Language | Files | Lines |", "| --- | ---: | ---: |"])
        for item in scan.languages:
            parts.append(f"| {item['language']} | {item['files']} | {item['lines']} |")
    else:
        parts.append("_No recognized language files found._")

    parts.extend(["", "## Dependencies & Manifests"])
    if scan.manifests:
        for m in scan.manifests:
            parts.append(f"### `{m['file']}` (`{m['type']}`)")
            if m.get("error"):
                parts.append(f"- Parse error: {m['error']}")
                continue
            if m.get("name"):
                parts.append(f"- Package name: `{m['name']}`")
            deps = m.get("dependencies") or []
            dev_deps = m.get("dev_dependencies") or []
            parts.append(f"- Dependencies ({len(deps)}): {', '.join(f'`{d}`' for d in deps[:30]) or '_none_'}")
            if dev_deps:
                parts.append(f"- Dev dependencies ({len(dev_deps)}): {', '.join(f'`{d}`' for d in dev_deps[:20])}")
            scripts = m.get("scripts") or {}
            if scripts:
                script_str = ", ".join(f"`{k}` -> `{v}`" for k, v in list(scripts.items())[:10])
                parts.append(f"- Scripts: {script_str}")
    else:
        parts.append("_No standard dependency manifest found._")

    parts.extend(["", "### Manifest Capability Clues (verify actual usage in code)"])
    if scan.capability_clues:
        for cat, labels in scan.capability_clues.items():
            parts.append(f"- **{cat}**: {', '.join(labels)}")
    else:
        parts.append("_None detected from dependency manifests._")

    parts.extend(["", "## Candidate Entry Points"])
    if scan.entry_points:
        for ep in scan.entry_points[:30]:
            loc = f"{ep['file']}:{ep['line']}" if ep.get("line") else ep["file"]
            parts.append(f"- `{loc}` — {ep['reason']}")
    else:
        parts.append("_No obvious entry point detected; inspect root source files._")

    parts.extend(["", "## Candidate Routes / Endpoints"])
    if scan.routes:
        for r in scan.routes[:40]:
            parts.append(f"- `{r['file']}:{r['line']}` — `{r['snippet']}`")
    else:
        parts.append("_No route patterns matched._")

    parts.extend(["", "## Candidate Data Models / Schemas"])
    if scan.models:
        for mod in scan.models[:30]:
            parts.append(f"- `{mod['file']}:{mod['line']}` — `{mod['snippet']}`")
    else:
        parts.append("_No explicit schema/model definitions matched._")

    parts.extend(["", "## Tests, Docs & Infra"])
    parts.append(f"- **Test files ({len(scan.tests)})**: {', '.join(f'`{t}`' for t in scan.tests[:25]) or '_none found_'}")
    parts.append(f"- **Docs / Infra**: {', '.join(f'`{d}`' for d in scan.docs_and_infra[:25]) or '_none found_'}")

    env = scan.env_hygiene
    parts.extend([
        "",
        "## Environment & Secret Hygiene (contents never read)",
        f"- `.gitignore` present: `{env['has_gitignore']}` (ignores `.env`: `{env['gitignore_ignores_env']}`)",
        f"- Env files present: {', '.join(f'`{f}`' for f in env['env_files_present']) or '_none_'}",
        f"- Secret files skipped: {', '.join(f'`{f}`' for f in env['secret_files_skipped']) or '_none_'}",
    ])
    if env.get("committed_env_warning"):
        parts.append("- **WARNING**: `.env` is present and `.gitignore` does not ignore `.env` — check whether secrets were committed.")

    return "\n".join(parts) + "\n"


def to_json_dict(scan: ScanResult) -> dict[str, Any]:
    """Convert ScanResult into a JSON-serializable dictionary."""
    return {
        "project_name": scan.project_name,
        "source_type": scan.source_type,
        "root_path": scan.root_path,
        "total_files": scan.total_files,
        "total_lines": scan.total_lines,
        "ignored_dirs_seen": scan.ignored_dirs_seen,
        "tree": scan.tree_lines,
        "tree_truncated": scan.tree_truncated,
        "languages": scan.languages,
        "manifests": scan.manifests,
        "capability_clues": scan.capability_clues,
        "entry_points": scan.entry_points,
        "routes": scan.routes,
        "models": scan.models,
        "tests": scan.tests,
        "docs_and_infra": scan.docs_and_infra,
        "env_hygiene": scan.env_hygiene,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for map_project.py."""
    _configure_stdio()
    parser = argparse.ArgumentParser(
        description="Build a structural map of a project folder or .zip archive."
    )
    parser.add_argument("target", nargs="?", default=".", help="Project folder or .zip path (default: .)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--max-depth", type=int, default=4, help="Maximum folder tree depth (default: 4)")
    parser.add_argument("--max-tree-entries", type=int, default=250, help="Maximum entries shown in tree")
    parser.add_argument("--ascii", action="store_true", help="Use ASCII tree connectors")
    parser.add_argument("--out", help="Write output to a file instead of stdout")
    args = parser.parse_args(argv)

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"Error: target not found: {target}", file=sys.stderr)
        return 1

    if target.is_file() and target.suffix.lower() == ".zip":
        with tempfile.TemporaryDirectory(prefix="project_map_") as tmp_dir:
            try:
                extracted_root = safe_extract_zip(target, Path(tmp_dir))
            except (zipfile.BadZipFile, ValueError) as exc:
                print(f"Error reading zip archive: {exc}", file=sys.stderr)
                return 1
            scan = scan_project(
                root=extracted_root,
                source_type="zip",
                display_name=target.stem,
                max_depth=args.max_depth,
                max_tree_entries=args.max_tree_entries,
                ascii_only=args.ascii,
            )
            scan.root_path = str(target)
    elif target.is_dir():
        scan = scan_project(
            root=target,
            source_type="directory",
            display_name=target.name,
            max_depth=args.max_depth,
            max_tree_entries=args.max_tree_entries,
            ascii_only=args.ascii,
        )
    else:
        print(f"Error: target must be a directory or .zip file: {target}", file=sys.stderr)
        return 1

    output = (
        json.dumps(to_json_dict(scan), indent=2) + "\n"
        if args.format == "json"
        else format_markdown(scan)
    )

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
