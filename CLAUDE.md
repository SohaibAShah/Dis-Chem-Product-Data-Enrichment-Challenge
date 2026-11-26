# Project Instructions: Dis-Chem Product Data Enrichment Challenge (Zindi)

> Read `HANDOFF.md` first (current status, ledger gaps, next steps).

## High-Priority Constraints & Rules
- **Objective**: Enrich, validate, and standardize messy/incomplete product catalogue records into a structured JSON/text schema.
- **Evaluation Metric**: LLM Judge Micro-F1 per field, averaged arithmetic mean across all 10 target fields.
  $$\text{F1} = \frac{2 \times \text{TP}}{2 \times \text{TP} + \text{FP} + \text{FN}}$$
- **Critical Guardrail**: **"An accurate omission is better than a plausible invention."** Never hallucinate unsupported facts.
- **do_not_predict_fields**: Any field specified here MUST be left blank (`None` / empty cell).
- **External Data**: Rely strictly on the competition datasets provided (`Test_Masked.csv`, `unlabelled_data.csv`). No web scraping.

## Target Output Fields
1. `article_id`: Integer matching `record_id`.
2. `online_name`: Title-cased, customer-facing product name.
3. `short_description`: Concise 1-2 sentence product summary.
4. `long_description`: Starts with full product name; factual product description.
5. `ingredient_information`: JSON array of string ingredients/allergens or empty/null.
6. `storage_instructions`: JSON array of string storage conditions or empty/null.
7. `variant_attributes`: JSON object `{"shade":[], "flavour":[], "fragrance":[], "other":[]}`.
8. `product_specifications`: JSON object with `pack_size`, `application_area`, `packaging_type`, `packaging_material`, `other`.
9. `weight`: `{"value": "", "unit": ""}` or null.
10. `dimensions`: `{"height": "", "width": "", "depth": "", "unit": ""}` or null.
11. `nutritional_information`: `{"serving_size": {"value": "", "unit": ""}, "per_100g": {}, "per_serving": {}}` or null.

## Key Pipeline Components
- `src/schema.py`: Pydantic models and field structures.
- `src/validator.py`: Strict schema and submission formatting validator.
- `src/evaluator.py`: Local F1 scoring harness against ground truth (`template.csv`).
- `src/retrieval.py`: Catalog retriever over 13,864 unmasked items in `unlabelled_data.csv`.
- `src/pipeline.py`: End-to-end extraction pipeline with unmasked spec parsing and LLM enrichment.

## Reproduction & Execution Commands
- **Run local validation & benchmark**:
  ```bash
  PYTHONPATH=. .venv/bin/python scripts/evaluate_template.py
  ```
- **Run full test inference**:
  ```bash
  PYTHONPATH=. .venv/bin/python scripts/run_inference.py
  ```
- **Run limited test inference (e.g. 50 items)**:
  ```bash
  PYTHONPATH=. .venv/bin/python scripts/run_inference.py --limit 50
  ```
