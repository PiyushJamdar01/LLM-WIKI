
# hashlib calculates a fingerprint of each source document.
import hashlib

# json saves the manifest as a JSON file.
import json

# Path handles file and folder paths.
from pathlib import Path

# Reuse the function that fetches source Markdown files from S3.
from ingestion import load_source_documents


# Store the manifest in the project root folder.
MANIFEST_FILE = Path("wiki_manifest.json")


def calculate_hash(content):
    """
    Calculate a SHA-256 fingerprint for a source document.

    If the document content changes, its hash will almost certainly change.
    """
    # Convert text into bytes, calculate SHA-256, and return the hash as text.
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def create_manifest():
    """
    Create the source-hash manifest.

    The manifest now stores only source filenames and their hashes.
    Wiki-page dependencies remain in wiki/index.md.
    """

    # Fetch the latest source documents from S3.
    documents = load_source_documents()

    # Calculate one hash for every source document.
    source_hashes = {
        filename: calculate_hash(content)
        for filename, content in documents.items()
    }

    # Store only the source hashes; do not duplicate page dependencies.
    manifest = {
        "source_hashes": source_hashes
    }

    # Write the manifest to the project root as readable JSON.
    MANIFEST_FILE.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    # Print a summary to confirm the manifest was created.
    print(f"\nCreated manifest: {MANIFEST_FILE}")
    print(f"Tracked {len(source_hashes)} source document(s).")


# Run this function only when manifest.py is executed directly.
if __name__ == "__main__":
    create_manifest()
