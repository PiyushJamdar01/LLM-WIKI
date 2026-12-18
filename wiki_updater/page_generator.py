
"""Generate new wiki pages and regenerate existing pages."""

from .llm_helpers import call_llm
from .config import (
    WIKI_FOLDER,
    synchronize_sources_section,
    validate_filename,
)


def regenerate_wiki_page(
    filename,
    source_files,
    documents,
    existing_page,
    rules,
):
    """Regenerate an existing wiki page and track token usage."""

    current_sources = [
        source for source in source_files if source in documents
    ]

    source_context = "\n\n".join(
        f"===== SOURCE: {source} =====\n{documents[source]}"
        for source in current_sources
    )

    prompt = f"""
Update this existing project wiki page using ONLY the latest source documents.

PAGE FILENAME:
{filename}

CURRENT PAGE:
{existing_page}

LATEST AVAILABLE SOURCE DOCUMENTS:
{source_context or "(No current source documents remain.)"}

EXACT CURRENT SOURCE FILE LIST:
{", ".join(current_sources)}

PROJECT WIKI RULES:
{rules}

Preserve supported sections. Remove or rewrite unsupported claims. Keep the page
if its main topic remains supported. Replace the Sources section with exactly the
current source filenames. Do not invent details. Return only Markdown, without fences.
"""

    return call_llm(
        "You maintain a factual software-project wiki. Follow the supplied sources and rules.",
        prompt,
        operation="regenerate-wiki-page",
        metadata={
            "wiki_page": filename,
            "operation_type": "page-regeneration",
            "source_files": current_sources,
        },
    )


def generate_new_wiki_page(
    filename,
    source_file,
    source_content,
    rules,
):
    """Generate a new wiki page and track token usage."""

    prompt = f"""
Create a new project wiki page.

PAGE FILENAME:
{filename}

SOURCE FILE:
{source_file}

SOURCE CONTENT:
{source_content}

WIKI RULES:
{rules}

Explain the topic and workflow supported by the source. Do not invent implementation
details or claim undocumented services/deployments exist. Return only Markdown without fences.
"""

    return call_llm(
        "You write accurate technical documentation based only on supplied evidence.",
        prompt,
        operation="generate-new-wiki-page",
        metadata={
            "wiki_page": filename,
            "source_file": source_file,
            "operation_type": "new-page-generation",
        },
    )


def create_wiki_page(
    page_info,
    source_file,
    documents,
    rules,
    active_page_sources,
    removals,
    additions,
    working_index_content,
    update_index,
):
    """Create a page once and add its metadata to the working index."""

    filename = validate_filename(page_info["filename"])

    if filename in active_page_sources or filename in removals:
        print(f"Skipping active or removed page suggestion: {filename}")
        return working_index_content

    if any(item["filename"] == filename for item in additions):
        print(f"Skipping duplicate page suggestion: {filename}")
        return working_index_content

    page_path = WIKI_FOLDER / filename

    if page_path.exists():
        print(f"Skipping creation because page already exists: {filename}")
        return working_index_content

    content = generate_new_wiki_page(
        filename,
        source_file,
        documents[source_file],
        rules,
    )

    content = synchronize_sources_section(content, [source_file])

    page_path.write_text(
        content.rstrip() + "\n",
        encoding="utf-8",
    )

    addition = {
        "filename": filename,
        "title": page_info["title"],
        "description": page_info["description"],
        "source_file": source_file,
    }

    additions.append(addition)
    active_page_sources[filename] = [source_file]

    return update_index(
        working_index_content,
        additions=[addition],
    )
