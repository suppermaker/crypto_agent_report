---
name: report-generation
description: Prompt asset and lifecycle maintenance guide for the active report_lifecycle workflow in the report domain.
---

# Report Lifecycle Skill

Use this skill to maintain the prompts, chapter contracts, rendering template, and writer behavior used by the active `report_lifecycle` workflow.

## Runtime Sources

- Workflow: `src/crypto_agent_domain/report/workflows/report_lifecycle/`
- Chapter and dependency schema: `src/crypto_agent_domain/report/domain/report_schema/schema.py`
- Material extraction schema and algorithms: `src/crypto_agent_domain/report/domain/material_extraction/`
- Prompt loader: `src/crypto_agent_domain/report/domain/report_prompt_loader/loader.py`
- Prompt assets: `src/crypto_agent_domain/report/assets/prompts/`
- Word template: `src/crypto_agent_domain/report/assets/templates/report_template_v3.docx`

## Use This Skill When

- Updating chapter-specific prompts or prompt loading
- Changing chapter dependencies, evidence requirements, or writer ordering
- Maintaining report rendering and template variables
- Reviewing Writer or structured-material extraction coverage

## Rules

- Keep prompt file metadata equal to the runtime prompt ID.
- Treat `domain/report_schema/schema.py` as the source of truth for chapter dependencies and prompt bindings.
- Treat `domain/material_extraction/schema.py` as the source of truth for the 24 material field groups and all 165 typed fields.
- Material extraction must preserve source boundaries and exact character evidence. Accepted claims require a valid source segment and verbatim quote.
- Candidate retrieval is one explicit Dense+BM25+RRF algorithm. Retrieval, embedding, model, or validation failure must be surfaced; do not switch to the retired full-text prompt loop.
- Resolve only identical values or explicitly versioned source precedence deterministically. Keep equal-authority disagreements conflicted and out of the legacy projection.
- Load prompts through `domain/report_prompt_loader/loader.py`; do not import prompt files directly.
- Keep orchestration in `workflows/report_lifecycle/`; do not introduce a second report-generation control flow.
- Update architecture and import tests whenever a runtime module or asset path moves.
