"""Download existing wiki artifacts and publish updated artifacts to S3."""
import boto3
from botocore.exceptions import ClientError

from .config import (
    AWS_REGION,
    WIKI_OUTPUT_BUCKET,
    WIKI_OUTPUT_PREFIX,
    WIKI_FOLDER,
    INDEX_FILE,
    MANIFEST_FILE,
    validate_filename,
)
from .index_manager import parse_page_dependencies
from .manifest_manager import save_manifest


def get_s3_client():
    return boto3.client("s3", region_name=AWS_REGION)


def is_missing_s3_object(exc):
    code = exc.response.get("Error", {}).get("Code", "")
    status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
    return code in {"404", "NoSuchKey", "NotFound"} or status == 404


def load_cloud_artifacts(s3):
    """Download the previous manifest, index, and pages referenced by it."""
    WIKI_FOLDER.mkdir(parents=True, exist_ok=True)

    for path in (MANIFEST_FILE, INDEX_FILE):
        if path.exists():
            path.unlink()

    downloads = [
        (f"{WIKI_OUTPUT_PREFIX}/wiki_manifest.json", MANIFEST_FILE),
        (f"{WIKI_OUTPUT_PREFIX}/wiki/index.md", INDEX_FILE),
    ]
    for key, path in downloads:
        try:
            s3.download_file(WIKI_OUTPUT_BUCKET, key, str(path))
        except ClientError as exc:
            if not is_missing_s3_object(exc):
                raise

    if INDEX_FILE.exists():
        page_sources = parse_page_dependencies(
            INDEX_FILE.read_text(encoding="utf-8")
        )
        for filename in page_sources:
            page_path = WIKI_FOLDER / validate_filename(filename)
            s3.download_file(
                WIKI_OUTPUT_BUCKET,
                f"{WIKI_OUTPUT_PREFIX}/wiki/{filename}",
                str(page_path),
            )

        referenced_pages = set(page_sources)
        for page_path in WIKI_FOLDER.glob("*.md"):
            if (
                page_path.name != INDEX_FILE.name
                and page_path.name not in referenced_pages
            ):
                page_path.unlink()


def upload_artifacts(s3, source_hashes, removed_pages=None):
    """Upload pages and index, delete removed pages, then upload manifest last."""
    removed_pages = list(dict.fromkeys(removed_pages or []))

    if not INDEX_FILE.exists():
        raise FileNotFoundError("Cannot publish: wiki/index.md is missing.")

    page_sources = parse_page_dependencies(
        INDEX_FILE.read_text(encoding="utf-8")
    )

    for filename in page_sources:
        page_path = WIKI_FOLDER / validate_filename(filename)
        if not page_path.exists():
            raise FileNotFoundError(
                f"Index references missing page: {page_path}"
            )
        s3.upload_file(
            str(page_path),
            WIKI_OUTPUT_BUCKET,
            f"{WIKI_OUTPUT_PREFIX}/wiki/{filename}",
            ExtraArgs={"ContentType": "text/markdown; charset=utf-8"},
        )

    s3.upload_file(
        str(INDEX_FILE),
        WIKI_OUTPUT_BUCKET,
        f"{WIKI_OUTPUT_PREFIX}/wiki/index.md",
        ExtraArgs={"ContentType": "text/markdown; charset=utf-8"},
    )

    for filename in removed_pages:
        s3.delete_object(
            Bucket=WIKI_OUTPUT_BUCKET,
            Key=f"{WIKI_OUTPUT_PREFIX}/wiki/{filename}",
        )

    # The manifest is the completion marker, so it must be published last.
    save_manifest(source_hashes)
    s3.upload_file(
        str(MANIFEST_FILE),
        WIKI_OUTPUT_BUCKET,
        f"{WIKI_OUTPUT_PREFIX}/wiki_manifest.json",
        ExtraArgs={"ContentType": "application/json"},
    )
