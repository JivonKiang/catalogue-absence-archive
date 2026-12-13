# Fig6: financial & system capacity gap (catalogued vs uncatalogued), GBD-free
# Panel a: govt health exp %GDP + OOP% dual axis scatter by HDI-less ordering
# Panel b: hospital beds density comparison + UHC index
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, csv, os

TB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(TB, "02_clean_data", "master_v7_by_country.csv"), encoding="utf-8")))
def f(r, k):
    try: return float(r[k])
    except: return None
BLUE, RED = "#1f4e79", "#c0392b"

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(180/25.4, 85/25.4), gridspec_kw={"wspace": 0.30})

# --- Panel a: govt health expenditure vs OOP, grouped scatter ---
for grp, col, lab in [(True, BLUE, "CI5-catalogued (n=64)"), (False, RED, "Uncatalogued (n=112)")]:
    xs = [f(r, "govt_healthexp_gdp") for r in rows if r["has_ci5"] == str(grp)]
    ys = [f(r, "oop_pct_che") for r in rows if r["has_ci5"] == str(grp)]
    pts = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=8, alpha=0.6, color=col, label=lab, edgecolors="none")
    mx, my = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
    ax.scatter([mx], [my], s=90, color=col, marker="X", edgecolors="black", linewidths=0.7, zorder=5)
ax.set_xlabel("Government health expenditure (% of GDP)", fontsize=9)
ax.set_ylabel("Out-of-pocket share of CHE (%)", fontsize=9)
ax.legend(fontsize=7.5, frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("a  Financing: government input vs patient burden", loc="left", fontsize=10, fontweight="bold")

# --- Panel b: hospital beds + UHC index paired means ---
labels = ["Hospital beds\n(per 1,000)", "UHC service\nindex (0-100)"]
def mean_of(col):
    vals = {}
    for grp in (True, False):
        vs = [f(r, col) for r in rows if r["has_ci5"] == str(grp)]
        vs = [v for v in vs if v is not None]
        vals[grp] = np.mean(vs) if vs else 0
    return vals
beds = mean_of("hospital_beds_1k")
# UHC index not in master_v7 — pull from raw GHO
import json
d = json.load(open(os.path.join(TB, "01_raw_data", "gho_UHC_index.json"), encoding="utf-8"))["value"]
uhc = {}
for x in d:
    if x.get("SpatialDimType") == "COUNTRY" and x.get("Dim1") in (None, "SEX_BTSX") and x.get("NumericValue") is not None:
        c = x["SpatialDim"]; yr = x.get("TimeDim") or 0
        if c not in uhc or yr > uhc[c][0]: uhc[c] = (yr, x["NumericValue"])
uhc = {k: v[1] for k, v in uhc.items()}
idx = {r["iso3"]: r["has_ci5"] == "True" for r in rows}
uv = {True: [], False: []}
for iso, v in uhc.items():
    if iso in idx: uv[idx[iso]].append(v)
uhc_m = {k: np.mean(v) for k, v in uv.items()}
cats = [beds, uhc_m]
x = np.arange(2)
for j, (grp, col, lab) in enumerate([(True, BLUE, "Catalogued"), (False, RED, "Uncatalogued")]):
    vals = [c[grp] for c in cats]
    bars = ax2.bar(x + (0.19 if j == 0 else -0.19), vals, width=0.36, color=col, label=lab)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.2, f"{v:.1f}", ha="center", fontsize=7.5, color=col)
ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=8.5)
ax2.set_ylim(0, 95)
ax2.legend(fontsize=7.5, frameon=False)
ax2.spines[["top", "right"]].set_visible(False)
ax2.set_title("b  System base: beds and service coverage", loc="left", fontsize=10, fontweight="bold")

fig.text(0.02, 0.005, "Scatter: country-level values, X = group mean. Panel b bars: group means "
    "(beds n=65/112; UHC index latest year per country). Sources: WHO GHO, World Bank API; no GBD data.",
    ha="left", fontsize=6.5, style="italic")
plt.subplots_adjust(bottom=0.22, top=0.86)
for ext in ["png", "pdf", "svg", "tiff"]:
    plt.savefig(os.path.join(TB, f"04_output/figures/Fig6_financing_system.{ext}"), dpi=300, bbox_inches="tight")
print("Fig6 saved; UHC n:", {k: len(v) for k, v in uv.items()})
