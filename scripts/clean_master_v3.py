# -*- coding: utf-8 -*-
"""P3'-d 系统能力×危险因素 join：UHC/卫生支出/医生/护士/吸烟/饮酒/肥胖 → master_v3_by_country.csv"""
import csv, json, os, collections, glob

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

def wb_latest(fn, prefer_year=None):
    rows = json.load(open(os.path.join(RAW, fn), encoding="utf-8"))
    byc = collections.defaultdict(list)
    for r in rows:
        if r.get("value") is None or not r.get("countryiso3code"):
            continue
        byc[r["countryiso3code"]].append((int(r["date"]), r["value"]))
    out = {}
    for iso, vs in byc.items():
        vs.sort()
        if prefer_year:
            hit = [v for y, v in vs if y == prefer_year]
            if hit:
                out[iso] = hit[0]; continue
        out[iso] = vs[-1][1]
    return out

def gho_latest_country(fn):
    d = json.load(open(os.path.join(RAW, fn), encoding="utf-8"))
    v = d.get("value", [])
    best = {}
    for r in v:
        if r.get("SpatialDimType") != "COUNTRY" or r.get("NumericValue") is None:
            continue
        iso, yr, val = r["SpatialDim"], r["TimeDim"], r["NumericValue"]
        # BMI 有性别分层：取 BTSX
        if r.get("Dim1") and "BTSX" not in str(r.get("Dim1")):
            continue
        if iso not in best or yr > best[iso][0]:
            best[iso] = (yr, val)
    return {k: v[1] for k, v in best.items()}

uhc = gho_latest_country("gho_UHC_index.json")
hexp = wb_latest("wb_healthexp_pc.json")
phys = wb_latest("wb_physicians.json")
nurs = wb_latest("wb_nurses.json")
smok = wb_latest("wb_smoking.json")
alc = wb_latest("wb_alcohol.json")
bmi = gho_latest_country("gho_obesity_adults_bmi30.json")
print("coverage: uhc", len(uhc), "hexp", len(hexp), "phys", len(phys), "nurs", len(nurs),
      "smok", len(smok), "alc", len(alc), "bmi", len(bmi))

master = list(csv.DictReader(open(os.path.join(CLEAN, "master_v2_by_country.csv"), encoding="utf-8")))
out, cov = [], collections.Counter()
for m in master:
    iso = m.get("iso3")
    row = dict(m)
    for key, src in (("uhc_index", uhc), ("healthexp_pc", hexp), ("physicians_1k", phys),
                     ("nurses_1k", nurs), ("smoking_pct", smok), ("alcohol_lpc", alc), ("obesity_pct", bmi)):
        v = src.get(iso)
        row[key] = round(v, 2) if isinstance(v, float) else (v if v is not None else "")
        if v is not None:
            cov[key] += 1
    out.append(row)
print("join on 185:", dict(cov))
with open(os.path.join(CLEAN, "master_v3_by_country.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)
print("WROTE master_v3_by_country.csv rows:", len(out))

# ---- 快查：结局盲区 × 卫生系统能力（四维失守是否=低UHC带） ----
import statistics as st
def med(vals): 
    vals=sorted(vals); return st.median(vals)
g = collections.defaultdict(list)
for r in out:
    if r["has_ci5"]=="True" and r["uhc_index"] != "":
        g["cat_uhc"].append(float(r["uhc_index"]))
    if r["has_ci5"]=="False" and r["uhc_index"] != "":
        g["unc_uhc"].append(float(r["uhc_index"]))
    if r["has_ci5"]=="True" and r["obesity_pct"] != "":
        g["cat_bmi"].append(float(r["obesity_pct"]))
    if r["has_ci5"]=="False" and r["obesity_pct"] != "":
        g["unc_bmi"].append(float(r["obesity_pct"]))
print(f"\nUHC: catalogued median={med(g['cat_uhc']):.0f} (n={len(g['cat_uhc'])}) | uncatalogued median={med(g['unc_uhc']):.0f} (n={len(g['unc_uhc'])})")
print(f"Obesity: catalogued median={med(g['cat_bmi']):.1f} (n={len(g['cat_bmi'])}) | uncatalogued median={med(g['unc_bmi']):.1f} (n={len(g['unc_bmi'])})")
