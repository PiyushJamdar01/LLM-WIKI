"""Validate source documents and detect new, changed, and deleted files."""
from pathlib import Path
from manifest import calculate_hash


def validate_documents(documents):
    if not isinstance(documents, dict) or not documents:
        raise ValueError("load_source_documents() returned no source documents.")

    for name, content in documents.items():
        if (
            not isinstance(name, str)
            or not name
            or name.startswith("/")
            or "\\" in name
            or ".." in Path(name).parts
        ):
            raise ValueError(f"Invalid source document path: {name!r}")

        if not isinstance(content, str):
            raise ValueError(f"Source document content must be text: {name!r}")


def detect_changes(documents, old_hashes):
    """Return current hashes and the three change categories."""
    new_hashes = {
        filename: calculate_hash(content)
        for filename, content in documents.items()
    }
    changed_sources = [
        name for name, digest in new_hashes.items()
        if name in old_hashes and old_hashes[name] != digest
    ]
    new_sources = [
        name for name in new_hashes if name not in old_hashes
    ]
    deleted_sources = [
        name for name in old_hashes if name not in new_hashes
    ]
    return new_hashes, changed_sources, new_sources, deleted_sources
