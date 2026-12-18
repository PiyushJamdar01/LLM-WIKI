
"""Choose initial wiki generation or incremental update."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

PROJECT_DIR = Path(__file__).resolve().parent

AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
WIKI_OUTPUT_BUCKET = os.getenv("WIKI_OUTPUT_BUCKET")
WIKI_OUTPUT_PREFIX = os.getenv(
    "WIKI_OUTPUT_PREFIX", "generated-wiki"
).strip("/")

# Use a writable working directory in Lambda.
if os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
    WORK_DIR = Path("/tmp/llm_wiki")
else:
    WORK_DIR = PROJECT_DIR

RULES_SOURCE = PROJECT_DIR / "WIKI_RULES.md"
RULES_DESTINATION = WORK_DIR / "WIKI_RULES.md"

if not WIKI_OUTPUT_BUCKET:
    raise ValueError(
        "WIKI_OUTPUT_BUCKET must be configured."
    )

s3 = boto3.client("s3", region_name=AWS_REGION)


def s3_object_exists(key):
    """Return True if the S3 object exists; False if it is missing."""
    try:
        s3.head_object(
            Bucket=WIKI_OUTPUT_BUCKET,
            Key=key,
        )
        return True

    except ClientError as exc:
        error = exc.response.get("Error", {}).get("Code", "")
        status = exc.response.get("ResponseMetadata", {}).get(
            "HTTPStatusCode"
        )

        if error in {"404", "NoSuchKey", "NotFound"} or status == 404:
            return False

        # Do not treat permission or configuration errors as missing files.
        raise


def prepare_working_directory():
    """Prepare writable files required by the pipeline."""
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    if not RULES_SOURCE.is_file():
        raise FileNotFoundError(
            f"WIKI_RULES.md was not found at {RULES_SOURCE}"
        )

    # Copy the rules into the writable working directory.
    shutil.copy2(RULES_SOURCE, RULES_DESTINATION)

    print(f"Project directory: {PROJECT_DIR}")
    print(f"Pipeline working directory: {WORK_DIR}")


def run_command(command):
    """Run a project command while keeping project modules importable."""
    print(f"\nRunning: {' '.join(str(part) for part in command)}")

    env = os.environ.copy()

    # Python modules remain in the deployed project directory.
    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        str(PROJECT_DIR)
        + (os.pathsep + existing_pythonpath if existing_pythonpath else "")
    )

    subprocess.run(
        command,
        check=True,
        cwd=str(WORK_DIR),
        env=env,
    )


def run_pipeline():
    """Generate the wiki initially or update it incrementally."""
    prepare_working_directory()

    index_key = f"{WIKI_OUTPUT_PREFIX}/wiki/index.md"
    manifest_key = f"{WIKI_OUTPUT_PREFIX}/wiki_manifest.json"

    print("Checking the existing wiki in S3...")

    index_exists = s3_object_exists(index_key)
    manifest_exists = s3_object_exists(manifest_key)

    if index_exists and manifest_exists:
        print("Existing wiki found. Running incremental updater.")

        run_command([
            sys.executable,
            "-m",
            "wiki_updater",
        ])

    elif not index_exists and not manifest_exists:
        print("No existing wiki found. Running initial generation.")

        run_command([
            sys.executable,
            str(PROJECT_DIR / "wiki_generator.py"),
        ])

        # Verify that initial generation published both artifacts.
        if not s3_object_exists(index_key):
            raise RuntimeError(
                "Initial generation finished, but the wiki index "
                "was not found in S3."
            )

        if not s3_object_exists(manifest_key):
            raise RuntimeError(
                "Initial generation finished, but the wiki manifest "
                "was not found in S3."
            )

        print("Initial wiki generation verified successfully.")

    else:
        raise RuntimeError(
            "S3 contains only part of the wiki state: the index and "
            "manifest do not both exist. Inspect generated-wiki/ before "
            "running the pipeline again."
        )

    print("\nWiki pipeline completed successfully.")


if __name__ == "__main__":
    run_pipeline()
