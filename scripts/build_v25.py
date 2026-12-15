"""V25: v24 plus general fixes to the record parsers. Same sources as v23/v24, no new model runs.

Changes from v24:
  - "net weight" / "net mass" specification rows fill weight, "volume" fills pack size;
  - pack size also read from "200 gram (g)" specification values and "60's" in the name;
  - colour, flavour, scent, stage, size and SPF words in the product name fill variant keys that
    are still empty after the extraction;
  - looser matching of extracted ingredients, storage and variants (merge_v25.py).

Usage: python3 scripts/build_v25.py --extract cache/text_extract_test_v1.jsonl [other build_clean options]
"""
import json
import re
import sys

sys.path.append(".")
sys.path.append("scripts")
import build_clean as base
import merge_v25
from build_v10 import parse_serving, split_qty
from build_v17 import FOOD, SCENTED, SHADED, unique

COLOURS = (r"black|white|grey|gray|silver|red|blue|navy|green|teal|yellow|orange|pink|purple|lilac|brown|beige|"
           r"cream|nude|ivory|charcoal|turquoise|peach|coral|maroon|khaki|taupe|transparent|assorted")
ONE = rf"(?:(?:light|dark|deep|matt|rose)\s+)?(?:{COLOURS})"
SHADE_RX = re.compile(rf"\b{ONE}(?:\s*(?:/|&|\band\b)\s*{ONE})*$", re.I)
FLAVOURS = (r"vanilla|chocolate|choc chip|strawberry|banana|orange|cherry|blueberry|blue raspberry|raspberry|berry|"
            r"mango|apple|peach|lemon|lime|mint|peppermint|caramel|coconut|honey|chamomile|rooibos|ginger|turmeric|"
            r"cinnamon|coffee|cookies and cream|fruit punch|watermelon|pineapple|granadilla|macadamia|cashew|almond|"
            r"peanut|chilli|fennel|cucumber|tropical|unflavoured|original")
SCENTS = (r"lavender|rose|jasmine|chamomile|eucalyptus|citrus|vanilla|coconut|lemon|lime|mango|peach|strawberry|"
          r"apple|orchid|pomegranate|aloe vera|shea butter|ocean|mountain air")
STAGE = [r"\bstage \d\b", r"\bsize \d\b", r"\bspf ?\d+\+?", r"\b\d+[ -]in[ -]1\b", r"\b(?:\d+\s?-\s?)?\d+\+? ?months?\+?",
         r"\bnewborn\b", r"\bextra[ -](?:soft|large|small|strong)\b", r"\b(?:boy|girl)s?\b",
         r"\b(?:unsweetened|sugar[ -]free|water[ -]based|tinted|waterproof)\b"]


def structured(src, spec):
    spec = dict(spec)
    for k in ("net weight", "net mass"):
        m = re.match(r"\s*([\d.]+)\s*(kg|g|grams?)\s*$", spec.get(k, ""), re.I)
        if m:
            spec.setdefault("weight", f"{m.group(1)} {'kg' if m.group(2).lower() == 'kg' else 'g'}")
    volume = re.sub(r"millilitres?", "ml", spec.get("volume", ""), flags=re.I)
    if split_qty(volume):
        spec.setdefault("pack size", volume)
    values = old_structured(src, spec)
    # "200 gram (g)" and "90 Pack (pk)" in the specification, and counts written as "60's" in the name
    pack = values["product_specifications"]["pack_size"]
    stated = parse_serving(spec.get("pack size"))
    counts = re.findall(r"\b(\d+)\s?'s\b", src["Product Name"], re.I)
    if not pack["value"] and stated:
        pack.update(stated)
    elif not pack["value"] and len(counts) == 1 and not re.search(r"\d\s*x\s*\d", src["Product Name"], re.I):
        pack.update(value=counts[0], unit="pack")
    return values


def name_variants(src, variants):
    """Fill variant keys still empty after the record parsers and the extraction from the product name."""
    name = src["Product Name"]
    brand = str(src["T_BRAND"]).lower()
    bare = re.sub(re.escape(brand), " ", name, flags=re.I) if brand != "nan" else name
    group = src["category_group"]
    where = f"{src['T_CATEGORY']} {src['T_DEPARTMENT']}".lower()

    def add(key, found):
        used = {v.lower() for values in variants.values() for v in values}
        found = [x for x in unique(found) if x.lower() not in used]
        if found and not variants[key]:
            variants[key] = found[:3]

    plain = re.search(r"fragrance[ -]free|unscented", name, re.I)
    if plain:
        add("fragrance", [plain.group(0)])
    if group in FOOD or re.search(base.FLAVOURED, where) or re.search(r"tooth|mouth|\blip", name, re.I):
        add("flavour", [x.title() for x in re.findall(rf"\b(?:{FLAVOURS})\b", bare, re.I)])
    elif group in SCENTED:
        add("fragrance", [x.title() for x in re.findall(rf"\b(?:{SCENTS})\b", bare, re.I)])
    if group in SHADED:
        m = SHADE_RX.search(bare.strip())
        if m:
            add("shade", [x.strip().title() for x in re.split(r"\s*(?:/|&|\band\b)\s*", m.group(0), flags=re.I)])
    add("other", [m.group(0) for rx in STAGE for m in re.finditer(rx, bare, re.I)])


def merge(row, src, out):
    added = merge_v25.merge(row, src, out)
    variants = json.loads(row["variant_attributes"])
    name_variants(src, variants)
    row["variant_attributes"] = json.dumps(variants, ensure_ascii=False)
    return added


old_structured = base.structured
base.structured, base.merge = structured, merge
base.OUT = "submissions/submission_v25_parser_fixes_crlf_bom.csv"

if __name__ == "__main__":
    base.main()
