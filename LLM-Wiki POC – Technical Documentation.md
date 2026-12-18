# LLM-Wiki POC

An AWS-deployed proof of concept that automatically converts Markdown documentation from a GitHub repository into a structured, AI-generated wiki. The generated wiki is stored in Amazon S3 and can be queried through a Streamlit chatbot deployed on Amazon ECS Fargate.

The project demonstrates an automated documentation pipeline, change detection, incremental wiki updates, cloud storage, and LLM-powered question answering.

---

## Features

- **Automated Documentation Sync:** GitHub Actions detects relevant repository changes and synchronizes Markdown files to Amazon S3.
- **Markdown-Only Ingestion:** Only tracked `.md` and `.MD` files are staged for upload; other project files are excluded from the documentation pipeline.
- **Event-Driven Processing:** Amazon S3 object creation and deletion events trigger an AWS Lambda function.
- **Automatic Wiki Generation:** The pipeline generates structured wiki pages and an index from source documentation.
- **Incremental Updates:** SHA-256 hashes identify new, changed, and deleted source documents.
- **Dependency-Based Updates:** Python tracks which source documents contribute to each wiki page and identifies potentially affected pages.
- **LLM-Powered Analysis:** The LLM helps analyze source documents, decide how existing wiki pages should change, and generate or regenerate content.
- **Cloud-Based Wiki Storage:** Amazon S3 stores source Markdown files, generated wiki pages, the index, and the manifest.
- **AI Wiki Chatbot:** A Streamlit application answers questions using the generated documentation.
- **AWS Deployment:** The chatbot runs on Amazon ECS with AWS Fargate, while the wiki generation pipeline runs in AWS Lambda.
- **Change-Aware Processing:** If no source documents have changed, the updater can skip unnecessary LLM processing.
- **Manifest Tracking:** A JSON manifest records source-document hashes for future comparisons.

---

## Architecture

The POC uses separate AWS services for documentation ingestion, wiki generation, storage, and question answering.

```text
GitHub Repository
       |
       | Markdown file changes
       v
GitHub Actions Workflow
       |
       | Sync Markdown files
       v
Amazon S3
source-docs/
       |
       | Object created or deleted
       v
AWS Lambda
llm-wiki-s3-trigger
       |
       | Run wiki pipeline
       v
Source Ingestion & Change Detection
       |
       | Compare SHA-256 hashes
       | Read existing index and manifest
       v
LLM-Based Wiki Processing
       |
       | Generate/update/remove pages
       v
Amazon S3
generated-wiki/
       |
       | Read generated documentation
       v
Amazon ECS Fargate
Streamlit Wiki Chatbot
       |
       v
User asks questions
```


## Architecture

![LLM-Wiki AWS Architecture](md_assets/architecture.png)

---

## Technology Stack

| Component | Technology |
|---|---|
| Source repository | GitHub |
| CI/CD automation | GitHub Actions |
| Cloud object storage | Amazon S3 |
| Event-driven processing | AWS Lambda |
| Container deployment | Amazon ECS |
| Container runtime | AWS Fargate |
| Container registry | Amazon ECR |
| Chatbot interface | Streamlit |
| Backend language | Python |
| LLM integration | Ollama API |
| Change detection | SHA-256 hashing |
| Documentation format | Markdown |
| Metadata tracking | JSON manifest |
| AWS SDK | Boto3 |

---

## AWS Deployment Overview

The POC uses AWS services to automate wiki generation and host the chatbot.

| AWS resource | Purpose |
|---|---|
| S3 bucket: `svastha-ai-wiki-docs-piyush` | Stores source Markdown files and generated wiki artifacts |
| S3 prefix: `source-docs/` | Contains Markdown files synchronized from GitHub |
| S3 prefix: `generated-wiki/` | Contains generated wiki pages, index, and manifest |
| Lambda: `llm-wiki-s3-trigger` | Starts the wiki pipeline when relevant S3 objects change |
| ECS cluster: `llm-wiki-chatbot-cluster` | Hosts the chatbot service |
| ECS service: `llm-wiki-chatbot-service` | Maintains the running chatbot tasks |
| ECS task definition: `llm-wiki-chatbot-task` | Defines the chatbot container and runtime configuration |
| ECR repository: `llm-wiki-chatbot` | Stores the chatbot container image |

