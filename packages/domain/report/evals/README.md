# Real-material extraction benchmark

This benchmark is offline tooling for annotating and evaluating real assessment material. It
does not copy source documents, extract document text, or invoke an embedding/LLM service.

Create a private config outside the repository (or in a gitignored directory):

```json
{
  "schema_version": "real-material-benchmark/v1",
  "cases": [
    {
      "case_id": "case_001",
      "sources": [
        {
          "source_key": "original_record",
          "path": "/private/case_001/original.docx",
          "document_role": "original_record",
          "usage": "extraction_input"
        },
        {
          "source_key": "final_report",
          "path": "/private/case_001/report.docx",
          "document_role": "final_report",
          "usage": "gold_reference"
        }
      ]
    }
  ]
}
```

Generate an anonymous inventory and annotation template:

```bash
PYTHONPATH=packages/domain/report/src:packages/domain/report \
  uv run python -m evals.real_material_benchmark inventory \
  --config /private/benchmark.json --output /private/inventory.json

PYTHONPATH=packages/domain/report/src:packages/domain/report \
  uv run python -m evals.real_material_benchmark template \
  --config /private/benchmark.json --output /private/annotations.json
```

The fixed pilot contains 25 canonical fields across enum, integer, entity-array, and free-text
values. Every template field starts as `unreviewed`. A reviewer changes it to one of:

- `supported`: requires a value and evidence from an extraction input;
- `absent_in_bundle`: no evidence exists in the complete input bundle;
- `conflicted`: requires at least two distinct, evidenced candidates;
- `ambiguous`: related evidence exists but does not determine one value;
- `not_applicable`: the field does not apply to the case.

The final report is only a human reference. The schema rejects it as extraction input, and the
evaluator rejects annotations or predictions that cite it as evidence.

Evaluate a reviewed gold file against offline predictions:

```bash
PYTHONPATH=packages/domain/report/src:packages/domain/report \
  uv run python -m evals.real_material_benchmark evaluate \
  --config /private/benchmark.json \
  --gold /private/annotations-reviewed.json \
  --predictions /private/predictions.json \
  --output /private/metrics.json
```

Metrics report supported-value exact accuracy, exact source/quote grounding accuracy, hallucination
rate on absent/not-applicable fields, and conflict precision/recall/F1. `unreviewed` fields are
excluded from every metric.
