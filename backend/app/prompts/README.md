# Prompt Assets Directory

This directory is designated for all reusable prompt templates, system prompts, and general prompt engineering assets.

## Purpose

- **Decoupling Logic and Prompts**: To keep the Python codebase clean and modular, natural language prompt instructions must not be hardcoded in application logic.
- **Version Control & Management**: Consolidating prompts here allows developers to easily audit, version, and edit prompt text independently of Python backend files.
- **Dynamic Formatting**: Reusable text assets should contain placeholders (e.g. `{user_history}`) for runtime formatting by LLM orchestration services.

Do not create raw python logic files here; use plain text, JSON, or template files (e.g. `.txt`, `.json`, `.jinja`) for prompt definitions.
