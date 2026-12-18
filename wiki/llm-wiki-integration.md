# LLM-Wiki Integration

The LLM-Wiki integration is a specialized documentation workflow designed to transform the raw Markdown documentation of the SvasthaAI project into a structured, searchable knowledge base.

## Workflow Overview

The system processes project knowledge through the following stages:

- **Documentation Ingestion**: Markdown files (`.md`) are collected from the project repository and stored in AWS S3.
- **Change Detection**: The system utilizes a manifest containing SHA-256 hashes to track source documents and identify specific changes.
- **Wiki Generation**: When changes are detected, an LLM is used to generate or refresh the relevant wiki pages.
- **Cloud Storage**: The generated wiki pages, the wiki index, and the manifest are stored separately from the original source documents.
- **Knowledge Retrieval**: The resulting wiki serves as a grounded knowledge source for answering questions about SvasthaAI.

## Objectives

The primary goal of this integration is to maintain an up-to-date knowledge base while optimizing efficiency by avoiding unnecessary LLM calls when source documentation remains unchanged. The system is designed to:
- Detect source changes.
- Understand new content.
- Make page-organization decisions.
- Regenerate only the appropriate pages to maintain a consistent knowledge base.

*Note: This integration is a documentation workflow and does not provide medical diagnosis or treatment recommendations.*

## Sources
- `readme.md`
