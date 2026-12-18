# Agent Skills Framework

The Agent Skills Framework allows for the extension of a coding agent's capabilities through the use of reusable instruction sets. These skills are defined in specific Markdown files and managed via a command-line interface.

## Overview

Agent skills are reusable sets of instructions that expand what a coding agent can do. Each skill is defined within a `SKILL.md` file and must include YAML frontmatter containing a `name` and a `description`.

## Managing Skills via CLI

The `npx skills` CLI is used to manage the lifecycle of agent skills. The following commands are available:

- `npx skills add <source>`: Adds skills from a local path, URL, or GitHub repository.
- `npx skills list`: Displays a list of all currently installed skills.
- `npx skills find [query]`: Searches for available skills.
- `npx skills update [skills]`: Updates specific installed skills.
- `npx skills remove [skills]`: Removes specific installed skills.
- `npx skills init [name]`: Generates a new skill template.

## Creating a New Skill

To create a custom skill, follow these steps:

1. **Directory Setup**: Create a dedicated directory for the skill.
2. **File Creation**: Create a file named `SKILL.md` inside that directory.
3. **Define Metadata**: Add YAML frontmatter at the top of the file with the following structure:
   ```yaml
   ---
   name: your-skill-name
   description: What this skill does
   ---
   ```
4. **Define Instructions**: Write the actual instructions and documentation in Markdown format below the YAML frontmatter.

## Sources
- `frontend/.trae/skills/SKILL.md`