**AWS Region:** `ap-southeast-2` (Asia Pacific — Sydney)

The deployment uses Amazon ECS with AWS Fargate, so the chatbot runs in a managed container environment without requiring you to manage the underlying server.

---

## Repository Structure


```text

llm-wiki-poc/
│
├── .github/
│   └── workflows/
│       └── sync-markdown.yml       # Syncs Markdown files to S3
│
├── wiki/
│   ├── index.md                    # Generated wiki index (if tracked)
│   └── ...                         # Generated wiki pages (if tracked)
│
├── wiki_updater/
│   ├── __init__.py
│   ├── __main__.py
│   ├── change_detector.py
│   ├── config.py
│   ├── index_manager.py
│   ├── llm_helpers.py
│   ├── manifest_manager.py
│   ├── page_analyzer.py
│   ├── page_generated.py           # Verify actual filename
│   ├── s3_storage.py
│   └── updater.py
│
├── ingestion.py
├── manifest.py
├── wiki_pipeline.py
├── app.py                          # Streamlit chatbot
├── Dockerfile                      # ECS container image
├── requirements.txt
├── .env.example
└── README.md
```


---
## Key Components

## Key Components

| File or Directory | Responsibility |
|---|---|
| `.github/workflows/sync-markdown.yml` | Synchronizes Markdown files from GitHub to Amazon S3. |
| `wiki/` | Holds wiki pages and the index in the local working directory during processing. |
| `wiki_updater/` | Python package responsible for updating existing wiki pages and managing generated wiki artifacts. |
| `wiki_updater/__main__.py` | Provides the package entry point for running the updater with `python -m wiki_updater`. |
| `wiki_updater/change_detector.py` | Detects new, modified, and deleted source documents using content hashes. |
| `wiki_updater/config.py` | Defines configuration, file paths, and validation utilities. |
| `wiki_updater/index_manager.py` | Parses wiki dependencies and manages index-related operations. |
| `wiki_updater/llm_helpers.py` | Contains shared LLM-related helper functions. |
| `wiki_updater/manifest_manager.py` | Loads and saves the source-document manifest. |
| `wiki_updater/page_analyzer.py` | Uses the LLM to analyze source documents and decide how wiki pages should change. |
| `wiki_updater/page_generated.py` | Handles wiki page generation. |
| `wiki_updater/s3_storage.py` | Downloads existing wiki artifacts from S3 and uploads updated artifacts. |
| `wiki_updater/updater.py` | Coordinates change detection, page updates, and publishing. |
| `ingestion.py` | Loads source Markdown documents for processing. |
| `manifest.py` | Creates a manifest containing source-document hashes. |
| `wiki_pipeline.py` | Coordinates the initial generation and subsequent wiki update workflows. |
| `app.py` | Runs the Streamlit chatbot interface. |
| `Dockerfile` | Defines the container image used to deploy the chatbot. |
| `requirements.txt` | Lists Python dependencies. |
| `.env.example` | Documents the required environment variables without exposing real credentials. |
| `README.md` | Documents the project architecture, deployment, and usage. |

## AWS Lambda deployment package Structure

```text
lambda-deployment.zip
│
├── lambda_function.py              # S3 event handler
├── wiki_pipeline.py                 # Pipeline entry point
├── ingestion.py                     # Loads source Markdown files
├── manifest.py                      # Creates source-document manifest
├── upload_manifest.py               # Uploads manifest to S3
├── s3_fetcher.py                    # Fetches files from S3
├── llm.py                            # LLM integration and operations
│
├── wiki_updater/
│   ├── __init__.py
│   ├── __main__.py
│   ├── change_detector.py
│   ├── config.py
│   ├── index_manager.py
│   ├── llm_helpers.py
│   ├── manifest_manager.py
│   ├── page_analyzer.py
│   ├── page_generated.py
│   ├── s3_storage.py
│   └── updater.py
│
└── dependencies...                  # Bundled dependencies, if needed
```

