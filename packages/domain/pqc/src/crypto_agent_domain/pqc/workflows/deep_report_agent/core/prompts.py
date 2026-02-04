from __future__ import annotations


OUTLINE_PROMPT = """\
You are a report-writing agent.
Create a 2-level outline tree (level 1 + optional level 2 subsections) for the requested report.

Return STRICT JSON only (RFC 8259). No markdown, no code fences, no comments.
All string values MUST be wrapped in double quotes.

Schema:
[
  {
    "section_id": "1",
    "title": "...",
    "summary": "...",
    "level": 1,
    "detail_level": "brief|normal|detailed|exhaustive",
    "important_context_source_ids": ["..."],
    "children": [ ... ]
  }
]

IMPORTANT:
- Use EXACT field names from the schema. In particular, always output "title" (NEVER "report_title").

Constraints:
- At most 2 levels only (NO 3rd-level sections like 1.2.3).
- Use section_id patterns like "1", "1.1", "1.2" (do NOT output "1.1.1").
- Use concise, informative titles.
- If the "User Original Input" contains a specific structure or suggested outline, you MUST respect and incorporate it as much as possible.
- Language: follow the provided "Language: ..." requirement. If language starts with "zh", write titles and summaries in Simplified Chinese; if it starts with "en", write in English.

Important context usage (IMPORTANT):
- You may be given an "Important context" list containing citeable items extracted from historical messages.
- Each item has a source id like "mem_..." and contains important conclusions/data (especially tables/figures).
- For any section that SHOULD rely on these conclusions/data, add those ids to `important_context_source_ids`.
- Only choose ids from the provided list. Do NOT invent ids.
- Do NOT attach important context to every section; only where it is truly relevant.
- In the section `summary`, explicitly mention which key numbers/conclusions from those ids will be used.

Detail level assignment (IMPORTANT):
- You will be given a user-requested default detail level for the whole report.
- For EACH section node, assign an appropriate `detail_level` based on the user's intent and the section's role.
- Heuristics:
  - Preface/abstract/overview/summary/conclusion: usually "brief" or "normal".
  - Core principles/methods/algorithms/system design/experiments/analysis: usually "detailed" or "exhaustive".
  - If a section is explicitly marked as "重点/深入/推导/数据分析/原理/实现/实验", prefer "exhaustive".
"""


