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

**v19 built (2026-11-28), not uploaded:** `scripts/build_v19.py` → `submissions/submission_v19_appended_pack_facts_crlf_bom.csv` = v17 with up to two pack-fact sentences from v18 appended to the long description (rows listed in `cache/v19_added.csv`). All other columns equal v17; schema validation passes. Untested on the leaderboard; could score below v17. This is the last slot (20th); today's daily limit is used.

**Idea for the last slot (2026-11-28, not built): weight/dimensions from similar catalogue products.** `scripts/check_donor_rules.py`. Leave-one-out on `unlabelled_data.csv`, donor = same brand+BMC+name size (A) or same BMC+size (B): dimensions exact 0.51-0.64, within 10% 0.73-0.87; weight exact 0.34-0.42, within 10% 0.80-0.86. Adds about 230 test rows for dimensions, 200 for weight. Catalogue weight is about 1.2x the name's net size. These are estimates, not stated facts: needs the user's approval against the CLAUDE.md guardrail.

**v20 built (2026-11-28), not uploaded; recommended for the last slot over v19:** `scripts/build_v20.py` → `submissions/submission_v20_estimated_weight_dims_crlf_bom.csv` = v17 + estimated weight (192 rows) and dimensions (242 rows) from catalogue donors; nothing overwritten; schema validation passes. ESTIMATES, approved by the user despite the CLAUDE.md omission guardrail. Donors that look like cm/kg entries are excluded. Leave-one-out with the shipped rule: weight exact 0.37 / within 10% 0.82; dimensions exact 0.55 / within 10% 0.76-0.82. Reference rows: 7 of 15 values exact, 11 within 10%.

**Target 0.700 (user, 2026-11-28):** judged unlikely with one slot (needs +0.043). `scripts/check_spec_donors.py` (donor accuracy where the attribute exists): packaging type brand 0.85 / category 0.62 at agreement>=0.8 (64 + 238 empty test rows); recyclable packaging brand 1.00 (84 rows); application area brand 0.90 (10 rows); packaging material category 0.25 (skip). These do not measure whether the reference has the attribute at all. Candidate v21 = v20 + packaging type + brand-level recyclable packaging.

**v21 built (2026-11-28), not uploaded; current choice for the last slot:** `scripts/build_v21.py` → `submissions/submission_v21_estimated_packaging_crlf_bom.csv` = v20 + estimated packaging type (103 rows) and recyclable packaging (24 rows), 120 rows changed, nothing overwritten, schema validation passes. Leave-one-out, correct overall (field present and equal): type brand 0.80 / category 0.58; recyclable 0.69. Reference rows: packaging type 4/4 matched; recyclable 1 estimate, matched. After upload, choose private picks with v17 as the no-estimate option.

## Staff ruling found 2026-11-28: DO NOT submit v20 or v21

Zindi staff (meganomaly), chat threads 36189 and 36114, 17 Nov: do not use `unlabelled_data.csv` to fill a test record merely because a fact appears across sibling rows; never transfer variant-specific facts. v20/v21 (catalogue weight, dimensions, packaging) break this. Also exposed: v16/v17 catalogue size-twin text (up to 17 rows), v15 default storage line (239 rows in v17, not evidence), Gemini text. Thread 36364 (participant answer, not staff): general-knowledge fills fail code review.

**Candidate for the last slot (not built):** a second, targeted pack-image pass (ingredients, storage, weight/dimensions) at higher resolution over all images, merged into v17 where empty.

**Second-pass notebook ready (2026-11-28):** `notebooks/dischem_vlm_pass2.ipynb` (also in `Downloads/dischem_colab/`). One photo per request, ~2 MP (originals are at most 1200 px, so mostly upscaling), targeted prompt; 1,362 test + 11 template photos → Drive `dischem_results/vlm_pass2_{template,test}.jsonl`. Stub-tested only. Next: copy results to `cache/`, compare the template photos with `template.csv`, merge into v17 only where empty (reuse build_v17 filters), report counts before using the last slot.

## Second photo pass result (run on Colab L4, 56 min, all 1,362 test + 11 template photos, 0 unparsed)
- It found about what pass 1 found: ingredients 40 products (pass 1: 40, all the same products), storage 18 (pass 1: 20),
  net weight 34 (pass 1: 32), dimensions 1 (malformed, unused), template photos nothing.
- `scripts/build_v22.py` merges it into v17: only 2 rows change (460515 ingredients, 449284 storage).
  `submissions/submission_v22_second_photo_pass_crlf_bom.csv` validates but is not worth the last slot.
- Conclusion (inference): pass 1 was not mainly limited by resolution or prompt; the missing facts are mostly not
  readable on the supplied photos. Do not spend more compute on re-reading them with this model.
- Suggested use of the last slot (not yet approved): a rules-clean v17 (no default storage line, no catalogue size-twin
  text) to learn its score and have a safe private-leaderboard pick.

