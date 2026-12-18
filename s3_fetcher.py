
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

# Read AWS settings from the .env file.
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
S3_BUCKET = os.getenv("S3_BUCKET")
SOURCE_PREFIX = "source-docs/"


def fetch_markdown_files():
    """Fetch only source Markdown files from the source-docs S3 prefix."""

    # Make sure the required AWS configuration exists.
    if not S3_BUCKET:
        raise ValueError("S3_BUCKET must be configured in .env")

    # Create an S3 client using the configured AWS region.
    # boto3 obtains credentials from its supported credential providers.
    s3 = boto3.client("s3", region_name=AWS_REGION)
   
    # Store only source Markdown documents in this dictionary.
    documents = {}
    
    # Use a paginator so buckets with many objects are handled correctly.
    paginator = s3.get_paginator("list_objects_v2")

    for page in paginator.paginate(
        Bucket=S3_BUCKET,
        Prefix=SOURCE_PREFIX,
    ):
        for item in page.get("Contents", []):
            # Get the full object key from S3.
            key = item["Key"]

            # Ignore objects that are not Markdown files.
            if not key.lower().endswith(".md"):
                continue
            
            # Download the source Markdown file.
            response = s3.get_object(
                Bucket=S3_BUCKET,
                Key=key)
            
            # Convert the file's bytes into readable text.
            content = response["Body"].read().decode("utf-8")

            # Keep paths compatible with the wiki index and manifest.
            relative_path = key[len(SOURCE_PREFIX):]
            documents[relative_path] = content

    # Check whether any Markdown files were fetched.
    if not documents:
        raise FileNotFoundError(
            f"No Markdown files found in s3://{S3_BUCKET}/{SOURCE_PREFIX}"
        )

    return documents
    


if __name__ == "__main__":
    documents = fetch_markdown_files()
    print(f"Fetched {len(documents)} Markdown file(s) from S3.")

    for path, content in documents.items():
        print(f"{path}: {len(content)} characters")

