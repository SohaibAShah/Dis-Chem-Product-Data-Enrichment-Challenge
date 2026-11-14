import os
import json
import re
import time
import pandas as pd
from typing import Dict, Any, List, Optional
from google import genai
from google.genai import types

from src.retrieval import CatalogRetriever
from src.validator import serialize_cell

SYSTEM_PROMPT = """You are an expert product data enrichment AI for Dis-Chem Pharmacies.
Your task is to enrich, validate, and standardize partially completed product records into a predefined structured JSON format.

CRITICAL GUARDRAILS & CONTENT RULES:
1. Evidence comes first: Rely strictly on the supplied product information, brand context, and unmasked details. Do NOT invent, assume, or hallucinate facts.
2. "An accurate omission is better than a plausible invention": If a specification, attribute, dimension, or detail is not explicitly supported by the product text or metadata, leave it as null/empty. Unjustified additions are penalized heavily as False Positives.
3. do_not_predict_fields: If a field name is listed in do_not_predict_fields, you MUST output null for that field.
4. online_name: Customer-facing product name. Start with the brand and include material variant, size or quantity. Use proper title casing (e.g. 'Purity' instead of 'PURITY').
5. short_description: Concise 1-2 sentence summary of what the product is or does. Avoid bullets and do not repeat it as the opening of long_description.
6. long_description: Starts with the full product name and what it is or is for. Add only useful supported details.
7. ingredient_information: A JSON array of string ingredient/allergen names (e.g. ["Milk."], ["vitamin e"]). If absent or in do_not_predict_fields, output null.
8. storage_instructions: A JSON array of storage condition strings (e.g. ["Store below 25°C in a cool, dry place."]). If absent or in do_not_predict_fields, output null.
9. variant_attributes: A JSON object with EXACTLY 4 keys: "shade", "flavour", "fragrance", "other". Each value MUST be an array of strings:
   - "shade": colors/shades (e.g. ["Blue And White"], ["Deep Black"], ["Rose"])
   - "flavour": individual distinct flavors (e.g. ["Banana", "Mixed Berries", "Apple"], ["mild peppery flavour"])
   - "fragrance": scents/perfume lines (e.g. ["Chill Zone"], ["delicate floral scent"], ["fragrance-free"])
   - "other": other variant descriptors (e.g. ["blue whale theme"])
10. product_specifications: A JSON object with required keys:
    - "pack_size": {"value": string, "unit": string} (e.g. {"value": "110", "unit": "millilitre (ml)"}, {"value": "4", "unit": "pack"})
    - "application_area": array of strings (e.g. ["Face", "Cheeks"], ["Body"])
    - "packaging_type": string (e.g. "Pouch", "Bottle", "Box", "Jar", "Bag", "Tub")
    - "packaging_material": array of strings (e.g. ["Glass", "Plastic", "Paper"])
    - "other": array of objects with "attribute" and "value" strings (e.g. [{"attribute": "certification", "value": "Halaal"}])
11. weight: {"value": string, "unit": string}. Only record if explicitly stated in text or specs table. Otherwise null.
12. dimensions: {"height": string, "width": string, "depth": string, "unit": string}. Record known dimensions from text or specs. Otherwise null.
13. nutritional_information: {"serving_size": {"value": string, "unit": string}, "per_100g": {nutrient_name: number}, "per_serving": {nutrient_name: number}}.
    Use standard snake_case nutrient names: "energy_kj", "carbohydrate_g", "total_sugar_g", "dietary_fibre_g", "total_fat_g", "saturated_fat_g", "protein_g", "sodium_mg".
    If absent or in do_not_predict_fields, output null.
"""

MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash"]

def parse_html_table(html_str: Any) -> Dict[str, str]:
    if pd.isna(html_str) or not str(html_str).strip() or "<table" not in str(html_str).lower():
        return {}
    pairs = re.findall(r"<td>(.*?)</td>\s*<td>(.*?)</td>", str(html_str), re.IGNORECASE | re.DOTALL)
    result = {}
    for k, v in pairs:
        k_clean = re.sub(r"<.*?>", "", k).strip()
        v_clean = re.sub(r"<.*?>", "", v).strip()
        if v_clean and "[MASKED]" not in v_clean:
            result[k_clean] = v_clean
    return result

