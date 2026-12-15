<div align="center">

# 🏥 Dis-Chem Product Data Enrichment Challenge

**Multi-stage deterministic, open-weight VLM & LLM pipeline for structured retail pharmacy catalog enrichment on Zindi.**

[![Zindi Competition](https://img.shields.io/badge/Zindi-Dis--Chem%20Challenge-00A86B?style=for-the-badge)](https://zindi.world/competitions/dischem-product-data-entichment-challenge)
[![Best Public Score](https://img.shields.io/badge/Public%20Score-0.6568-1E88E5?style=for-the-badge)](https://zindi.world/competitions/dischem-product-data-entichment-challenge/leaderboard)
[![Public Rank](https://img.shields.io/badge/Public%20Rank-%2349-FF8F00?style=for-the-badge)](https://zindi.world/competitions/dischem-product-data-entichment-challenge/leaderboard)
[![Metric](https://img.shields.io/badge/Metric-LLM--Judge%20Micro--F1-6A1B9A?style=for-the-badge)](#competition-overview)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Models](https://img.shields.io/badge/Open--Weight%20VLMs-Qwen2.5--VL%20%7C%20Qwen3--VL-00897B?style=for-the-badge)](#pipeline-architecture)

</div>

---

## Competition Overview

The **Dis-Chem Product Data Enrichment Challenge** tasks participants with enriching, validating, and standardizing **1,157 masked retail pharmacy product records** (`Test_Masked.csv`) alongside **1,362 packaging images** into a strict 11-column structured JSON/text schema (`submission_format.json`).

### Competition Links

- **Competition Overview**: [Dis-Chem Product Data Enrichment Challenge on Zindi](https://zindi.world/competitions/dischem-product-data-entichment-challenge)
- **Dataset & Rules**: [Data & Challenge Documentation](https://zindi.world/competitions/dischem-product-data-entichment-challenge/data)
- **Public Leaderboard**: [Competition Leaderboard](https://zindi.world/competitions/dischem-product-data-entichment-challenge/leaderboard)
- **Discussion Forum**: [Participant & Staff Discussions](https://zindi.world/competitions/dischem-product-data-entichment-challenge/discussions)

- **Evaluation Metric**: Field-wise **LLM-Judge Micro-F1**, averaged arithmetically across all 10 target enrichment fields:
  $$\text{F1} = \frac{2 \times \text{TP}}{2 \times \text{TP} + \text{FP} + \text{FN}}$$
- **Core Content Guardrail**: *"An accurate omission is better than a plausible invention."* Unsupported facts are penalized as False Positives, and any field listed in `do_not_predict_fields` must remain empty.
- **Compliance & Reproducibility**: Strict adherence to record-grounded evidence (no external scraping, no general-knowledge hallucination, and—per Zindi staff clarification—no cross-catalog sibling leakage from `unlabelled_data.csv`).

---

## Pipeline Architecture

The solution evolved from deterministic parsing and catalog retrieval into a **rules-clean, open-weight multimodal pipeline** combining exact record extraction, VLM packaging inspection, LLM text extraction, and strict schema validation.

```mermaid
flowchart TD
    A["Test_Masked.csv<br/>(1,157 Masked Records)"] --> S1
    B["product_images/<br/>(1,362 Packaging Photos)"] --> S2

    subgraph S1["Stage 1: Deterministic Record Recovery"]
        D1["HTML Specifications Table Parser<br/>(Weight, Dimensions, Pack Size)"]
        D2["Unmasked Nutritional Tables<br/>(per_100g & per_serving)"]
        D3["Regex & Category Rules<br/>(Application Area, Shade, Fragrance, Claims, Storage)"]
    end

    subgraph S2["Stage 2: Open-Weight VLM Photo Extraction"]
        V1["Qwen2.5-VL-7B-Instruct<br/>(Full 840-Product Fast Pass on L4)"]
        V2["Qwen3-VL-32B-Instruct (4-bit)<br/>(Targeted Re-Read on 114 Text-Heavy Packs)"]
        V3["Qwen3-VL-8B-Instruct<br/>(Food Nutrition & Storage Pass)"]
    end

    subgraph S3["Stage 3: Open-Weight LLM Text Extraction"]
        L1["Qwen2.5-7B-Instruct<br/>(Structured Extraction from Name & Descriptions)"]
        L2["Verbatim Grounding Filter<br/>(Retain Only Word-for-Word Record Facts)"]
    end

    S1 --> M["Stage 4: Schema & Guardrail Compiler"]
    S2 --> M
    S3 --> M

    M --> G1["do_not_predict_fields Enforcement"]
    G1 --> G2["Explicit Empty JSON Scaffolding<br/>(Anti-Crash Normalization)"]
    G2 --> G3["src/validator.py + CRLF / UTF-8 BOM Export"]
```

---

## Submission & Score Progression

Tracked across 20 competition submissions (`HANDOFF.md`), followed by the **rules-clean open-weight rebuild (`v23`–`v28`)**:

| Version | Build Script | Key Additions & Strategy | Public Score | Rank |
| :--- | :--- | :--- | :---: | :---: |
| `v1`–`v4` | `build_clean.py`, `build_top10_master.py` | Baseline text, structured scaffold, unmasked table recovery | `0.5347` → `0.5685` | #68 |
| `v5` | `build_v5_candidate.py` | Cross-catalog sister attributes | `0.5690` | #68 |
| `v9` | `build_v9_ground_truth.py` | Unmasked weight & dimension recovery from `Test_Masked.csv` | `0.6075` | — |
| `v10` | `build_v10.py` | Full unmasked nutrients, pack size from names/specs, colour shades | `0.6176` | #73 |
| `v12` | `build_v11.py` + `build_v12.py` | Description ingredients, name variants, packaging & application area | `0.6339` | #55 |
| `v13` | `build_v13.py` | Missing storage sentences + positively stated claims → `specs.other` | `0.6343` | #55 |
| `v14` | `build_v14.py` | Source-grounded `short_description` & structured `long_description` | `0.6470` | #50 |
| `v15` | `build_v15.py` | Default storage heuristic on consumables | `0.6483` | #52 |
| `v16` | `build_v16.py` | Repaired 400-char truncations, specification-spill cleanup, name alignment | `0.6527` | #50 |
| **`v17`** | **`build_v17.py`** | **Filtered `Qwen2.5-VL-7B` pack-photo facts merged into empty fields** | **`0.6568`** | **#49** |
| `v18` | `build_v18.py` | Open-model VLM descriptions for 476 no-text rows | `0.6558` | #49 |
| `v23`–`v28` | `build_clean.py`, `build_v25.py`–`build_v28.py` | **Rules-Clean Rebuild**: removed all sibling/closed-model leakage; `Qwen2.5-7B` text extraction, parser fixes, `Qwen3-VL-32B` 114-pack re-read, `Qwen3-VL-8B` food pass, and deterministic recovery | *Clean-Room Final* | — |

---

## Target Schema & Anti-Crash Engineering

| Column | Type | Format & Engineering Notes |
| :--- | :--- | :--- |
| `article_id` | `int` | Exact `record_id` matching `SampleSubmission.csv` order |
| `online_name` | `str` | Customer-facing title-cased product name |
| `short_description` | `str` | Concise 1–2 sentence summary (repaired against source truncation) |
| `long_description` | `str` | Full factual product description starting with product name |
| `ingredient_information` | `JSON array` | Ordered list of stated ingredients/allergens (`[]` when absent) |
| `storage_instructions` | `JSON array` | Explicit storage conditions (`[]` when absent) |
| `variant_attributes` | `JSON object` | `{"shade": [], "flavour": [], "fragrance": [], "other": []}` |
| `product_specifications` | `JSON object` | `pack_size`, `application_area`, `packaging_type`, `packaging_material`, `other` |
| `weight` | `JSON object` | `{"value": "", "unit": ""}` — liquid volumes strictly excluded |
| `dimensions` | `JSON object` | `{"height": "", "width": "", "depth": "", "unit": ""}` |
| `nutritional_information` | `JSON object` | `{"serving_size": {...}, "per_100g": {...}, "per_serving": {...}}` |

### Key Engineering Discoveries
1. **Explicit Empty JSON Scaffolding**: Writing bare blank strings (`""`) into structured cells can crash the backend LLM judge; populating the exact `empty_value` shapes from `submission_format.json` eliminates scoring crashes.
2. **Semantic Consistency Checks**: Never place liquid volumes (`ml`, `l`) into `dimensions` or `weight`—semantically contradictory values trigger evaluator failures.
3. **Verbatim Grounding Gate (`merge_extract.py` / `merge_v25.py`)**: All LLM-extracted structured attributes are verified word-for-word against the product's own text or packaging photo before merging.
4. **Submission Encoding**: Final CSVs are validated via `src/validator.py` and exported with Windows `CRLF` line endings and `UTF-8 BOM` (`utf-8-sig`), totaling exactly 1,158 physical lines.

---

## Repository Structure

```text
Dis-Chem-Product-Data-Enrichment-Challenge/
├── src/
│   ├── schema.py                # Pydantic schemas matching submission_format.json
│   ├── validator.py             # Strict schema, JSON, & do_not_predict_fields validator
│   ├── evaluator.py             # Local template F1 evaluation harness
│   ├── retrieval.py             # Catalog retriever utilities
│   └── pipeline.py              # Core extraction & normalization pipeline
├── scripts/
│   ├── build_clean.py           # Rules-clean record-only builder (v23 / v24)
│   ├── build_v25.py             # Parser & filter fixes (v25)
│   ├── build_v26.py             # Qwen3-VL-32B targeted 114-pack re-read merge (v26)
│   ├── build_v27.py             # High-precision Product Name recovery (v27)
│   ├── build_v28.py             # Deterministic dimensions/storage + Qwen3-VL-8B food pass (v28)
│   ├── merge_extract.py         # Verbatim grounding & category filter for LLM extractions
│   ├── merge_v25.py             # Enhanced parser & attribute normalization
│   └── evaluate_template.py     # Local benchmark against template.csv
├── notebooks/
│   ├── dischem_vlm_fast.ipynb   # Qwen2.5-VL-7B full pack-photo pass (Colab L4)
│   ├── dischem_vlm_text.ipynb   # Open-model descriptions for no-text rows
│   ├── dischem_text_extract.ipynb # Qwen2.5-7B-Instruct structured text extraction
│   ├── dischem_vlm_probe.ipynb  # Qwen3-VL-8B vs 32B benchmark probe
│   └── dischem_kaggle_reread.ipynb # Targeted re-read dataset & notebook builder
├── submissions/                 # Versioned submission CSVs (v1–v28)
├── submission_format.json       # Official schema & empty_value specification
├── HANDOFF.md                   # Detailed experiment log & submission ledger
└── CLAUDE.md                    # Project constraints & conventions
```

---

## Quick Start & Reproduction

### 1. Environment Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas pydantic openpyxl
```

### 2. Local Schema & Template Validation
```bash
PYTHONPATH=. python3 scripts/evaluate_template.py
```

### 3. Build Rules-Clean Submissions (`v23` → `v28`)
```bash
# Build clean record-only baseline (v23) or with Qwen2.5-7B text extraction (v24)
PYTHONPATH=. python3 scripts/build_clean.py \
  --extract cache/text_extract_test_v1.jsonl \
  --out submissions/submission_v24_clean_extract_crlf_bom.csv

# Apply v25 parser fixes, v26 32B photo re-read, v27 name recovery, and v28 food/dimension fixes
PYTHONPATH=. python3 scripts/build_v25.py --extract cache/text_extract_test_v1.jsonl
PYTHONPATH=. python3 scripts/build_v26.py --extract cache/text_extract_test_v1.jsonl --facts cache/vlm_test_merged_32b.jsonl
PYTHONPATH=. python3 scripts/build_v27.py
PYTHONPATH=. python3 scripts/build_v28.py
```

---

## Key Takeaways

- **Omission Beats Invention**: Under an LLM-judge micro-F1 metric, precision-first gating outperforms aggressive guessing on every structured field.
- **Multimodal Grounding Matters**: Combining deterministic HTML/regex parsing with open-weight VLMs (`Qwen2.5-VL-7B`, `Qwen3-VL-32B`) recovers pack-only ingredients, nutrition tables, and storage instructions invisible in masked text.
- **Compliance by Design**: Auditing and isolating record-only evidence (`build_clean.py`) ensures full reproducibility and adherence to competition rules.

---

<div align="center">
  <sub>Built by <a href="https://github.com/SohaibAShah"><strong>SohaibAShah</strong></a> for the Zindi × Dis-Chem Product Data Enrichment Challenge.</sub>
</div>