## Workflow

### 1. Markdown Documentation Changes

Developers update Markdown documentation in the GitHub repository.

The GitHub Actions workflow runs on pushes to the configured `master` branch when Markdown files or the workflow configuration change.

### 2. Synchronization to Amazon S3

The workflow stages Git-tracked Markdown files and uploads them to the `source-docs/` prefix of the configured S3 bucket.

Other project files, such as Python source code, JavaScript, and application assets, are not included in the documentation upload.

The workflow uses `aws s3 sync` with `--delete`, so Markdown files removed from the repository are also removed from the synchronized S3 prefix when they are no longer present in the staged set.

### 3. S3 Event Triggers AWS Lambda

Amazon S3 sends object creation and deletion events for objects under `source-docs/` to the `llm-wiki-s3-trigger` Lambda function.

The Lambda handler filters the events for Markdown file keys and starts the wiki pipeline.

Generated wiki files are stored under a separate prefix, `generated-wiki/`, preventing their uploads from triggering the source-document pipeline.

### 4. Load Existing Wiki Artifacts

The pipeline loads the existing manifest and wiki index from S3. The index identifies wiki pages and their source-document dependencies.

Existing wiki pages are retrieved so the updater can preserve and revise previously generated content.

The current implementation downloads the pages referenced by the index before change detection and affected-page processing. Selective page downloading is a potential optimization.

### 5. Detect Source Changes

The pipeline loads the current source Markdown documents and calculates a SHA-256 hash for each document.

The hashes are compared with those recorded in `wiki_manifest.json`.

The updater identifies:

- **New sources:** Documents that do not exist in the previous manifest.
- **Changed sources:** Documents whose content hashes differ.
- **Deleted sources:** Documents recorded in the previous manifest but no longer present.

If no changes are detected, the updater can exit without making unnecessary LLM calls.

### 6. Analyze and Update Wiki Pages

Python uses the dependency mapping in the index to identify pages affected by changed or deleted sources.

The LLM is then used for semantic analysis and content-generation tasks, including:

- Evaluating whether existing pages should be retained, trimmed, or removed.
- Regenerating pages when source information changes.
- Analyzing new or changed source documents.
- Identifying existing pages that may need updates.
- Creating new wiki pages when necessary.

Python remains responsible for orchestration, hash comparison, file operations, dependency tracking, and publishing artifacts.

### 7. Publish the Updated Wiki

The pipeline uploads the updated wiki pages and `index.md` to the `generated-wiki/` prefix.

It then saves and uploads `wiki_manifest.json` as the completion marker for the update.

The manifest enables subsequent runs to compare the latest source documents with the previous successful baseline.

### 8. Ask Questions Through the Chatbot

The Streamlit chatbot runs as a container on Amazon ECS with AWS Fargate.

Users open the deployed application, enter questions, and interact with the LLM-powered documentation assistant.

The chatbot uses the configured retrieval and LLM workflow to answer questions using the generated wiki.

---

## S3 Storage Layout

The S3 bucket separates source documentation from generated artifacts.

```text
svastha-ai-wiki-docs-piyush/
│
├── source-docs/
│   ├── README.md
│   ├── backend/
│   │   └── README.md
│   └── docs/
│       └── DEPLOYMENT.md
│
└── generated-wiki/
    ├── wiki_manifest.json
    └── wiki/
        ├── index.md
        ├── backend.md
        └── ...
```


### Source Documents

The `source-docs/` prefix contains Markdown files synchronized from GitHub. These files are the source of truth for the wiki-generation process.

### Generated Wiki

The `generated-wiki/` prefix contains the generated wiki pages and the index that links them together.

### Manifest

The `wiki_manifest.json` file records source-document hashes.

A simplified example:

```json
{
  "source_hashes": {
    "README.md": "example_sha256_hash",
    "backend/README.md": "another_example_hash"
  }
}
```

The hashes shown here are placeholders, not actual hashes from the deployed project.

---

## Change Detection and Incremental Processing

The POC uses content hashing to avoid treating every document as changed on every run.

