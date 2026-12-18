# LLM Wiki Generation Rules

## Purpose

The generated wiki is a structured knowledge base created from
the raw Markdown documentation of the Svastha-AI project.

The wiki should make it easy for another LLM to understand the
project and answer questions accurately.

## Source of Truth

The raw Markdown files fetched from S3 are the source of truth.

Do not invent information that is not present in the source documents.

If information is unclear or missing, do not make assumptions.

## Wiki Structure

The generated wiki should contain:

- index.md
- focused Markdown knowledge pages

Each knowledge page should cover one clear topic.

Examples:

- project overview
- system architecture
- backend
- frontend
- deployment
- visualization
- APIs
- database
- important workflows

The exact number of pages should depend on the content.

Do not create unnecessary pages.

## Knowledge Pages

Each page should:

1. Have a clear title.
2. Explain the topic in simple language.
3. Organize related concepts together.
4. Avoid unnecessary repetition.
5. Preserve important technical details.
6. Use Markdown headings and lists where useful.
7. Mention the original source files.

## Source Information

Every generated knowledge page must contain a
"Sources" section at the bottom.

Example:

## Sources

- backend/README.md
- docs/DEPLOYMENT.md

## index.md

index.md is the navigation layer of the wiki.

It should contain:

- the name of every generated knowledge page
- a short description of each page
- the topics covered by each page
- links to the generated pages

Example:

# Svastha-AI Knowledge Base

## Project Overview

Provides a high-level explanation of the Svastha-AI project.

[Read project overview](project-overview.md)

## Backend

Explains the backend architecture, APIs and technologies.

[Read backend](backend.md)

## Deployment

Explains how the application is deployed.

[Read deployment](deployment.md)

## Accuracy

The generated wiki must remain grounded in the source documents.

Do not add:

- invented APIs
- invented technologies
- invented architecture
- unsupported claims
- assumptions presented as facts

## Page Size

Knowledge pages should be focused and reasonably sized.

If a topic becomes too large, split it into multiple pages.

## Navigation

Generated pages should use relative Markdown links when
linking to other wiki pages.

Example:

[Backend](backend.md)

## Output

The final generated wiki consists of Markdown files only.

The wiki should be understandable by an LLM without needing
the original raw documents for basic questions.