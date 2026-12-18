"""Read and write the source-hash manifest."""
import json
from .config import MANIFEST_FILE


def load_manifest():  # it load the manifest from the s3 bucket
    """Load the last successful source-hash baseline."""
    if not MANIFEST_FILE.exists():
        raise FileNotFoundError(
            "No cloud wiki manifest exists. Run the initial wiki generation "
            "workflow first and upload wiki/index.md, generated pages, and "
            "wiki_manifest.json."
        )

    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):   # the manifest should be json object
        raise ValueError("wiki_manifest.json must contain a JSON object.")

    hashes = manifest.get("source_hashes")
    if not isinstance(hashes, dict):   # the source must contain hash 
        raise ValueError("wiki_manifest.json must contain a source_hashes object.")

    for filename, digest in hashes.items():
        if not isinstance(filename, str) or not isinstance(digest, str):  # both file name and hash should be in the string 
            raise ValueError(
                "Every source_hashes entry must have a string filename and hash."
            )
    return manifest


def save_manifest(source_hashes): # This creates or overwrites the local wiki_manifest.json
    """Write the new source-hash baseline locally."""
    MANIFEST_FILE.write_text(
        json.dumps({"source_hashes": source_hashes}, indent=2),
        encoding="utf-8",
    )
