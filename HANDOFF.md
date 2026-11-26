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
| v15 default storage (bet) | `build_v15.py` | v14 + "Store in a cool, dry place." on 213 empty-storage consumables (baby hygiene, vitamins, baby foods, nutrition, personal care, maternity; accessories/chilled/fragrance excluded). NOT evidence-based per record — user approved 2026-11-26 against the CLAUDE.md guardrail; v14 stays the evidence-only fallback | **0.6483** | **52** |
| v16 text fields | `build_v16.py` + `text_v16.py` | v15 + online_name back to the input name unless v15's rewrite is fully supported (184 rows; reverts wrong products, invented flavours/brands); short_description repairs the 400-char truncation from the product description or drops the fragment, and cuts "Specifications" spill (149 rows); long_description keeps usage text after a bare "Specifications" and drops key-feature bullets that repeat the body (307 rows); 17 no-input rows take text from the same product in another catalogue size, size swapped. Template token-F1: name 0.980→0.992, SD 0.782→0.805, LD 0.736→0.773 (few template rows exercise each rule). Tried and rejected: dropping marketing sentences (they carry facts), merging SD into LD (−0.014), adding spec lists to LD (−0.007), and a Gemini 3.5 flash-lite condensing rewrite (`llm_condense.py`, 2 prompts): token F1 LD 0.733/0.761 and SD 0.757 vs rules 0.773/0.805; a Gemini fact-level judge proxy put LLM LD within noise of the rules (0.837 vs 0.840, 0.827 vs 0.846) and LLM SD clearly worse (0.743 vs 0.814), so v16 keeps the rules. gemini-3.5-flash returned 503s throughout | not yet scored | — |

16 of 20 submissions used as of 2026-11-26 (4 left). Leader 0.7417 (Brainiac); 2nd 0.7033; 3rd 0.7032; 4th 0.6956. The default-storage bet (v15) gained +0.0013 over v14, so filling empty fields with category defaults can pay off.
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
