import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
WIKI_OUTPUT_BUCKET = os.getenv("WIKI_OUTPUT_BUCKET")
WIKI_OUTPUT_PREFIX = os.getenv("WIKI_OUTPUT_PREFIX", "generated-wiki").strip("/")

MANIFEST_FILE = "wiki_manifest.json"
MANIFEST_KEY = f"{WIKI_OUTPUT_PREFIX}/wiki_manifest.json"

if not WIKI_OUTPUT_BUCKET:
    raise ValueError("WIKI_OUTPUT_BUCKET is missing from .env")

if not os.path.exists(MANIFEST_FILE):
    raise FileNotFoundError(f"{MANIFEST_FILE} was not found")

s3 = boto3.client("s3", region_name=AWS_REGION)

# Upload the corrected source-only manifest to the updater's expected location.
s3.upload_file(
    MANIFEST_FILE,
    WIKI_OUTPUT_BUCKET,
    MANIFEST_KEY,
    ExtraArgs={"ContentType": "application/json"},
)

print("Manifest uploaded successfully.")
print(f"Bucket: {WIKI_OUTPUT_BUCKET}")
print(f"Key: {MANIFEST_KEY}")
