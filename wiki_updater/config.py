"""Shared configuration, patterns, and small Markdown helpers."""
import os
from pathlib import Path
import re

# Lambda's deployed directory is read-only.
# Use /tmp for generated/temporary files when running in Lambda.
if os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
    WORK_DIR = Path("/tmp/llm_wiki")
else:
    WORK_DIR = Path(".")

WIKI_FOLDER = WORK_DIR / "wiki"
INDEX_FILE = WIKI_FOLDER / "index.md"
MANIFEST_FILE = WORK_DIR / "wiki_manifest.json"
RULES_FILE = WORK_DIR / "WIKI_RULES.md"

AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
WIKI_OUTPUT_BUCKET = os.getenv("WIKI_OUTPUT_BUCKET", "")
WIKI_OUTPUT_PREFIX = os.getenv("WIKI_OUTPUT_PREFIX", "generated-wiki").strip("/")

PAGE_LINK_RE = re.compile(r"\[([^\]]+\.md)\]\(([^)]+)\)")
SOURCE_LINE_RE = re.compile(r"\*\*Source files:\*\*(.*)")
BACKTICK_RE = re.compile(r"`([^`]+)`")
SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.md$")


def validate_filename(filename):
    """Reject unsafe or unexpected model-generated page filenames."""
    if not isinstance(filename, str):
        raise ValueError("Wiki filename must be a string.")
    filename = filename.strip()
    if not SAFE_FILENAME_RE.fullmatch(filename):
        raise ValueError(f"Unsafe or invalid wiki filename: {filename!r}")
    if filename.lower() == "index.md":
        raise ValueError("index.md is reserved for the wiki index.")
    return filename


def synchronize_sources_section(page_content, source_files):
    """Replace the Sources section with the authoritative source list."""
    lines = page_content.rstrip().splitlines()
    source_heading = None

    for i, line in enumerate(lines):
        if re.match(r"^#{1,6}\s+Sources\s*$", line.strip(), re.IGNORECASE):
            source_heading = i
            break

    if source_heading is not None:
        end = source_heading + 1
        while end < len(lines) and not re.match(r"^#{1,6}\s+", lines[end]):
            end += 1
        del lines[source_heading:end]

    while lines and not lines[-1].strip():
        lines.pop()

    lines.extend(["", "## Sources"])
    lines.extend(f"- `{source}`" for source in source_files)
    return "\n".join(lines).rstrip() + "\n"
