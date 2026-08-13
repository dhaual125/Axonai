"""Rename AxonAI -> AxonAI across the whole project (source files only)."""
import os
import re
from pathlib import Path

ROOT = Path(__file__).parent

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".next-axonai", ".next", ".venv", "venv"}
EXTENSIONS = {
    ".py", ".toml", ".md", ".txt", ".yaml", ".yml", ".json",
    ".ts", ".tsx", ".js", ".mjs", ".bat", ".env", ".cfg", ".cff",
    ".ini", ".dockerignore", ".gitignore", ".gitattributes",
}

REPLACEMENTS = [
    # exact case variants — order matters (longer first)
    ("AXONAI_DOCKER_BACKEND_PORT",  "AXONAI_DOCKER_BACKEND_PORT"),
    ("AXONAI_DOCKER_FRONTEND_PORT", "AXONAI_DOCKER_FRONTEND_PORT"),
    ("AXONAI_DOCKER_POCKETBASE_PORT", "AXONAI_DOCKER_POCKETBASE_PORT"),
    ("AXONAI_SANDBOX_RUNNER_URL",   "AXONAI_SANDBOX_RUNNER_URL"),
    ("AXONAI_SANDBOX_ALLOW_SUBPROCESS", "AXONAI_SANDBOX_ALLOW_SUBPROCESS"),
    ("AXONAI_API_BASE_URL",         "AXONAI_API_BASE_URL"),
    ("AXONAI_HOME",                 "AXONAI_HOME"),
    ("axonai_cli",                  "axonai_cli"),
    ("axonai_web",                  "axonai_web"),
    ("axonai-cli",                  "axonai-cli"),
    ("axonai-web",                  "axonai-web"),
    ("axonai-data",                 "axonai-data"),
    ("axonai.info",                 "axonai.info"),
    ("AxonAI CLI",                  "AxonAI CLI"),
    ("AxonAI API",                  "AxonAI API"),
    ("AxonAI App",                  "AxonAI App"),
    ("AxonAIApp",                   "AxonAIApp"),
    ("axonai",                      "axonai"),
    ("AxonAI",                      "AxonAI"),
    ("AXONAI",                      "AXONAI"),
]

def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)

def process_file(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return False
    new_text = text
    for old, new in REPLACEMENTS:
        new_text = new_text.replace(old, new)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        print(f"  updated: {path.relative_to(ROOT)}")
        return True
    return False

count = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    p = Path(dirpath)
    if should_skip(p):
        dirnames.clear()
        continue
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for fname in filenames:
        fpath = p / fname
        if fpath.suffix in EXTENSIONS or fpath.name in {
            ".env.example", ".gitignore", ".dockerignore",
            ".gitattributes", "Dockerfile", "Dockerfile.runner",
            "MANIFEST.in",
        }:
            if process_file(fpath):
                count += 1

print(f"\nDone. {count} files updated.")
