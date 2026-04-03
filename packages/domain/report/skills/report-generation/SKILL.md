---
name: report-generation
description: Prompt asset library and maintenance guide for the report_generation workflow in the report domain.
---

# Report Generation Skill

This skill stores the prompt assets used by the `report_generation` workflow.

## Use This Skill When

- Migrating report prompts out of Python modules
- Updating chapter-specific prompt text
- Maintaining the shared prompt loader
- Reviewing prompt asset coverage for Writer or Preprocessor

## Structure

- `prompts/appendix/`: Appendix A prompts
- `prompts/chapter_4/`: Chapter 4 prompts
- `prompts/chapter_1_2_3/`: Chapter 1/2/3 prompts
- `prompts/chapter_5_6/`: Chapter 5/6/7 prompts
- `prompts/front_matter/`: front matter and summary prompts
- `prompts/preprocessor/`: Preprocessor prompt templates

## Rules

- Keep each prompt file's `name` metadata equal to the runtime prompt ID.
- Treat `planner/config/schema.py` as the source of truth for chapter dependencies and prompt bindings.
- Preserve prompt text exactly during migrations unless behavior changes are intentional.
- Route runtime loading through `prompt_loader.py`; do not add new direct imports from prompt asset files.
