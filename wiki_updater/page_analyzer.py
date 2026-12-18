
"""Ask the LLM to decide page status and analyze changed source documents."""

from .llm_helpers import call_llm, parse_llm_json
from .index_manager import parse_page_dependencies
from .config import RULES_FILE, validate_filename


def load_wiki_rules():
    if RULES_FILE.exists():
        return RULES_FILE.read_text(encoding="utf-8")
    return "Write accurate, clear Markdown. Do not invent details."


def decide_page_status(filename, existing_page, source_files, documents, rules):
    current_sources = [
        source for source in source_files if source in documents
    ]

    source_context = "\n\n".join(
        f"===== SOURCE: {source} =====\n{documents[source]}"
        for source in current_sources
    )

    prompt = f"""
Evaluate whether this wiki page should be kept unchanged, kept and trimmed, or removed.

PAGE FILENAME:
{filename}

EXISTING WIKI PAGE:
{existing_page}

ALL REMAINING SOURCE DOCUMENTS:
{source_context or "(No source documents remain.)"}

PROJECT WIKI RULES:
{rules}

Choose "keep" only if meaningful claims remain supported.
Choose "keep_and_trim" if the core topic remains supported but some claims need correction/removal.
Choose "remove" only if the core topic is not meaningfully supported by any remaining source.
If no source documents remain, choose "remove".
Return exactly one JSON object with "action" and a concise "reason".
"""

    raw = call_llm(
        "You maintain a factual software-project wiki. Distinguish unsupported sections from unsupported pages.",
        prompt,
        operation="decide-page-status",
        metadata={
            "wiki_page": filename,
            "operation_type": "existing-page-decision",
            "source_files": current_sources,
        },
    )

    decision = parse_llm_json(raw, f"page status for {filename}")

    if decision.get("action") not in {"keep", "keep_and_trim", "remove"}:
        raise ValueError(
            f"Unsupported page status decision for {filename}: {decision!r}"
        )

    reason = str(decision.get("reason", "")).strip()

    if not reason:
        raise ValueError(f"The LLM did not provide a reason for {filename}.")

    return {
        "action": decision["action"],
        "reason": reason,
    }


def analyze_new_source(source_file, source_content, index_content, rules):
    prompt = f"""
Review this source file and determine how it should update the current project wiki.

SOURCE PATH:
{source_file}

SOURCE CONTENT:
{source_content}

CURRENT WIKI INDEX:
{index_content or "(The wiki currently has no pages.)"}

WIKI RULES:
{rules}

Identify all meaningful, independently useful topics. Update exact existing pages
only when the source adds meaningful information. Propose new pages for distinct
topics not adequately covered. Avoid duplicates and trivial pages. Do not invent facts.
Return valid JSON only.

For existing pages and optional new pages:
{{"action":"update_existing","pages":["existing-page.md"],"new_pages":[{{"filename":"topic.md","title":"Topic","description":"Description"}}]}}

For new pages only:
{{"action":"create_pages","pages":[{{"filename":"topic.md","title":"Topic","description":"Description"}}]}}

For no changes:
{{"action":"no_change","pages":[],"new_pages":[]}}
"""

    raw = call_llm(
        "You plan incremental wiki changes. Return valid JSON only.",
        prompt,
        operation="analyze-new-source",
        metadata={
            "source_file": source_file,
            "operation_type": "source-analysis",
        },
    )

    decision = parse_llm_json(raw, f"source analysis for {source_file}")

    action = decision.get("action")
    valid_pages = set(parse_page_dependencies(index_content))

    def validate_new_pages(items):
        if not isinstance(items, list):
            raise ValueError(f"Invalid page list for {source_file}.")

        validated = []
        seen_filenames = set()

        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each new page must be a JSON object.")

            filename = validate_filename(item.get("filename", ""))
            title = str(item.get("title", "")).strip()
            description = str(item.get("description", "")).strip()

            if not title or not description:
                raise ValueError(
                    f"The LLM omitted title or description for {filename}."
                )

            if filename not in seen_filenames:
                validated.append({
                    "filename": filename,
                    "title": title,
                    "description": description,
                })
                seen_filenames.add(filename)

        return validated

    if action == "update_existing":
        pages = decision.get("pages", [])

        if (
            not isinstance(pages, list)
            or not pages
            or any(
                not isinstance(page, str) or page not in valid_pages
                for page in pages
            )
        ):
            raise ValueError(
                f"The LLM selected an unknown wiki page for {source_file}."
            )

        return {
            "action": action,
            "pages": list(dict.fromkeys(pages)),
            "new_pages": validate_new_pages(
                decision.get("new_pages", [])
            ),
        }

    if action == "create_pages":
        pages = validate_new_pages(decision.get("pages", []))

        if not pages:
            raise ValueError(f"The LLM returned no pages for {source_file}.")

        return {
            "action": action,
            "pages": pages,
        }

    if action == "no_change":
        return {
            "action": action,
            "pages": [],
            "new_pages": [],
        }

    raise ValueError(
        f"Unsupported LLM action for {source_file}: {decision!r}"
    )