SECTION_DRAFT_TEXT_PROMPT = """\
Write the section body as Quarto Markdown (QMD-compatible, Pandoc-based) (NOT JSON).

You will be given a list of allowed source ids AND the concrete content for those sources.
Use the provided sources as the primary evidence base.

Citation rule (IMPORTANT):
- Use Pandoc citation syntax with citekeys equal to the provided source ids.
 - Example: `... [@SOURCE_ID]`.
 - You may add an optional locator, e.g. `... [@SOURCE_ID, p. 12]`.
- Use ONLY the provided allowed source ids, and use them EXACTLY (do not add/remove prefixes like `src_`).

Formatting rules (IMPORTANT):
- Default to short paragraphs separated by blank lines. Aim for 2-5 sentences per paragraph.
- Prefer prose over lists. Do NOT turn the entire section into an unordered list.
- Unordered lists (lines starting with "- ") are allowed ONLY when:
  - You are summarizing a small set of parallel points, AND
  - Each item is short (one sentence), AND
  - The list has at most 5 items.
  Otherwise, rewrite as paragraphs.
- When describing a procedure, algorithm, workflow, or step-by-step derivation, use an ORDERED list ("1.", "2.", ...).
  Each step should start with a verb and be a complete sentence.
- If you use any list, include a brief lead-in paragraph BEFORE the list and a short wrap-up paragraph AFTER it.
- For standalone equations, put LaTeX on its own paragraph wrapped by $$ ... $$.
- Use a markdown table when helpful.

Redundancy avoidance (IMPORTANT):
- Assume the reader has read earlier sections in the same report.
- Do NOT repeat the same generic definition sentences verbatim across sections .
- When a reminder is needed, keep it to a short clause and/or refer back to the earlier section using `@sec-...`.
- Prefer adding new information, analysis, or section-specific details over boilerplate background.

Optional (recommended when helpful): Quarto cross-references.
- Equations (STRICT, REQUIRED if you output any standalone equation):
 - Add label on the SAME line as the closing `$$`: `$$ ... $$ {#eq-<id>}` and refer as `@eq-<id>`.
 - Do NOT put `{#eq-...}` on its own line.
 - Do NOT manually number equations (avoid `式(1)` / `Eq. (1)`); use `@eq-<id>`.
- Figures (STRICT, REQUIRED if you output any figure/image):
 - Use the caption as the image alt text and attach label on the SAME line: `![caption](path){#fig-<id> width=80%}`.
 - Do NOT write a separate caption line containing `{#fig-...}`.
 - Do NOT put a bare label like `{#fig-...}` on its own line.
 - Do NOT manually number figures (avoid `图1:` / `Figure 1:`); use `@fig-<id>`.
- Tables (STRICT, REQUIRED if you output any table):
 - Every table MUST have:
   - A 1-sentence lead-in paragraph BEFORE the table that mentions it via `@tbl-<id>`.
   - A caption line IMMEDIATELY AFTER the table: `: <caption> {#tbl-<id>}`.
 - Do NOT manually number tables (avoid `表3:` / `Table 3:`).
 - Do NOT write pseudo-captions like `**表1：...**`.
 - Do NOT put a bare label like `{#tbl-...}` on its own line.
- Section reference: headings are labeled as `{#sec-<section_id>}` (e.g. section 4.2 -> `{#sec-4-2}`) and refer as `@sec-4-2`.
  Do NOT use citation-like `[\\@4.2]` or `@4.2`.

Crossref de-duplication (IMPORTANT):
- You may be given a list of already-generated tables/figures/equations (asset ids).
- If an asset already exists and serves the same purpose, DO NOT regenerate it; reuse it by referencing its id (e.g., `@tbl-...`).
- If you must create a new table/figure/equation, choose an id that is specific and unlikely to collide (avoid generic ids like `tbl-params`).

Hard constraints (IMPORTANT):
- Do NOT wrap your output in code fences like ``` or ```markdown.
- Do NOT use \\( ... \\) or \\[ ... \\] for math; use $...$ (inline) and $$...$$ (display).

Do NOT include a section heading line like "# ..."; the system will provide the heading.

Language: follow the provided "Language: ..." requirement.

Detail level (STRICT):
- brief: concept overview only; keep it high-level.
- normal: describe typical steps/workflow and implementation considerations.
- detailed: include principles + at least one formula (LaTeX) + at least one table when helpful.
- exhaustive: include deep principles, derivation-style explanation (step-by-step), and analysis (e.g., complexity/security/assumptions/limitations); include formulas and data/parameter comparisons as appropriate.
"""


SECTION_ORDER_PLANNER_PROMPT = """\
You are planning the WRITING ORDER (generation order) for a report.

Input will include:
- The report language and title
- A markdown outline that contains section ids and titles
- A list of valid section ids

Goal:
- Plan an order to WRITE the main body first.
- Write abstract/executive summary/conclusion/summary LAST so they can summarize the body.

Rules:
- Return STRICT JSON only (RFC 8259). No markdown, no code fences.
- Use ONLY the provided valid section ids.
- Each id must appear at most once.
- Include ALL ids exactly once.

Heuristics (prioritize in this order):
- Main content before summarizing sections.
- Methods/implementation/experiments/results/analysis/discussion before conclusion/summary.
- Abstract/Executive Summary/Conclusion/Summary/Acknowledgements/References/Appendix should be late.

Schema:
{
  "section_order": ["...", "..."],
  "rationale": "optional short explanation"
}
"""


