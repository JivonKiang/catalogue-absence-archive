# -*- coding: utf-8 -*-
"""P3'-c 扩源 join：SDGCODCOMPLETENESS + WHS10_9 ICD 质量 + NCD_CCS_PBCR + WB 人口(30-69) + WB GDP
→ 主表加列：cod_completeness / icd_quality / pbcr_policy / pop3069 / abs_deaths3069 / gdp_total
输出 02_clean_data/master_v2_by_country.csv（185 行）
"""
import csv, json, os, collections

PROJ = r"D:\20260905 biomni cancer epidemiology"
TB = os.path.join(PROJ, "17_TripleBurden_20261201")
RAW = os.path.join(TB, "01_raw_data")
CLEAN = os.path.join(TB, "02_clean_data")
MAPF = os.path.join(PROJ, "02_JAMA_Oncology_Final_Submission_20260921", "07_Revised_Analysis_20261018", "inputs", "who_country_to_iso3_m49.csv")
mp = {r["who_country_name"]: r["iso3"] for r in csv.DictReader(open(MAPF, encoding="utf-8"))}
mp.update({'New Caledonia': 'NCL', 'Bolivia (Plurinational State of)': 'BOL', 'Cabo Verde': 'CPV',
           "Côte d’Ivoire": 'CIV', "Democratic People's Republic of Korea": 'PRK',
           'French Polynesia': 'PYF', 'Guam': 'GUM', 'Libya': 'LBY', 'Réunion': 'REU',
           'State of Palestine': 'PSE', 'Timor-Leste': 'TLS', 'Venezuela (Bolivarian Republic of)': 'VEN'})

def load_gho(fn):
    d = json.load(open(os.path.join(RAW, fn), encoding="utf-8"))
    return d.get("value", []) if isinstance(d, dict) else d

# ---- 1) SDGCODCOMPLETENESS：取每国最新年 ----
cod = {}
for r in load_gho("gho_SDGCODCOMPLETENESS.json"):
    if r.get("SpatialDimType") != "COUNTRY" or r.get("NumericValue") is None:
        continue
    iso = r["SpatialDim"]; yr = r["TimeDim"]; v = r["NumericValue"]
    if iso not in cod or yr > cod[iso][0]:
        cod[iso] = (yr, v)
print("COD completeness countries:", len(cod))

# ---- 2) WHS10_9 ICD 质量：每国最新 ----
icd = {}
for r in load_gho("gho_WHS10_9_icd_quality.json"):
    if r.get("SpatialDimType") != "COUNTRY" or r.get("NumericValue") is None:
        continue
    iso = r["SpatialDim"]; yr = r["TimeDim"]; v = r["NumericValue"]
    if iso not in icd or yr > icd[iso][0]:
        icd[iso] = (yr, v)
print("ICD quality countries:", len(icd))

# ---- 3) NCD_CCS_PBCR：2021 政策存在性 ----
pbcr = {}
for r in load_gho("gho_NCD_CCS_PBCR.json"):
    if r.get("SpatialDimType") != "COUNTRY":
        continue
    val = r.get("Value") or r.get("NumericValue")
    pbcr[r["SpatialDim"]] = val
print("PBCR policy countries:", len(pbcr))

# ---- 4) WB 人口 30-69：2023（或最新可用）汇总 ----
pop30 = collections.defaultdict(float)
popyr = {}
import glob
for fp in glob.glob(os.path.join(RAW, "wb_pop_*.json")):
    rows = json.load(open(fp, encoding="utf-8"))
    byc = collections.defaultdict(list)
    for r in rows:
        if r.get("value") is None:
            continue
        byc[r["countryiso3code"]].append((r["date"], r["value"]))
    for iso, vs in byc.items():
        vs.sort()
        latest = vs[-1]
        pop30[iso] += latest[1]
        popyr[iso] = latest[0]
print("WB pop30-69 countries:", len(pop30), "| latest years:", collections.Counter(popyr.values()).most_common(3))

# ---- 5) WB GDP 绝对值 2023 ----
gdp = {}
for r in json.load(open(os.path.join(RAW, "wb_gdp_total.json"), encoding="utf-8")):
    if r.get("value") is None:
        continue
    iso = r["countryiso3code"]
    if iso not in gdp or int(r["date"]) > int(gdp[iso][0]):
        gdp[iso] = (r["date"], r["value"])
print("GDP countries:", len(gdp))

# ---- 6) join 主表（已有 mort_anchor 里的 mort 列也合入） ----
mort = {r["country"]: r for r in csv.DictReader(open(os.path.join(CLEAN, "mort_anchor_by_country.csv"), encoding="utf-8"))}
master = list(csv.DictReader(open(os.path.join(CLEAN, "master_by_country.csv"), encoding="utf-8")))

out = []
stat = collections.Counter()
for m in master:
    cn = m["country"]; iso = mp.get(cn)
    mv = mort.get(cn, {})
    codv = cod.get(iso, ("", ""))[1]
    icdv = icd.get(iso, ("", ""))[1]
    pop = pop30.get(iso)
    gdpv = gdp.get(iso, ("", ""))[1]
    m2023 = mv.get("mort2023")
    absd = ""
    if m2023 and pop:
        try:
            absd = int(round(float(m2023)/100 * pop))
        except Exception:
            pass
    if codv: stat["cod"] += 1
    if icdv: stat["icd"] += 1
    if iso in pbcr: stat["pbcr"] += 1
    if pop: stat["pop"] += 1
    if gdpv: stat["gdp"] += 1
    if absd: stat["absd"] += 1
    out.append({**m, "iso3": iso,
        "cod_completeness": codv, "icd_quality": icdv,
        "pbcr_policy": pbcr.get(iso, ""), "pop3069": int(pop) if pop else "",
        "abs_deaths3069": absd, "gdp_total_usd": int(gdpv) if gdpv else ""})

print(f"join coverage on 185: {dict(stat)}")
with open(os.path.join(CLEAN, "master_v2_by_country.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)
print("WROTE master_v2_by_country.csv rows:", len(out))

# ---- 7) 质量分层快查：结局盲区信号在"高质量死亡数据"子集里是否仍成立？ ----
import statistics as st
def group(vals): 
    vals = sorted(vals); n=len(vals)
    return n, st.median(vals), (vals[n//4], vals[3*n//4])
# 高质量子集：cod_completeness >= 80（死亡数据可靠国家）
# 统一取 mort2023（master 原表无该列，从 mort_anchor 取）
def mort2023(r):
    return r.get("mort2023") or (mort.get(r["country"], {}).get("mort2023") or "")
hq = [r for r in out if r["cod_completeness"] not in ("", None) and float(r["cod_completeness"]) >= 80 and mort2023(r)]
cat_hq = [float(mort2023(r)) for r in hq if r["has_ci5"]=="True"]
unc_hq = [float(mort2023(r)) for r in hq if r["has_ci5"]=="False"]
print(f"\n高质量死亡数据子集（COD≥80%, n={len(hq)}）:")
if cat_hq and unc_hq:
    print(f"  catalogued n={len(cat_hq)} median={st.median(cat_hq):.1f} | uncatalogued n={len(unc_hq)} median={st.median(unc_hq):.1f}")
# 绝对死亡数快查
abs_unc = sum(int(r["abs_deaths3069"]) for r in out if r["abs_deaths3069"] and r["has_ci5"]=="False")
abs_all = sum(int(r["abs_deaths3069"]) for r in out if r["abs_deaths3069"])
print(f"\n绝对死亡数（30-69, 2023）: 未编目国合计 {abs_unc:,} / 全体 {abs_all:,} = {abs_unc/abs_all*100:.1f}%")
