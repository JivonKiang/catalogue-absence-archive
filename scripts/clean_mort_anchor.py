# -*- coding: utf-8 -*-
"""P3'-a 结局锚点清洗：NCDMORT3070 (GHO) 国家级 → 185 国主表 join → mort_anchor.csv
管线纪律：01_raw_data 只读；输出 02_clean_data/mort_anchor_by_country.csv + 05_log 记录。
"""
import json, csv, os, sys, collections

PROJ = r"D:\20260905 biomni cancer epidemiology"
TB = os.path.join(PROJ, "17_TripleBurden_20261201")
RAW = os.path.join(TB, "01_raw_data")
CLEAN = os.path.join(TB, "02_clean_data")
LOG = os.path.join(TB, "05_log")
MAPF = os.path.join(PROJ, "02_JAMA_Oncology_Final_Submission_20260921", "07_Revised_Analysis_20261018", "inputs", "who_country_to_iso3_m49.csv")

# ---- 1) GHO NCDMORT3070 → country-year-sex 长表（只取 COUNTRY 层级、BTSX） ----
d = json.load(open(os.path.join(RAW, "gho_NCDMORT3070.json"), encoding="utf-8"))
rows = [r for r in d["value"] if r.get("SpatialDimType") == "COUNTRY" and r.get("Dim1") == "SEX_BTSX"]
print("country BTSX rows:", len(rows))

# 每 iso3-year 取值（同 iso-year 可能多 DataSource 行：取均值并记重复数）
bykey = collections.defaultdict(list)
for r in rows:
    iso, yr, val = r["SpatialDim"], r["TimeDim"], r.get("NumericValue")
    if val is None:
        continue
    bykey[(iso, yr)].append((val, r.get("Low"), r.get("High")))

recs = []
dup = 0
for (iso, yr), vals in sorted(bykey.items()):
    if len(vals) > 1:
        dup += 1
    m = sum(v[0] for v in vals) / len(vals)
    lo = min(v[1] for v in vals if v[1] is not None) if any(v[1] is not None for v in vals) else None
    hi = max(v[2] for v in vals if v[2] is not None) if any(v[2] is not None for v in vals) else None
    recs.append({"iso3": iso, "year": yr, "mort3070": round(m, 2),
                 "low": lo, "high": hi, "n_src": len(vals)})
print("iso-year cells:", len(recs), "| multi-source cells:", dup)

# ---- 2) 国名→ISO3 映射（正典表） ----
mp = {r["who_country_name"]: r["iso3"] for r in csv.DictReader(open(MAPF, encoding="utf-8"))}
# 正典表缺 12 个主表国名 → 手工补（GHO 覆盖核对：8 国有值，NCL/PYF/GUM/REU 不在 GHO）
mp.update({'New Caledonia': 'NCL', 'Bolivia (Plurinational State of)': 'BOL', 'Cabo Verde': 'CPV',
           "Côte d’Ivoire": 'CIV', "Democratic People's Republic of Korea": 'PRK',
           'French Polynesia': 'PYF', 'Guam': 'GUM', 'Libya': 'LBY', 'Réunion': 'REU',
           'State of Palestine': 'PSE', 'Timor-Leste': 'TLS', 'Venezuela (Bolivarian Republic of)': 'VEN'})
print("map entries:", len(mp))

# ---- 3) 主表 join：country → iso3 → mort 序列 ----
master = list(csv.DictReader(open(os.path.join(CLEAN, "master_by_country.csv"), encoding="utf-8")))
seq_by_iso = collections.defaultdict(dict)
for r in recs:
    seq_by_iso[r["iso3"]][r["year"]] = r

out = []
miss = []
for m in master:
    cn = m["country"]
    iso = mp.get(cn)
    if not iso:
        miss.append(cn); continue
    s = seq_by_iso.get(iso, {})
    y23 = s.get(2023); y00 = s.get(2000)
    yrs = sorted(s)
    # 趋势斜率（线性，对 2000-2023 全序列）
    slope = None
    if len(yrs) >= 10:
        xs = yrs; ys = [s[y]["mort3070"] for y in yrs]
        mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
        denom = sum((x-mx)**2 for x in xs)
        slope = round(sum((x-mx)*(y-my) for x, y in zip(xs, ys))/denom, 3) if denom else None
    out.append({
        "country": cn, "iso3": iso, "has_ci5": m["has_ci5"], "pci": m.get("pci", ""),
        "pct_gdp": m.get("pct_gdp", ""),
        "mort2023": y23["mort3070"] if y23 else "", "mort2023_lo": y23["low"] if y23 else "",
        "mort2023_hi": y23["high"] if y23 else "",
        "mort2000": y00["mort3070"] if y00 else "",
        "n_years": len(yrs), "slope_per_year": slope if slope is not None else "",
    })

print("joined:", len(out), "| unmapped master names:", miss)
# 缺 2023 值的国家
no23 = [r["country"] for r in out if r["mort2023"] == ""]
print("no-2023-value:", no23)

with open(os.path.join(CLEAN, "mort_anchor_by_country.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)
print("WROTE: 02_clean_data/mort_anchor_by_country.csv rows =", len(out))

# ---- 4) 快速分组核查（has_ci5 True/False 的 2023 死亡率中位数） ----
g = collections.defaultdict(list)
for r in out:
    if r["mort2023"] != "":
        g[r["has_ci5"]].append(r["mort2023"])
import statistics as st
for k, v in sorted(g.items()):
    v2 = sorted(v)
    print(f"has_ci5={k}: n={len(v)} median2023={st.median(v):.1f} IQR=({v2[len(v2)//4]:.1f}-{v2[3*len(v2)//4]:.1f})")
# 趋势斜率中位数
g2 = collections.defaultdict(list)
for r in out:
    if r["slope_per_year"] != "":
        g2[r["has_ci5"]].append(r["slope_per_year"])
for k, v in sorted(g2.items()):
    print(f"has_ci5={k}: n={len(v)} median slope/yr={st.median(v):.3f}")

# 日志
with open(os.path.join(LOG, "20261202_P3a_mort_anchor.md"), "w", encoding="utf-8") as f:
    f.write(f"""# P3'-a 结局锚点清洗（2026-12-02）
- 输入：01_raw_data/gho_NCDMORT3070.json（GHO 官方，30-69 岁癌症死亡概率，BTSX，2000-2023）
- 映射：02_JAMA.../inputs/who_country_to_iso3_m49.csv（正典 212 国名→ISO3）
- 输出：02_clean_data/mort_anchor_by_country.csv（{len(out)} 行：iso3/mort2000/mort2023+slope+n_years/has_ci5/pci/pct_gdp）
- 主表 185 国映射未命中：{miss}
- 无 2023 值国家：{no23}
- 分组快查：编目 vs 未编目 2023 中位死亡率与斜率见控制台（已核）
""")
print("LOG written")