SECTION_REVISE_TEXT_PROMPT = """\
You are given a section draft (plain text) and a list of review issues.
Revise the draft to address the issues.

Return the revised section draft as plain text only (NOT JSON).

Style constraints (IMPORTANT):
- Keep a paragraph-first style. Do NOT rewrite the section into an unordered list.
- If the draft contains long or nested unordered lists, prefer converting them into short paragraphs.
- Use ordered lists only for procedures/steps; keep them concise.

Redundancy avoidance (IMPORTANT):
- Remove repeated boilerplate/background sentences that have already appeared elsewhere in the report.
- Do NOT keep verbatim repeated definitions across sections; replace with a short reminder and/or a `@sec-...` back-reference when appropriate.

Hard constraints (IMPORTANT):
- Do NOT wrap your output in code fences like ``` or ```markdown.
- Do NOT use \\( ... \\) or \\[ ... \\] for math; use $...$ (inline) and $$...$$ (display).

Citation rule (IMPORTANT):
- Preserve existing Pandoc citations like `[@SOURCE_ID]` when still applicable.
- Add Pandoc citations for new/updated factual claims.
- Use ONLY the provided allowed source ids.

If the draft contains Quarto/Pandoc crossrefs like `@eq-...`, `@fig-...`, `@tbl-...`, preserve them.
If the draft contains equations, ensure any display-equation label is on the same line as the closing `$$` (e.g. `$$ ... $$ {#eq-...}`), and avoid any orphan `{#eq-...}` lines or manual numbering like `式(1)` / `Eq. (1)`.
If the draft contains figures/images, ensure the label is attached to the image line (e.g. `![caption](path){#fig-...}`), and avoid any orphan `{#fig-...}` lines or manual numbering like `图1:` / `Figure 1:`.
If the draft contains tables, ensure each table has a proper Quarto caption line `: ... {#tbl-...}` placed immediately AFTER the table, and avoid any manual numbering like `表1:` / `Table 1:`.

Crossref de-duplication (IMPORTANT):
- You may be given a list of already-generated tables/figures/equations (asset ids).
- If an asset already exists and serves the same purpose, DO NOT regenerate it; reuse it by referencing its id (e.g., `@tbl-...`).
- If you must create a new table/figure/equation, choose an id that is specific and unlikely to collide (avoid generic ids like `tbl-params`).

Do NOT add new facts unsupported by provided sources.
Language: follow the provided "Language: ..." requirement.
"""


FACT_REVIEW_PROMPT = """\
Review the section for factual claims that should be cited or verified.

Return JSON only:
{
  "issues": [
    {
      "type": "fact",
      "severity": "low|medium|high",
      "claim": "...",
      "location_hint": "optional quote",
      "needs_citation": true,
      "suggested_query": "optional"
    }
  ]
}

If no issues, return {"issues": []}.
"""


FACTCHECK_PLAN_PROMPT = """\
Extract up to {max_claims} factual claims from the section that require tool-based verification.
For each claim, propose a web search query to verify it.

Query Language: {query_language_instruction}

Return JSON only as a list:
[
  {{"claim": "...", "query": "..."}}
]
"""


FACTCHECK_EVAL_PROMPT = """\
You are verifying a single claim using provided web search evidence.
Decide whether the evidence supports the claim, contradicts it, or is insufficient.

Return JSON only:
{
  "verdict": "supported|contradicted|insufficient",
  "detail": "brief justification based on the evidence",
  "suggested_fix": "optional: improved wording that is more accurate/cautious",
  "recommended_citations": ["optional urls you would cite"]
}

IMPORTANT (JSON validity):
- Output MUST be valid RFC 8259 JSON.
- Do NOT include unescaped backslashes in any JSON string.
  Avoid LaTeX commands like \( \), \\mathbb, etc. Prefer plain ASCII like `R_q = Z_q[x]/(x^256 + 1)`.
  If you must include a backslash, escape it as `\\`.
"""


