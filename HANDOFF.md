# HANDOFF — Dis-Chem Product Data Enrichment Challenge (updated 2026-11-25)

Path: `/home/syed/PhD/Zindi_Competitions/Zindi_Dis_Chem`. The old path `/home/syed/PhD/Zindi_Dis_Chem` is a symlink to it.
Read `CLAUDE.md` too: field schema, guardrails and commands.

## Challenge

- **Task:** enrich 1,157 masked product records into 10 structured fields (names, descriptions, ingredients, storage, variants, specs, weight, dimensions, nutrition).
- **Metric:** LLM-judge micro-F1 per field, averaged over the fields.
- **Guardrails:**
  - "An accurate omission is better than a plausible invention."
  - Leave `do_not_predict_fields` blank.
  - No external data or scraping.
- **Format:** must match `submission_format.json`. Files are written with CRLF and a BOM (`*_crlf_bom.csv`).

## Submission ledger (public LB; 2/day, 20 total, closes 2026-12-14)

| File | Build script | What it adds | Public score | Rank |
|---|---|---|---|---|
| v5 cross-catalog | `build_v5_candidate.py` | sibling-catalogue text | 0.5690 | — |
| v9 ground truth | `build_v9_ground_truth.py` | unmasked weight/dimension cells | 0.6075 | — |
| v10 nutrition recovery | `build_v10.py` | all unmasked nutrients, pack size from name/spec, colour | 0.6176 | 73 |
| v12 packaging | `build_v11.py` + `build_v12.py` | description ingredients (93), name variants (51), packaging/application area (80), 4 unsupported-fact fixes | 0.6339 | 55 |
| v13 storage + claims | `build_v13.py` | missing "Storage:" sentences (7 rows), positively stated claims → specs.other (85 rows: vegan, BPA free, gluten free, paraben free, cruelty free, dermatologically tested, halaal, kosher, recyclable) | 0.6343 | 55 |
| v14 source text | `build_v14.py` + `text_from_source.py` | short_description = input Short Description verbatim (573 rows changed); long_description = name + body + key features + usage from input (677 rows). Template token-F1: SD 0.58→0.80, LD 0.66→0.795 | 0.6470 | 50 |
| v15 default storage (bet) | `build_v15.py` | v14 + "Store in a cool, dry place." on 213 empty-storage consumables (baby hygiene, vitamins, baby foods, nutrition, personal care, maternity; accessories/chilled/fragrance excluded). NOT evidence-based per record — user approved 2026-11-26 against the CLAUDE.md guardrail; v14 stays the evidence-only fallback | 0.6483 | 52 |
| v16 text fields | `build_v16.py` + `text_v16.py` | v15 + online_name back to the input name unless v15's rewrite is fully supported (184 rows; reverts wrong products, invented flavours/brands); short_description repairs the 400-char truncation from the product description or drops the fragment, and cuts "Specifications" spill (149 rows); long_description keeps usage text after a bare "Specifications" and drops key-feature bullets that repeat the body (307 rows); 17 no-input rows take text from the same product in another catalogue size, size swapped. Template token-F1: name 0.980→0.992, SD 0.782→0.805, LD 0.736→0.773 (few template rows exercise each rule). Tried and rejected: dropping marketing sentences (they carry facts), merging SD into LD (−0.014), adding spec lists to LD (−0.007), and a Gemini 3.5 flash-lite condensing rewrite (`llm_condense.py`, 2 prompts): token F1 LD 0.733/0.761 and SD 0.757 vs rules 0.773/0.805; a Gemini fact-level judge proxy put LLM LD within noise of the rules (0.837 vs 0.840, 0.827 vs 0.846) and LLM SD clearly worse (0.743 vs 0.814), so v16 keeps the rules. gemini-3.5-flash returned 503s throughout | **0.6527** | **50** |

17 of 20 submissions used as of 2026-11-27 (3 left). v16 text-field rework gained +0.0044 over v15. Leader 0.7417 (Brainiac); 2nd 0.7033; 3rd 0.7032; 4th 0.6956. The default-storage bet (v15) gained +0.0013 over v14, so filling empty fields with category defaults can pay off.
Lesson so far: adding facts explicitly stated in the record raised the score each time, but v13 gained only +0.0004, so small structured additions have hit diminishing returns. The 3 text fields are the likely remaining lever.

## Where things stand (older notes below may be stale)

