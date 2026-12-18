import json
from urllib.parse import unquote_plus
from wiki_pipeline import run_pipeline

SOURCE_PREFIX = "source-docs/"


def lambda_handler(event, context):
    print("LLM-Wiki Lambda triggered!")

    relevant_events = []

    for record in event.get("Records", []):
        if record.get("eventSource") != "aws:s3":
            continue

        event_name = record.get("eventName", "")
        bucket = record.get("s3", {}).get("bucket", {}).get("name", "")
        key = unquote_plus(
            record.get("s3", {}).get("object", {}).get("key", "")
        )

        print(f"Event: {event_name}, Bucket: {bucket}, Key: {key}")

        if (
            key.startswith(SOURCE_PREFIX)
            and key.lower().endswith(".md")
            and event_name.startswith(
                ("ObjectCreated:", "ObjectRemoved:")
            )
        ):
            relevant_events.append(key)

    if not relevant_events:
        return {
            "statusCode": 200,
            "body": json.dumps("No relevant Markdown changes.")
        }

    run_pipeline()

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Wiki pipeline completed successfully.",
            "processed_events": len(relevant_events)
        })
    }