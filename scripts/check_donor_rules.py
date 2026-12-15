import pandas as pd, json, re, collections
r=lambda p:pd.read_csv(p,keep_default_na=False,encoding="utf-8-sig")
v=r("submissions/submission_v17_image_facts_crlf_bom.csv").set_index("article_id"); t=r("Test_Masked.csv").set_index("record_id"); u=r("unlabelled_data.csv")
ew=v.weight.map(lambda s: not (s not in("","null") and json.loads(s).get("value")))
ed=v.dimensions.map(lambda s: not (s not in("","null") and any(json.loads(s).get(k) for k in("height","width","depth"))))
print("empty weight",ew.sum(),"empty dims",ed.sum())
# 1 weight from name
unit=collections.Counter()
for i in v.index[ew]:
    m=re.findall(r"(\d+(?:[.,]\d+)?)\s?(kg|g|ml|l)\b",t.at[i,"Product Name"],re.I)
    if m: unit[m[-1][1].lower()]+=1
print("empty weight but size in name",unit)
# 2 catalogue siblings
def spec(h):
    return {a.strip().lower():b.strip() for a,b in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>",h) if b.strip() and "MASKED" not in b}
norm=lambda n:" ".join(re.findall(r"[a-z0-9]+",n.lower()))
exact=collections.defaultdict(list)
byk=collections.defaultdict(list)
def key(row):
    m=re.findall(r"(\d+(?:[.,]\d+)?)\s?(kg|g|ml|l)\b",row["Product Name"],re.I)
    return (row["T_BRAND"],row["T_BMC"],m[-1][0]+m[-1][1].lower()) if m and row["T_BRAND"] else None
for _,x in u.iterrows():
    s=spec(x.Specifications)
    exact[norm(x["Product Name"])].append(s)
    k=key(x)
    if k: byk[k].append((x["Product Name"],s))
def jac(a,b):
    a,b=set(norm(a).split()),set(norm(b).split()); return len(a&b)/len(a|b)
for label,mask,keys in (("weight",ew,["weight"]),("dims",ed,["height","width","depth"])):
    ex=sib=sib6=0
    for i in v.index[mask]:
        n=t.at[i,"Product Name"]
        if any(any(k in s for k in keys) for s in exact.get(norm(n),[])): ex+=1; continue
        k=key(t.loc[i])
        c=[(jac(n,m),s) for m,s in byk.get(k,[]) if any(q in s for q in keys)] if k else []
        if c:
            sib+=max(c,key=lambda z:z[0])[0]>=0.5; sib6+=max(c,key=lambda z:z[0])[0]>=0.7
    print(label,"exact-name donor",ex,"| same brand+category+size sibling j>=.5:",sib,"j>=.7:",sib6)
# accuracy of the sibling rule, tested inside the catalogue
for keys in (["weight"],["height"],["width"],["depth"]):
    for th in (0.5,0.7):
        n=hit=close=0
        for k,rows in byk.items():
            rows=[(m,s) for m,s in rows if keys[0] in s]
            for a,(m,s) in enumerate(rows):
                c=[(jac(m,m2),s2) for b,(m2,s2) in enumerate(rows) if b!=a]
                if not c: continue
                j,s2=max(c,key=lambda z:z[0])
                if j<th: continue
                try: x,y=float(s[keys[0]].replace(",",".")),float(s2[keys[0]].replace(",","."))
                except: continue
                n+=1; hit+=x==y; close+=abs(x-y)<=0.05*max(x,1e-9)
        print(keys[0],"th",th,"pairs",n,"exact",round(hit/max(n,1),2),"within5%",round(close/max(n,1),2))
# 3 gaps in other fields
dn=t.do_not_predict_fields
for c in ["ingredient_information","storage_instructions"]:
    e=v[c].isin(["","[]","null"]) & ~dn.reindex(v.index).str.contains(c)
    print(c,"empty and allowed:",e.sum(), "| exact-name catalogue donor has text:",0)

print("\n##### donor rules, leave-one-out on catalogue, coverage on empty test rows")
def num(x):
    try: return float(x.replace(",","."))
    except: return None
def size(n):
    m=re.findall(r"(\d+(?:[.,]\d+)?)\s?(kg|g|ml|l)\b",n,re.I)
    if not m: return None
    x,q=float(m[-1][0].replace(",",".")),m[-1][1].lower()
    return (x*1000 if q in("kg","l") else x, "ml" if q in("ml","l") else "g")
U=[(x["Product Name"],x.T_BRAND,x.T_BMC,size(x["Product Name"]),spec(x.Specifications)) for _,x in u.iterrows()]
tiers={"A brand+bmc+size":lambda n,b,c,s:(b,c,s) if b and s else None,
       "B bmc+size":lambda n,b,c,s:(c,s) if s else None,
       "C brand+bmc (no size in name)":lambda n,b,c,s:(b,c) if b and not s else None}
for field,mask in (("weight",ew),("height",ed),("width",ed),("depth",ed)):
    done=set()
    for tn,fk in tiers.items():
        g=collections.defaultdict(list)
        for i,(n,b,c,s,sp) in enumerate(U):
            y=num(sp.get(field,"")); k=fk(n,b,c,s)
            if y is not None and k: g[k].append((i,n,y))
        def pick(rows,n): # most similar name
            return max(rows,key=lambda z:jac(n,z[1]))[2]
        cnt=ex=c10=0
        for k,rows in g.items():
            for z in rows:
                o=[w for w in rows if w[0]!=z[0]]
                if not o: continue
                p=pick(o,z[1]); cnt+=1; ex+=p==z[2]; c10+=abs(p-z[2])<=0.1*abs(z[2])
        cov=[i for i in v.index[mask] if i not in done and (k:=fk(t.at[i,"Product Name"],t.at[i,"T_BRAND"],t.at[i,"T_BMC"],size(t.at[i,"Product Name"]))) in g]
        done|=set(cov)
        print(f"{field:6} {tn:30} exact {ex/max(cnt,1):.2f} within10% {c10/max(cnt,1):.2f} (n={cnt}) | new test rows {len(cov)}")
# weight vs the size in the name
for q in ("g","ml"):
    rat=[num(sp["weight"])/s[0] for n,b,c,s,sp in U if s and s[1]==q and num(sp.get("weight","")) and s[0]>0]
    import statistics as st
    print(q,"n",len(rat),"weight==size",round(sum(abs(x-1)<1e-6 for x in rat)/len(rat),2),"within10%",round(sum(abs(x-1)<=.1 for x in rat)/len(rat),2),"median ratio",round(st.median(rat),2))
print("catalogue weight examples",[sp["weight"] for *_,sp in U if "weight" in sp][:15])
# what v17 already puts in
print("v17 weight samples",v.weight[~ew].sample(8,random_state=0).tolist())
print("\n##### template check (tiers A then B), reference vs donor")
ref=r("template.csv").set_index("article_id"); inp=r("template_input.csv").set_index("record_id")
for i in ref.index:
    x=inp.loc[i]; n=x["Product Name"]; s=size(n)
    for field in ("weight","height","width","depth"):
        rv=json.loads(ref.at[i,"weight" if field=="weight" else "dimensions"] or "null") or {}
        truth=rv.get("value" if field=="weight" else field,"")
        if not truth: continue
        for tn in ("A","B"):
            c=[(jac(n,m),num(sp[field])) for m,b,c_,s_,sp in U if s and s_==s and c_==x.T_BMC and (tn=="B" or b==x.T_BRAND) and num(sp.get(field,""))]
            if c: print(i,field,"ref",truth,"donor",max(c,key=lambda z:z[0])[1],tn); break