- **Builds:** v3 → v4 → v5 (cross-catalog) → v8 ("pure gold") → v9 (weight and dimension recovery from unmasked cells) → **v10** (nutrition, pack size and colour recovery).
- **v10:** `scripts/build_v10.py` produced `submissions/submission_v10_nutrition_recovery_crlf_bom.csv` at 2026-11-25 03:12. It's untracked and **probably not submitted yet**.
- **Known public scores:** 0.5347 (the "rank jumper" referenced in `scripts/inspect_current_text.py`) and 0.5969 (mentioned in the draft forum post `scripts/mumu_post.txt`). Which file got which score, and the current rank, are **not recorded**.
- **⚠ Possibly in use:** another Claude session was working here around 03:00 on 2026-11-25. Check it isn't still active before editing the same files.

## Next steps

1. **Start a ledger:** ask the user for the submission history (file, public score, rank), the rank-1 score, the daily limit and the deadline, and add a table here.
2. **Check v10 against v9:** run `src/validator.py` on v10 and diff it against v9. Per CLAUDE.md, run the local F1 harness (`scripts/evaluate_template.py`) to make sure the recovered nutrition keys match the template key names.
3. **Work on the weakest fields:** use per-field local F1 to find them. Descriptions and ingredients usually depend on LLM quality; specs, weight and nutrition can be recovered verbatim.
4. **Ask the user before any Zindi submission.** Commit `build_v10.py` and the v10 CSV only when asked.

## Image extraction (v17, started 2026-11-27)

`product_images/` (gitignored, 1,373 test+template files) is official data not used before v17. Local qwen2.5vl:7b in Ollama is infeasible (vision encoder on CPU, ~150 s/image), so `notebooks/dischem_vlm_colab.ipynb` runs it on the user's Colab. Bundle: Windows `Downloads/dischem_colab/` (syncs to Drive under Computers). Outputs: Drive `My Drive/dischem_results/vlm_{template,test}_qwen7b.jsonl`. Next: score template rows, then build v17 = v16 + image facts. Also replace v16's Gemini-written text (rules allow only open models).


**2026-11-28:** the first run (4-bit on T4) did ~52 s/row (~12 h, over the 3 h rule) and was stopped by the user. Template readings (`cache/vlm_template_qwen7b.jsonl`, 9 rows): net weight mostly right; shade/flavour/fragrance, storage and packaging type need filtering before merge. Replacement: `notebooks/dischem_vlm_fast.ipynb` (L4 full precision, batch 8, compact JSON, 700-token cap, 16-row speed check) writes `*_v2.jsonl`. Loop tested with a fake model only; not yet run on a GPU.

**v17 (2026-11-28): public 0.656817662, rank 49 (+0.0041 over v16), submission eS2MKLye; 18 of 20 used. Private picks: v17 and v16.** the fast run read 840/840 rows on L4 in 85.4 min (2 unparsed loops). `scripts/build_v17.py` adds filtered image facts to v16 structured fields only (empty values, or the default storage line) → `submissions/submission_v17_image_facts_crlf_bom.csv`; schema validation passes. No local judge score: only a by-eye comparison on the 9 template rows with images. Readings: `cache/vlm_{template,test}_qwen7b_v2.jsonl` (copy from `G:\My Drive\dischem_results` with powershell.exe Copy-Item). Open: Gemini text still in v16/v17.

**v18 in progress (2026-11-28):** `notebooks/dischem_vlm_text.ipynb` (in `Downloads/dischem_colab/`, user runs on L4) writes open-model descriptions for the 476 no-text rows → Drive `dischem_results/vlm_text_{template,test}_v1.jsonl`. Copy to `cache/`, then `python3 scripts/build_v18.py --show 20`. Compare the 5 no-text template rows with `template.csv` before recommending an upload.

**v18 built (2026-11-28), not uploaded:** `submissions/submission_v18_open_model_text_crlf_bom.csv` = v17 with new long descriptions on 163 no-text rows (126 also new short); schema validation passes. Only rows with pack facts change, and after the opening sentence only sentences using a pack word are kept. Old vs new: `cache/v18_old_vs_new.csv`. No local score: reviewed by eye on samples; claims not checked against photos. Without photos the model writes generic filler (seen on the template rows). Gemini-derived text remains on the other rows.


**v18 result (2026-11-28): public 0.655751116 (XHQDrJp2), -0.00107 vs v17.** The new image-grounded text did not beat v17's text on the public split. 19 of 20 used, 1 left. Ticked for private: v18 XHQDrJp2 and v17 eS2MKLye (the two best public scores).
