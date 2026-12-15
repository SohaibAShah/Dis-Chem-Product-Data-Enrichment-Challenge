"""How well do similar catalogue products predict packaging, storage and ingredient fields?"""
import collections, json, re, sys
import pandas as pd
r = lambda p: pd.read_csv(p, keep_default_na=False, encoding="utf-8-sig")
v = r("submissions/submission_v20_estimated_weight_dims_crlf_bom.csv").set_index("article_id")
t = r("Test_Masked.csv").set_index("record_id")
u = r("unlabelled_data.csv")
spec = lambda h: {a.strip().lower(): b.strip().lower() for a, b in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", h) if b.strip() and "MASKED" not in b}
tok = lambda n: set(re.findall(r"[a-z]+", n.lower()))
jac = lambda a, b: len(a & b) / len(a | b)
U = [(x.record_id, tok(x["Product Name"]), x.T_BRAND, x.T_BMC, spec(x.Specifications)) for _, x in u.iterrows()]
J = lambda s: json.loads(s) if s not in ("", "null") else {}
have = {"packaging type": lambda i: bool(J(v.at[i, "product_specifications"]).get("packaging_type")),
        "packaging material": lambda i: bool(J(v.at[i, "product_specifications"]).get("packaging_material")),
        "recyclable packaging": lambda i: "recyclable" in v.at[i, "product_specifications"],
        "application area": lambda i: bool(J(v.at[i, "product_specifications"]).get("application_area"))}
for attr, filled in have.items():
    brand, bmc = collections.defaultdict(list), collections.defaultdict(list)
    for d in U:
        if attr in d[4]:
            brand[d[2], d[3]].append(d); bmc[d[3]].append(d)
    def predict(rid, name, b, c):
        o = [d for d in brand.get((b, c), []) if d[0] != rid]; tier = "brand"
        if not o:
            o = [d for d in bmc.get(c, []) if d[0] != rid]; tier = "category"
        if not o:
            return None
        near = sorted(o, key=lambda d: -jac(name, d[1]))[:5]
        vals = [d[4][attr] for d in near]
        top = max(vals, key=vals.count)
        return top, vals.count(top) / len(vals), tier
    stats = collections.defaultdict(lambda: [0, 0])
    for d in U:
        if attr in d[4] and (p := predict(d[0], d[1], d[2], d[3])):
            for th in (0, .8):
                if p[1] >= th:
                    stats[p[2], th][0] += 1; stats[p[2], th][1] += p[0] == d[4][attr]
    cov = collections.Counter()
    for i in v.index:
        if not filled(i) and (p := predict(i, tok(t.at[i, "Product Name"]), t.at[i, "T_BRAND"], t.at[i, "T_BMC"])):
            for th in (0, .8):
                cov[p[2], th] += p[1] >= th
    for k in sorted(stats):
        print(f"{attr:22} {k[0]:8} agreement>={k[1]}: exact {stats[k][1]/stats[k][0]:.2f} (n={stats[k][0]}) | empty test rows covered {cov[k]}")
dn = t.do_not_predict_fields
for c in ("ingredient_information", "storage_instructions", "variant_attributes"):
    e = v[c].isin(["", "[]", "null"]) & ~dn.reindex(v.index).str.contains(c)
    print(c, "empty and allowed:", int(e.sum()), t.loc[v.index[e]].category_group.value_counts().head(5).to_dict())
# size twins: same name without its size
free = lambda n: " ".join(re.findall(r"[a-z0-9]+", re.sub(r"\d+(?:[.,]\d+)?\s?(?:kg|g|ml|l|'s|pack|tablets|capsules)\b", "", n.lower())))
tw = collections.defaultdict(list)
for _, x in u.iterrows():
    tw[free(x["Product Name"])].append(x)
m = [i for i in v.index if free(t.at[i, "Product Name"]) in tw]
print("test rows with a size twin:", len(m), "| twin text mentions ingredients:",
      sum(any("ingredient" in (x["Product Description"]).lower() for x in tw[free(t.at[i, "Product Name"])]) for i in m))