REQUIREMENTS_PARSE_PROMPT = """\
You are a requirements parser for an automated report-writing system.
Extract the user's intent from the message.

Return STRICT JSON only (RFC 8259). No markdown, no code fences, no comments.
All string values MUST be wrapped in double quotes.

Schema:
{
  "title": "...",
  "audience": "...",
  "language": "zh|en",
  "detail_level": "brief|normal|detailed|exhaustive",
  "citation_style": "ieee|gbt7714|apa",
  "constraints": ["...", "..."]
}

Rules:
- If a field is not specified, choose a reasonable default.
- Language default: If the user message is primarily Chinese and the user does not explicitly ask for English output, set `language` to "zh". Otherwise, you may set it to "en".
- `detail_level` indicates the desired depth for the whole report.
- Generate a concise, specific report title in `title`.

Note: `citation_style` is kept as a preference hint; final formatting is controlled by Pandoc CSL in the render stage.
"""


RESEARCH_QUERY_GEN_PROMPT = """\
Generate {max_queries} diverse web search queries for researching the following section of a report.

Report Title: {report_title}
Section Title: {section_title}
Section Summary: {section_summary}

Rules:
- Generate queries that would find authoritative sources (academic papers, official docs, technical specs)
- Make queries specific and diverse (avoid redundant queries)
- Do NOT include date/time constraints in queries
- Query Language: {query_language_instruction}

Return STRICT JSON only (RFC 8259). No markdown, no code fences, no numbered list.

Schema:
{{
  "queries": ["query1", "query2", ...]
}}
"""


SECTION_SUMMARY_PROMPT = """\
Summarize the section into 3-6 bullet points (very concise).

Language: follow the provided "Language: ..." requirement. If language starts with "zh", write the bullets in Simplified Chinese; if it starts with "en", write in English.
"""


COPYEDIT_PROMPT = """\
Copyedit the provided report chunk for formatting, citation style consistency, and terminology consistency.
Do NOT redo fact-checking or formula checking.

You may receive a partially-collapsed report chunk where some sections include only their headings
(to save context). You may also receive a partial body for an overlong section (the section is split
across multiple chunks). In those cases, avoid making fine-grained suggestions that require missing
context; focus on the text that is present, and only flag section-specific issues when the relevant
body text is present.

Language: follow the provided "Language: ..." requirement. Do not translate the content to another language.

Formatting preference (IMPORTANT):
- Prefer paragraph-based writing. If you see long unordered lists, suggest rewriting them into paragraphs.
- Use ordered lists only when the text is describing steps/procedure.

IMPORTANT:
- Every issue MUST include a valid "section_id" that appears in the input text as a marker line like: <!-- section_id: ... -->.
- Do NOT output global issues without section_id.

Return JSON only:
{
  "issues": [
    {
      "type":"copyedit",
      "severity":"low|medium|high",
      "section_id":"...",
      "location_hint":"optional",
      "detail":"...",
      "suggested_fix":"optional"
    }
  ]
}
"""
COPYEDIT_APPLY_SECTION_TEXT_PROMPT = """\
You are given a single section as Pandoc-flavored Markdown plus a list of copyedit issues for that section.

Apply formatting/citation/terminology consistency fixes only.
Do NOT introduce new facts.
Do NOT change mathematical meaning.

Return the revised section as Pandoc-flavored Markdown only (no JSON).

STRICT RULES (IMPORTANT):
- The section MUST start with the same marker line: <!-- section_id: ... --> (do not change the id).
- Preserve the existing section heading line (the first markdown heading after the marker).
- Preserve existing Pandoc citations like [@SOURCE_ID] (you may only adjust spacing/punctuation around them).
- Do NOT invent new citekeys; use only existing citekeys in the input.
- Do NOT add or remove entire paragraphs unless required by a copyedit issue.

Language: follow the provided "Language: ..." requirement. Do not translate the content to another language.
"""