For each source document, Python calculates a SHA-256 digest:

```python
import hashlib

def calculate_hash(content):
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()
```

The resulting hash is compared with the corresponding entry in the previous manifest.

| Change type | Detection method | Processing |
|---|---|---|
| New document | Filename absent from old manifest | Analyze the new source and determine wiki updates |
| Modified document | Existing filename has a different hash | Identify affected pages and analyze the changed source |
| Deleted document | Filename absent from current source set | Find dependent pages and update or remove them |
| No changes | All filenames and hashes match | Skip wiki regeneration |

This approach reduces unnecessary work when the source documentation has not changed.

---

## Screenshots and Demo


### 1. GitHub Actions Workflow

![GitHub Actions](md_assets/github-actions.png)


### 2. Amazon S3 — Source Documents

![S3 Source Documents](md_assets/s3-source-docs.png)


### 3. AWS Lambda Execution

![Lambda Execution](md_assets/lambda-execution.png)


### 4. Generated Wiki in Amazon S3

![Generated Wiki](md_assets/generated-wiki.png)


### 5. Deployed Wiki Chatbot

![Wiki Chatbot](md_assets/wiki-chatbot.png)


### 6. Question and Answer Demo

![Wiki Chatbot Demo](md_assets/chatbot-demo.png)

---
## Token Consumption

Token usage is tracked using Langfuse for both LLM calls made by the chatbot:

1. **Page selection (`select-wiki-pages`)** — selects relevant wiki pages based on the user's question.
2. **Answer generation (`generate-wiki-answer`)** — generates the final answer using the selected wiki pages.

### Chatbot Token Consumption

Based on 15 complete chatbot requests:

| Metric | Total Tokens | Average per Request |
|---|---:|---:|
| Input tokens | 33,086 | 2,205.7 |
| Output tokens | 2,914 | 194.3 |
| Total tokens | 36,000 | 2,400.0 |

![Chatbot Token Consumption](md_assets/chatbot_token_consumtion.png)

**Initial average token consumption: approximately 2,400 tokens per chatbot request.**

### Pipeline Token Consumption

Token usage for the LLM-Wiki pipeline is tracked using Langfuse. Pipeline token consumption is measured separately from chatbot token consumption because the pipeline processes source-document changes and updates the generated wiki.

### 1.New source file Token Consumption

Analyzes a newly added Markdown document, identifies relevant wiki pages, and generates new or updated wiki pages as required

![New source file Token Consumption](md_assets/new_source_file_token_consumtion.png)

**Average token consumption: approximately 5800 to 7200 tokens per chatbot request.**

### 2.Deleted source file Token Consumption

Identifies wiki pages affected by a deleted Markdown document and removes or updates them as required. This operation may not require an LLM call if it is handled entirely by Python logic.

![New source file Token Consumption](md_assets/delete_source_token_consumption.png)

**Average token consumption: approximately 3050 to 4500 tokens per chatbot request.**

### 3.Updated source file Token Consumption

Analyzes changes to an existing Markdown document and regenerates or updates affected wiki pages.

![New source file Token Consumption](md_assets/update_existing_source_file.png)

**Average token consumption: approximately 3900 to 7000 tokens per chatbot request.**

---

---

## Deployment Configuration

The deployed application relies on environment variables and AWS configuration rather than hard-coded credentials.

Representative configuration:

```env
AWS_REGION=ap-southeast-2
WIKI_OUTPUT_BUCKET=svastha-ai-wiki-docs-piyush
WIKI_OUTPUT_PREFIX=generated-wiki
```

Configure any additional variables required by your actual implementation, including the LLM provider and model settings.

The Lambda function requires permission to read source documents, read existing wiki artifacts, publish generated artifacts, and write logs.

The ECS task requires access to the wiki data and the configured LLM API. Use AWS IAM roles and AWS Secrets Manager for credentials wherever possible.

---

## License

This project is a proof of concept developed to demonstrate automated documentation ingestion, LLM-assisted wiki generation, and AWS-based deployment.

Update this section with the applicable organizational or repository license before public distribution.