def parse_serving_size(raw_str: str) -> Dict[str, str]:
    if not raw_str or pd.isna(raw_str):
        return {"value": "", "unit": ""}
    m = re.search(r"(\d+(?:\.\d+)?)\s*(.*)", str(raw_str).strip().rstrip(")"))
    if m:
        return {"value": m.group(1), "unit": m.group(2).strip().rstrip("(")}
    return {"value": str(raw_str).strip(), "unit": ""}

class EnrichmentPipeline:
    def __init__(self, api_key: Optional[str] = None):
        if not api_key:
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                bashrc_path = os.path.expanduser("~/.bashrc")
                if os.path.exists(bashrc_path):
                    with open(bashrc_path) as f:
                        for line in f:
                            if line.startswith("export GEMINI_API_KEY="):
                                api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                                break
        self.client = genai.Client(api_key=api_key)
        self.retriever = CatalogRetriever()

    def _call_llm_with_retry(self, contents: list, max_retries: int = 4) -> Dict[str, Any]:
        for attempt in range(max_retries):
            model_to_use = MODELS[attempt % len(MODELS)]
            try:
                res = self.client.models.generate_content(
                    model=model_to_use,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.0
                    )
                )
                parsed = json.loads(res.text)
                if isinstance(parsed, list):
                    parsed = parsed[0] if len(parsed) > 0 and isinstance(parsed[0], dict) else {}
                return parsed
            except Exception as e:
                err_msg = str(e)
                wait_time = (2 ** attempt) + 1
                print(f"  [Attempt {attempt+1}/{max_retries} with {model_to_use}] API error: {err_msg[:80]}... Waiting {wait_time}s")
                time.sleep(wait_time)
        raise RuntimeError(f"All {max_retries} attempts failed.")

    def enrich_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        rec_id = int(record.get("record_id", record.get("article_id", 0)))
        brand = str(record.get("T_BRAND", "") or "")
        category = str(record.get("T_CATEGORY", "") or "")
        group = str(record.get("category_group", "") or "")
        
        # 1. Parse do_not_predict_fields
        dnp_raw = record.get("do_not_predict_fields")
        dnp_list = []
        if pd.notna(dnp_raw) and dnp_raw:
            try:
                dnp_list = json.loads(dnp_raw) if isinstance(dnp_raw, str) else dnp_raw
            except Exception:
                dnp_list = []

        # 2. Parse unmasked HTML table specs
        unmasked_specs = parse_html_table(record.get("Specifications"))
        unmasked_specs_summary = json.dumps(unmasked_specs) if unmasked_specs else "None"

        # 3. Retrieve reference exemplars from catalog
        exemplars = self.retriever.retrieve_similar(brand=brand, category=category, group=group, k=2)
        exemplars_text = ""
        for ex in exemplars:
            exemplars_text += f"\n- Exemplar ID {ex['record_id']} ({ex['Product Name']}):\n"
            if pd.notna(ex['Specifications']):
                exemplars_text += f"  Specs: {str(ex['Specifications'])[:200]}\n"
            if pd.notna(ex['Short Description']):
                exemplars_text += f"  Short Desc: {str(ex['Short Description'])[:150]}\n"

        prompt = f"""Input Product Record:
- article_id: {rec_id}
- category_group: {record.get('category_group')}
- Product Name: {record.get('Product Name')}
- Short Description: {record.get('Short Description')}
- Product Description: {record.get('Product Description')}
- Nutritional Information: {record.get('Nutritional Information')}
- Raw Specifications: {record.get('Specifications')}
- Unmasked Extracted Specs: {unmasked_specs_summary}
- T_DEPARTMENT: {record.get('T_DEPARTMENT')}
- T_CATEGORY: {record.get('T_CATEGORY')}
- T_BMC: {record.get('T_BMC')}
- T_BRAND: {record.get('T_BRAND')}
- T_ARTICLE_CATEGORY: {record.get('T_ARTICLE_CATEGORY')}
- T_WEIGHT_UNIT: {record.get('T_WEIGHT_UNIT')}
- VOLUME: {record.get('VOLUME')}
- T_VOLUME_UNIT: {record.get('T_VOLUME_UNIT')}
- do_not_predict_fields: {json.dumps(dnp_list)}

Reference Catalog Context:
{exemplars_text}

Generate the enriched JSON object adhering strictly to all guardrails:
"""

        try:
            data = self._call_llm_with_retry([SYSTEM_PROMPT, prompt])
        except Exception as e:
            print(f"Error calling LLM for ID {rec_id}: {e}")
            data = {
                "article_id": rec_id,
                "online_name": str(record.get("Product Name", "")),
                "short_description": str(record.get("Short Description", "") if pd.notna(record.get("Short Description")) else ""),
                "long_description": str(record.get("Product Description", "") if pd.notna(record.get("Product Description")) else "")
            }

        # 4. Post-processing deterministic anchors from unmasked specs
        if unmasked_specs:
            # Weight anchor
            if "Weight" in unmasked_specs and "weight" not in dnp_list:
                curr_w = data.get("weight") or {}
                if not isinstance(curr_w, dict): curr_w = {}
                w_val = unmasked_specs["Weight"]
                curr_w["value"] = curr_w.get("value") or w_val
                if not curr_w.get("unit"):
                    curr_w["unit"] = ""
                data["weight"] = curr_w

            # Dimensions anchor
            dim_keys = [k for k in ["Height", "Width", "Depth"] if k in unmasked_specs]
            if dim_keys and "dimensions" not in dnp_list:
                curr_d = data.get("dimensions") or {}
                if not isinstance(curr_d, dict): curr_d = {}
                for dk in ["Height", "Width", "Depth"]:
                    if dk in unmasked_specs:
                        curr_d[dk.lower()] = unmasked_specs[dk]
                    elif dk.lower() not in curr_d:
                        curr_d[dk.lower()] = ""
                if not curr_d.get("unit"):
                    curr_d["unit"] = ""
                data["dimensions"] = curr_d

            # Packaging type anchor
            if "Packaging Type" in unmasked_specs and "product_specifications" not in dnp_list:
                curr_ps = data.get("product_specifications") or {}
                if isinstance(curr_ps, dict):
                    if not curr_ps.get("packaging_type"):
                        curr_ps["packaging_type"] = unmasked_specs["Packaging Type"]
                    data["product_specifications"] = curr_ps

        # Hard guardrail enforcement: zero out any do_not_predict_fields
        for field in dnp_list:
            if field in data:
                data[field] = None

        # Clean empty structured dicts to None
        weight_obj = data.get("weight")
        if isinstance(weight_obj, dict) and not str(weight_obj.get("value", "")).strip():
            weight_obj = None

        dim_obj = data.get("dimensions")
        if isinstance(dim_obj, dict) and not any(str(dim_obj.get(k, "")).strip() for k in ["height", "width", "depth"]):
            dim_obj = None

        nutr_obj = data.get("nutritional_information")
        if isinstance(nutr_obj, dict) and not nutr_obj.get("per_100g") and not nutr_obj.get("per_serving"):
            nutr_obj = None

        var_obj = data.get("variant_attributes")
        if isinstance(var_obj, dict) and not any(var_obj.get(k) for k in ["shade", "flavour", "fragrance", "other"]):
            var_obj = None

        # Guarantee article_id
        data["article_id"] = rec_id

        # Format and serialize cells
        result_row = {
            "article_id": rec_id,
            "online_name": data.get("online_name", str(record.get("Product Name", ""))),
            "short_description": data.get("short_description", ""),
            "long_description": data.get("long_description", ""),
            "ingredient_information": serialize_cell(data.get("ingredient_information")),
            "storage_instructions": serialize_cell(data.get("storage_instructions")),
            "variant_attributes": serialize_cell(var_obj),
            "product_specifications": serialize_cell(data.get("product_specifications")),
            "weight": serialize_cell(weight_obj),
            "dimensions": serialize_cell(dim_obj),
            "nutritional_information": serialize_cell(nutr_obj)
        }

        # Final check: if in dnp_list, ensure cell is None (empty cell in CSV)
        for field in dnp_list:
            if field in result_row:
                result_row[field] = None

        return result_row
