"""Coordinate the incremental wiki update workflow."""
from ingestion import load_source_documents

from .config import (
    WIKI_OUTPUT_BUCKET,
    WIKI_FOLDER,
    INDEX_FILE,
    validate_filename,
    synchronize_sources_section,
)
from .change_detector import validate_documents, detect_changes
from .manifest_manager import load_manifest
from .s3_storage import get_s3_client, load_cloud_artifacts, upload_artifacts
from .index_manager import (
    parse_page_dependencies,
    find_affected_pages,
    update_index,
)
from .page_analyzer import load_wiki_rules, decide_page_status, analyze_new_source
from .page_generator import regenerate_wiki_page, create_wiki_page


def run_updater():
    """Run the incremental update, then publish the manifest last."""
    if not WIKI_OUTPUT_BUCKET:
        raise EnvironmentError("Set WIKI_OUTPUT_BUCKET before running the updater.")

    s3 = get_s3_client()
    load_cloud_artifacts(s3)
    old_hashes = load_manifest()["source_hashes"]

    documents = load_source_documents()
    validate_documents(documents)
    new_hashes, changed_sources, new_sources, deleted_sources = detect_changes(
        documents, old_hashes
    )

    if not changed_sources and not new_sources and not deleted_sources:
        print("Wiki is already up to date. No LLM calls needed.")
        return

    print(f"Changed sources: {changed_sources}")
    print(f"New sources: {new_sources}")
    print(f"Deleted sources: {deleted_sources}")

    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            "wiki/index.md is missing from the cloud output. "
            "Run the initial wiki generation workflow first."
        )

    index_content = INDEX_FILE.read_text(encoding="utf-8")
    page_sources = parse_page_dependencies(index_content)
    rules = load_wiki_rules()
    affected_pages = find_affected_pages(
        set(changed_sources) | set(deleted_sources), page_sources
    )

    dependency_updates = {}
    removals = []
    additions = []
    processed_pages = set()

    # 1. Process pages affected by changed/deleted sources.
    for filename in affected_pages:
        old_sources = page_sources[filename]
        remaining_sources = [source for source in old_sources if source in documents]
        page_path = WIKI_FOLDER / validate_filename(filename)

        if not page_path.exists():
            raise FileNotFoundError(
                f"Page referenced by index was not downloaded: {page_path}"
            )

        existing_page = page_path.read_text(encoding="utf-8")
        if not remaining_sources:
            print(f"Removing {filename}: all source dependencies were deleted.")
            removals.append(filename)
            processed_pages.add(filename)
            continue

        decision = decide_page_status(
            filename, existing_page, remaining_sources, documents, rules
        )
        print(
            f"[PAGE DECISION] {filename}: {decision['action']} - "
            f"{decision['reason']}"
        )
        processed_pages.add(filename)

        if decision["action"] == "remove":
            removals.append(filename)
            continue

        if decision["action"] not in {"keep", "keep_and_trim"}:
            raise ValueError(
                f"Unexpected action for {filename}: {decision['action']}"
            )

        updated = regenerate_wiki_page(
            filename, remaining_sources, documents, existing_page, rules
        )
        updated = synchronize_sources_section(updated, remaining_sources)
        page_path.write_text(updated.rstrip() + "\n", encoding="utf-8")
        dependency_updates[filename] = remaining_sources

    # 2. Prepare an index excluding pages already scheduled for removal.
    working_index_content = update_index(
        index_content,
        removals=removals,
        dependency_updates=dependency_updates,
    )
    active_page_sources = {
        filename: sources
        for filename, sources in page_sources.items()
        if filename not in removals
    }
    active_page_sources.update(dependency_updates)

    # 3. Analyze new and changed source files.
    candidate_sources = list(dict.fromkeys(new_sources + changed_sources))
    for source_file in candidate_sources:
        decision = analyze_new_source(
            source_file, documents[source_file], working_index_content, rules
        )
        print(
            f"[NEW SOURCE ANALYSIS] {source_file}: "
            f"action={decision['action']}, "
            f"pages={decision.get('pages', [])}, "
            f"new_pages={decision.get('new_pages', [])}"
        )

        if decision["action"] == "update_existing":
            for filename in decision["pages"]:
                if filename not in active_page_sources:
                    print(f"Skipping removed or inactive page: {filename}")
                    continue
                if filename in processed_pages:
                    print(
                        f"Skipping duplicate regeneration for {filename}; "
                        "it was already processed."
                    )
                    continue

                current_sources = active_page_sources[filename]
                updated_sources = list(dict.fromkeys(current_sources + [source_file]))
                page_path = WIKI_FOLDER / validate_filename(filename)
                if not page_path.exists():
                    raise FileNotFoundError(
                        f"Cannot update missing wiki page: {page_path}"
                    )

                existing_page = page_path.read_text(encoding="utf-8")
                updated = regenerate_wiki_page(
                    filename, updated_sources, documents, existing_page, rules
                )
                updated = synchronize_sources_section(updated, updated_sources)
                page_path.write_text(updated.rstrip() + "\n", encoding="utf-8")

                dependency_updates[filename] = updated_sources
                active_page_sources[filename] = updated_sources
                processed_pages.add(filename)

            # An analysis can update existing pages and propose new pages together.
            for page_info in decision.get("new_pages", []):
                working_index_content = create_wiki_page(
                    page_info, source_file, documents, rules, active_page_sources,
                    removals, additions, working_index_content, update_index,
                )

        elif decision["action"] == "create_pages":
            for page_info in decision["pages"]:
                working_index_content = create_wiki_page(
                    page_info, source_file, documents, rules, active_page_sources,
                    removals, additions, working_index_content, update_index,
                )

        elif decision["action"] == "no_change":
            print(f"No wiki changes needed for {source_file}.")

        else:
            raise ValueError(
                f"Unsupported source-analysis action for {source_file}: {decision!r}"
            )

    # 4. Write the final index and remove obsolete local pages.
    updated_index = update_index(
        index_content,
        additions=additions,
        removals=removals,
        dependency_updates=dependency_updates,
    )
    INDEX_FILE.write_text(updated_index, encoding="utf-8")

    for filename in removals:
        page_path = WIKI_FOLDER / validate_filename(filename)
        if page_path.exists():
            page_path.unlink()

    # 5. Upload pages/index/deletions, then the manifest as completion marker.
    upload_artifacts(s3, new_hashes, removed_pages=removals)
    print("Wiki update completed and published successfully.")
