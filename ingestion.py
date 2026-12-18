from s3_fetcher import fetch_markdown_files


def load_source_documents():
    """
    Fetch raw Markdown documents from S3.

    Returns:
        dict:
            {
                "README.md": "...",
                "backend/README.md": "...",
                ...
            }
    """

    documents = fetch_markdown_files()

    if not documents:
        raise ValueError("No Markdown documents found in S3.")

    print(f"Loaded {len(documents)} source document(s).")

    for path, content in documents.items():
        print(f"- {path}: {len(content)} characters")

    return documents


if __name__ == "__main__":
    documents = load_source_documents()