"""Parse page dependencies and update the wiki index."""
import re
from .config import (
    PAGE_LINK_RE,
    SOURCE_LINE_RE,
    BACKTICK_RE,
    validate_filename,
)


def parse_page_dependencies(index_content):
    """Map each indexed wiki page filename to its source filenames."""
    page_sources = {}
    current_filename = None

    for line in index_content.splitlines():
        link_match = PAGE_LINK_RE.search(line)
        if link_match:
            target = link_match.group(2).strip()
            if "/" in target or "\\" in target or target.startswith("."):
                raise ValueError(f"Unsafe page path in wiki/index.md: {target!r}")
            current_filename = validate_filename(target)
            continue

        source_match = SOURCE_LINE_RE.search(line)
        if current_filename and source_match:
            page_sources[current_filename] = BACKTICK_RE.findall(
                source_match.group(1)
            )
            current_filename = None

    return page_sources


def find_affected_pages(changed_sources, page_sources):
    changed = set(changed_sources)
    return [
        filename
        for filename, sources in page_sources.items()
        if changed.intersection(sources)
    ]


def update_index(index_content, additions=None, removals=None, dependency_updates=None):
    """Remove pages, update source dependencies, and append new entries."""
    additions = additions or []
    removals = set(removals or [])
    dependency_updates = dependency_updates or {}

    sections = re.split(r"(?m)(?=^## )", index_content)
    kept_sections = []
    for section in sections:
        match = PAGE_LINK_RE.search(section)
        target = match.group(2).strip() if match else None
        if target and target in removals:
            continue
        kept_sections.append(section)

    index_content = "\n".join(
        section.strip("\n") for section in kept_sections if section.strip()
    ).rstrip()
    if index_content:
        index_content += "\n"

    sections = re.split(r"(?m)(?=^## )", index_content)
    updated_sections = []
    for section in sections:
        match = PAGE_LINK_RE.search(section)
        target = match.group(2).strip() if match else None

        if target in dependency_updates:
            replacement = "- **Source files:** " + ", ".join(
                f"`{source}`" for source in dependency_updates[target]
            )
            lines = section.splitlines()
            for i, line in enumerate(lines):
                if SOURCE_LINE_RE.search(line):
                    lines[i] = replacement
                    break
            else:
                lines.append(replacement)
            section = "\n".join(lines)

        updated_sections.append(section)

    index_content = "\n".join(
        section.strip("\n") for section in updated_sections if section.strip()
    ).rstrip()

    for item in additions:
        if index_content:
            index_content += "\n"
        index_content += (
            f"\n## {item['title']}\n\n"
            f"- **File:** [{item['filename']}]({item['filename']})\n"
            f"- **Description:** {item['description']}\n"
            f"- **Source files:** `{item['source_file']}`\n"
        )

    return index_content.rstrip() + "\n" if index_content else ""
