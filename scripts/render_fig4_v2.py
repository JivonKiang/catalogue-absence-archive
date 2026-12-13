# -*- coding: utf-8 -*-
"""Fig4 v2：premature cancer mortality 双组趋势（编目 teal vs 未编目 red，中位线+IQR 带）。
视觉系统 = theme_cj（Arial, teal #0F6B78 / red #C0433A, panel.border grey62）。
输出 04_output/figures/Fig4_v2_outcome_trend.{png,pdf} + source_data。
"""
import csv, os, collections
import statistics as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

PROJ = r"D:\20260905 biomni cancer epidemiology"
TB = os.path.join(PROJ, "17_TripleBurden_20261201")
CLEAN = os.path.join(TB, "02_clean_data")
FIGD = os.path.join(TB, "04_output", "figures")
SRC = os.path.join(FIGD, "source_data")

COL = dict(with_="#0F6B78", without_="#C0433A", ink="#222222", grey="#9A9A9A")
rcParams.update({
    "font.family": "Arial", "font.size": 6.2,
    "axes.linewidth": 0.3, "axes.edgecolor": "#9E9E9E",
    "xtick.labelsize": 5.6, "ytick.labelsize": 5.6,
    "axes.labelsize": 6.3, "xtick.major.width": 0.25, "ytick.major.width": 0.25,
})

# 数据：从 mort_anchor 长表重建年度分组序列——需 country-year 级。直接重读原始 GHO + 映射（与 clean 脚本同链）
import json
d = json.load(open(os.path.join(TB, "01_raw_data", "gho_NCDMORT3070.json"), encoding="utf-8"))
rows = [r for r in d["value"] if r.get("SpatialDimType") == "COUNTRY" and r.get("Dim1") == "SEX_BTSX"]
bykey = collections.defaultdict(list)
for r in rows:
    if r.get("NumericValue") is None:
        continue
    bykey[(r["SpatialDim"], r["TimeDim"])].append(r["NumericValue"])

MAPF = os.path.join(PROJ, "02_JAMA_Oncology_Final_Submission_20260921", "07_Revised_Analysis_20261018", "inputs", "who_country_to_iso3_m49.csv")
mp = {r["who_country_name"]: r["iso3"] for r in csv.DictReader(open(MAPF, encoding="utf-8"))}
mp.update({'New Caledonia': 'NCL', 'Bolivia (Plurinational State of)': 'BOL', 'Cabo Verde': 'CPV',
           "Côte d’Ivoire": 'CIV', "Democratic People's Republic of Korea": 'PRK',
           'French Polynesia': 'PYF', 'Guam': 'GUM', 'Libya': 'LBY', 'Réunion': 'REU',
           'State of Palestine': 'PSE', 'Timor-Leste': 'TLS', 'Venezuela (Bolivarian Republic of)': 'VEN'})

anchor = {r["country"]: r["has_ci5"] == "True" for r in csv.DictReader(open(os.path.join(CLEAN, "mort_anchor_by_country.csv"), encoding="utf-8"))}
iso2grp = {}
for cn, g in anchor.items():
    iso = mp.get(cn)
    if iso:
        iso2grp[iso] = g

grp_year = collections.defaultdict(lambda: collections.defaultdict(list))
for (iso, yr), vals in bykey.items():
    g = iso2grp.get(iso)
    if g is not None:
        grp_year[g][yr].append(sum(vals) / len(vals))

years = sorted(set(y for g in grp_year.values() for y in g))
med = {g: [st.median(grp_year[g][y]) if grp_year[g].get(y) else None for y in years] for g in (True, False)}
lo = {g: [sorted(grp_year[g][y])[max(0, len(grp_year[g][y])//4)] if grp_year[g].get(y) else None for y in years] for g in (True, False)}
hi = {g: [sorted(grp_year[g][y])[min(len(grp_year[g][y])-1, 3*len(grp_year[g][y])//4)] if grp_year[g].get(y) else None for y in years] for g in (True, False)}

fig, ax = plt.subplots(figsize=(3.5, 2.3), dpi=600)
for g, col, lab in ((False, COL["without_"], "No CI5 correspondence (n=113)"),
                    (True, COL["with_"], "With CI5 correspondence (n=65)")):
    ys = med[g]
    ax.fill_between(years, lo[g], hi[g], color=col, alpha=0.15, linewidth=0)
    ax.plot(years, ys, color=col, linewidth=1.1, label=lab, solid_capstyle="round")
    # 端点标注
    ax.annotate(f"{ys[-1]:.1f}", (years[-1], ys[-1]), textcoords="offset points",
                xytext=(3, 0), fontsize=5.4, color=col, va="center")
    ax.annotate(f"{ys[0]:.1f}", (years[0], ys[0]), textcoords="offset points",
                xytext=(-3, 0), fontsize=5.4, color=col, va="center", ha="right")

ax.set_xlabel("Year"); ax.set_ylabel("Premature cancer mortality\n(prob. of dying 30-69, %)")
ax.set_xlim(years[0]-0.5, years[-1]+2.5)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=5.8, loc="upper right", handlelength=1.4)
ax.tick_params(length=1.6)
fig.tight_layout(pad=0.4)
os.makedirs(SRC, exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(FIGD, f"Fig4_v2_outcome_trend.{ext}"), bbox_inches="tight")
# source data
with open(os.path.join(SRC, "Fig4_v2_source.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year", "group", "median", "iqr_lo", "iqr_hi", "n"])
    for y in years:
        for g, lab in ((True, "catalogued"), (False, "uncatalogued")):
            v = grp_year[g].get(y, [])
            if v:
                w.writerow([y, lab, round(st.median(v),2), sorted(v)[max(0,len(v)//4)], sorted(v)[min(len(v)-1,3*len(v)//4)], len(v)])
print("WROTE Fig4_v2_outcome_trend.png/pdf + source_data")