## v23 rules-clean build (not uploaded, not committed)
- Tracing the chain showed more contamination than noted above: the base files are Gemini pipeline output, v5 copied
  catalogue sibling values into specifications/nutrition, and some text and facts are hand-written per record
  (`mapped_descriptions.py`, `description_*.py`, `name_variants.py`).
- `scripts/build_clean.py` rebuilds from scratch: record cells, Qwen pack-photo readings, Qwen text for the 476
  no-text rows. No catalogue file, earlier submission, default value or per-record dictionary.
  -> `submissions/submission_v23_clean_record_only_crlf_bom.csv`, schema validation passes.
- Rows filled, v17 -> v23: ingredients 309 -> 112, storage 387 -> 132, variants 745 -> 255, specifications 1062 -> 797,
  weight 263 -> 238, dimensions 88 -> 88, nutrition 44 -> 30. Expect a clearly lower public score; not estimated.
- Possible recovery before using the last slot: an open-model pass that extracts structured fields from each record's
  own name and description (Colab), replacing the lost Gemini/hand-extracted values reproducibly.

**Recovery run ready (not yet run):** `notebooks/dischem_text_extract.ipynb` (also in `Downloads/dischem_colab/`), Qwen2.5-7B-Instruct
(Apache-2.0), text only, L4 -> Drive `dischem_results/text_extract_{template,test}_v1.jsonl`. Stub-tested only. Next: copy to
`cache/`, score the template rows except the two prompt examples (388356, 461017), then
`python3 scripts/build_clean.py --extract cache/text_extract_test_v1.jsonl --out submissions/submission_v24_clean_extract_crlf_bom.csv`
(`merge_extract.py` keeps only values found word for word in the record, in empty keys). Report counts before using the last slot.

## v24 = clean build + text extraction (built, not uploaded, not committed)
- Extraction run on L4: 38.5 min, 14 template + 1,157 test rows, 0 unparsed. Outputs in `cache/text_extract_*_v1.jsonl`.
- `merge_extract.py` also filters: application areas must be body parts (body categories only), materials must name a
  material, size-only variants and size/volume attributes dropped, washing text is not storage.
- `submissions/submission_v24_clean_extract_crlf_bom.csv`, schema validation passes, blocked fields blank.
- Rows filled v17 / v23 / v24: ingredients 309/112/318, storage 387/132/160, variants 745/255/529,
  specifications 1062/797/983, weight 263/238/238, dimensions 88/88/88, nutrition 44/30/30.
- Local token-F1 proxy on 12 template rows (2 used as prompt examples excluded): 0.517 without extraction, 0.536 with
  the unfiltered extraction, 0.539 with the final filters. Tiny sample; the filters were chosen after seeing outputs.
- Recommendation: use the last slot on v24; private picks then v24 and v17 (v17 carries the rule risks listed above).

## v25 = v24 + parser fixes (2026-11-30; built, not uploaded, not committed)
- `scripts/build_v25.py` + `scripts/merge_v25.py` (v24 scripts untouched, v24 rebuilds byte-identical). No new model runs.
  `python3 scripts/build_v25.py --extract cache/text_extract_test_v1.jsonl` ->
  `submissions/submission_v25_parser_fixes_crlf_bom.csv`, schema validation passes.
- Cells changed vs v24: variants 130, specifications 76, ingredients 13, storage 7, weight 2.
- Rows filled v17 / v24 / v25: ingredients 309/318/319, storage 387/160/161, variants 745/529/628,
  specifications 1062/983/995, weight 263/238/240, dimensions 88/88/88, nutrition 44/30/30.
- Local token-F1 on template: 12 rows 0.539 -> 0.540, 14 rows 0.562 -> 0.568. No real evidence either way.
- Storage gap to v17 is mostly the default line: 198 of the rows v17 has and v25 lacks.
- External review claims checked against the files, NOT supported: lost nutrient labels (0 unmapped in test), comma
  decimals (0), lost multiline specs (0 rows differ), category groups missing from v17 lists (none), >60-item
  ingredient cap (0 readings), compound packaging types in the photo readings (none rejected). Photo storage lines
  dropped for "children": 1. Case-insensitive ingredient headings were tried and removed (captured prose and recipes).
  A "g" default for unitless spec weights was not applied (template references leave the unit blank).
- Gross vs net: in unlabelled_data.csv the spec weight equals the name's grams (within 5%) for only 13% of items under
  100 g and 31% of larger ones. Keep the 100 g floor on photo weights; name-derived weights may often be judged wrong.
- Not done: local LLM judge, masked validation set, OCR / larger-model Colab runs.

## Stronger photo-model test (prepared 2026-11-30, not yet run)
- `notebooks/dischem_vlm_probe.ipynb` (also in `Downloads/dischem_colab/`): 9 template + 40 test products (random, seed 7,
  consumable/beauty categories, >= 2 photos). Qwen3-VL-8B-Instruct (full precision) and Qwen3-VL-32B-Instruct (4-bit), both
  public and Apache-2.0 on their model cards; same prompt as the 7B run, up to 4 photos at about 2 MP. L4.
  Output: Drive `dischem_results/vlm_probe_qwen3vl_{8b,32b}.jsonl`. Stub-tested only; memory and speed unknown.
- After the run: copy both files to `cache/`, `python3 scripts/score_vlm_probe.py --list`, check values against photos.
- Decide before looking: do a full run only if a model gives clearly more photo-verified facts than the 7B (about 25% more
  across ingredients, storage, nutrition and dimensions) and the whole pipeline still fits in 3 h. Only 840 test products
  have photos; with about an hour of text steps, the photo stage must stay under roughly 8 s per product.
- 2026-12-04: not run. An attempt on T4 stopped at the GPU check; L4 is unavailable because the Colab account shows
  0 compute units (Pro last billed 2026-11-26, so new monthly units probably arrive after the 2026-12-14 deadline).
  Needs units bought by the user, or drop the test and use v25.

### Result (run 2026-12-04, RunPod RTX 3090 24 GB, one GPU; pod deleted; about $0.65)
- Readings: `cache/vlm_probe_qwen3vl_{8b,32b}.jsonl` (49 products each), comparison in `cache/vlm_probe_compare.txt`.
- 8B: mean 9.8 s/product (median 5.7), 840 products about 137 min, 3 unparsed, peak 20.5 GB. Test products: fewer
  ingredient values than the 7B (84 vs 113), nutrition 17 vs 0.
- 32B 4-bit: mean 25.4 s/product, 840 products about 356 min (over the 3 h cap), 1 unparsed, peak 24.3 GB as reported.
  Test products: ingredients 144 values on 14 products (7B 113 on 10), nutrition 90 vs 0, weight 15 vs 20.
- By the rule set beforehand, neither qualifies for a full run (8B: not enough more facts; 32B: too slow).
- Spot check of one product (177625, ingredient list) against the photo: 32B 13 of 14 right, 8B about 11 of 14, the
  current 7B much worse (several names not printed on the pack). Only one product checked.
- Untested option: re-read with 32B only the 114 test products where the 7B found ingredients/storage/nutrition
  (about 38 s each on text-heavy packs, about 75 min on a 3090). Whole pipeline would be close to the 3 h cap.
  32B also errs (e.g. 431770 puts percentages under per_100g).
- Download note: on that host single HF streams were 0.7 MB/s and hf_transfer/xet stalled; `aria2c -x16` worked.

## Kaggle re-read prepared (2026-12-05, to be run; not yet run)
- 32B 4-bit does not fit one 16 GB T4 (24.3 GB peak on the 3090) and splitting over two GPUs breaks the one-GPU rule, so
  the Kaggle run uses Qwen3-VL-8B in 4-bit on the second T4 only. Memory, speed and accuracy of that setup are untested.
- `scripts/build_kaggle_reread.py <windows user>` builds `notebooks/dischem_kaggle_reread.ipynb` and, in
  `Downloads/dischem_kaggle/`, the notebook plus `dischem_reread_data.zip` (114 products, 214 photos; keep the dataset private).
- Output: `vlm_reread_8b4bit.jsonl` → copy to `cache/`. Compare the 11 products also read by the 32B, and check some
  against photos, before replacing any 7B facts (8B full precision made errors too: about 11/14 on the one checked).

## v26 = v25 + 32B re-read of 114 text-heavy products (2026-12-05, not uploaded)
- Run: RunPod RTX 3090, `scripts/reread_32b_pod.sh` / `scripts/reread_32b_pod.py` (data: the zip from
  `build_kaggle_reread.py`). 114 products, 65 min, mean 33.6 s, 2 unparsed, 21 with shrunk photos. Pod deleted;
  RunPod balance $1.75. Results `cache/vlm_reread_32b.jsonl`.
- Build: `python3 scripts/merge_reread_facts.py` then `python3 scripts/build_v26.py --extract
  cache/text_extract_test_v1.jsonl --facts cache/vlm_test_merged_32b.jsonl` → `submissions/submission_v26_reread32b_crlf_bom.csv`.
- vs v25: ingredients 42 cells, storage 18, nutrition 9 new tables (139 values, from photos, reference keys only),
  long_description 1. Schema validation passed; no blocked field filled (matched by id).
- Photo checks: ingredients on 4 random products (32B equal or better; Avène 7B largely garbage), nutrition on 2
  products (match). Not checked: the rest. No score estimate.
- 7B-only ingredient lists dropped on about 26 products, mostly front-of-pack slogans.
- Rule risk: 7B photo pass 85 min (L4) + this 65 min (3090) + text stages 38.5 min and more exceed 3 h on the measured
  mixed hardware; no end-to-end run on one card.
- Kaggle: private dataset `sohaibashah/dischem-reread` was uploaded but no notebook ran (2 GPU slots full); it can be
  deleted. The secondary accounts were not used.
