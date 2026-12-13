# Figure 1 v4 - Nature-skill compliant rebuild (2026-12-02)
# Contract: see fig1_v4_contract.md. Archetype: asymmetric mixed-modality.
# Main figure: 7 panels a-g, 183mm x 170mm double column, Arial, 7pt base.
# Zero GBD inputs. Backend: Python (exclusive).
import sys, os, csv, json
import numpy as np

SKILL_SCRIPTS = r"C:/Users/admin/.workbuddy/skills/nature-figure/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import matplotlib as mpl
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'
mpl.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "font.size": 7,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "legend.frameon": False,
})

from audit_panel_alignment import require_matplotlib_panel_alignment

TB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(TB, "04_output", "figures")
SRCDIR = os.path.join(OUT, "source_data")
os.makedirs(SRCDIR, exist_ok=True)

# Palette: one neutral family + one binary signal family (teal/red), Nature clinical style
CAT = "#42949E"      # teal  - catalogued
UNC = "#B64342"      # red   - uncatalogued (signal: the deficit)
GREY = "#8F8F8F"
INK = "#272727"

FIG_W_MM, FIG_H_MM = 183, 170
FIG_W_IN, FIG_H_IN = FIG_W_MM / 25.4, FIG_H_MM / 25.4

def load(name):
    return list(csv.DictReader(open(os.path.join(TB, "03_code", name), encoding="utf-8")))

def read_master():
    p = r"D:/20260905 biomni cancer epidemiology/04_JAMA_Oncology_Submission_20261026/03_Figures_Main/master_2022_universe.csv"
    return list(csv.DictReader(open(p, encoding="utf-8")))

master = read_master()
def fnum(v):
    try: return float(v)
    except: return None

# ============================== layout ==============================
# 3 rows: hero (a) full-width; row2 b|c; row3 d|e|f|g  -> 7 panels
fig = plt.figure(figsize=(FIG_W_IN, FIG_H_IN))
gs = fig.add_gridspec(3, 4, height_ratios=[1.0, 1.0, 0.95],
                      left=0.145, right=0.985, top=0.95, bottom=0.10,
                      wspace=0.42, hspace=0.55)

LABELS = {}
def panel_label(ax, letter):
    LABELS[letter] = ax
def draw_panel_labels(fig):
    # place all labels at a fixed physical x offset from each axes' left edge
    inv = None
    for letter, ax in LABELS.items():
        bb = ax.get_position()
        fig.text(bb.x0 - 0.035, bb.y1 + 0.012, letter,
                 fontsize=8, fontweight="bold", va="bottom", ha="left")

# ---------------- a hero: gap share + build-out ----------------
ax = fig.add_subplot(gs[0, :])
# left half: 2022/2024 bars
share = [16.17, 16.48]
b1 = ax.bar([0, 1], share, width=0.5, color=[GREY, CAT], edgecolor="white")
for x, v in zip([0, 1], share):
    ax.text(x, v + 1.4, f"{v:.1f}%", ha="center", fontsize=7, color=INK)
# right half: build-out arrow
cur, tgt, lo, hi = 11.7, 5.9, 4.3, 7.4
b2 = ax.bar([2.6, 3.6], [cur, tgt], width=0.5, color=[UNC, CAT], edgecolor="white")
ax.errorbar(3.6, tgt, yerr=[[tgt - lo], [hi - tgt]], fmt="none",
            ecolor=INK, elinewidth=0.8, capsize=2.5)
for x, v in zip([2.6, 3.6], [cur, tgt]):
    ax.text(x - 0.42, v + 0.7, f"{v:.1f}%", ha="right", fontsize=7, color=INK)
ax.annotate("", xy=(3.6, tgt + 1.6), xytext=(2.6, cur + 1.6),
            arrowprops=dict(arrowstyle="->", color=INK, lw=0.9))
ax.text(3.6, cur + 2.6, "Top-20 build-out", ha="center", fontsize=6.5, style="italic", color=INK)
ax.set_xticks([0, 1, 2.6, 3.6])
ax.set_xticklabels(["2022", "2024", "Current stratum share", "If top-20\nreport to CI5"], fontsize=7)
ax.set_xlim(-0.6, 4.2)
ax.set_ylim(0, 22)
ax.set_ylabel("Uncatalogued share of cases (%)", fontsize=7)
ax.text(1.85, 19.4, "16.5% of estimated 2024 cases sit outside the CI5 catalogues",
        fontsize=6.5, color=GREY, style="italic", ha="center")
panel_label(ax, "a")

# ---------------- b: registry start-year plateau ----------------
ax = fig.add_subplot(gs[1, 0])
ycount = {}
for r in master:
    y = fnum(r.get("start_year") or r.get("pbc_start_year") or "")
# fallback: use year-counts csv
yrows = load("fig1_panel_j_services.csv")  # placeholder to keep shape; real data below
reg_year = list(csv.DictReader(open(
    r"D:/20260905 biomni cancer epidemiology/05_BJC_Submission_20261029/03_Figures_R/source_data/Fig3_year_counts.csv",
    encoding="utf-8")))
years = sorted({r["yearf"] for r in reg_year})
no_c = [sum(float(r["n"]) for r in reg_year if r["yearf"] == y and r["grpf"] == "No corr.") for y in years]
with_c = [sum(float(r["n"]) for r in reg_year if r["yearf"] == y and r["grpf"] == "With CI5") for y in years]
xs = np.arange(len(years))
ax.bar(xs, with_c, width=0.85, color=CAT, label="With CI5", edgecolor="white", linewidth=0.2)
ax.bar(xs, no_c, bottom=with_c, width=0.85, color=UNC, label="No corr.", edgecolor="white", linewidth=0.2)
step = 10
tick_idx = list(range(0, len(years), step))
ax.set_xticks(xs[tick_idx]); ax.set_xticklabels([years[i] for i in tick_idx], fontsize=6)
ax.set_ylabel("New PBCRs", fontsize=7)
ax.set_xlabel("Registry start year", fontsize=7)
ax.legend(fontsize=6, loc="upper left")
panel_label(ax, "b")

# ---------------- c: Top-20 revision ranking ----------------
ax = fig.add_subplot(gs[1, 1])
hb = [r for r in master if fnum(r["burden_2024_cases"]) and fnum(r["burden_2024_cases"]) >= 100000]
top20 = sorted(hb, key=lambda r: -fnum(r["revision_pct_abs"]))[:20]
names = {"United States of America": "USA", "Iran (Islamic Republic of)": "Iran",
         "Russian Federation": "Russia", "Republic of Korea": "S. Korea",
         "United Kingdom": "UK", "Bolivia (Plurinational State of)": "Bolivia",
         "Venezuela (Bolivarian Republic of)": "Venezuela"}
region_col = {"AFR": CAT, "AMR": "#77A0B0", "EMR": GREY, "EUR": UNC, "SEAR": "#A8B8B0", "WPR": "#607D8B"}
top20 = sorted(top20, key=lambda r: fnum(r["revision_pct_abs"]))
ys = np.arange(len(top20)) * 1.55
vals20 = [fnum(r["revision_pct_abs"]) for r in top20]
ax.barh(ys, vals20,
        color=[region_col.get(r["who_region"], GREY) for r in top20], height=0.62)
# country names INSIDE the bars (right-aligned, white) - no out-of-bar collisions
for i, r in enumerate(top20):
    nm = names.get(r["country_name"], r["country_name"])
    ax.text(0.35, ys[i], nm, va="center", ha="left", fontsize=5.2, color="white")
ax.set_yticks([]); ax.set_xlim(0, 27)
ax.set_ylim(-1.2, ys[-1] + 1.2)
ax.set_xlabel("ASR revision, top-20 (%)", fontsize=7)
panel_label(ax, "c")

# ---------------- d: service ladder (10 services) ----------------
ax = fig.add_subplot(gs[2, 0])
sv = load("fig1_panel_j_services.csv")
sv = sorted(sv, key=lambda r: -float(r["uncatalogued_pct"]))
ys = np.arange(len(sv))
cat_v = [float(r["catalogued_pct"]) for r in sv]
unc_v = [float(r["uncatalogued_pct"]) for r in sv]
h = 0.36
ax.barh(ys + h/2, cat_v, height=h, color=CAT, label="Catalogued")
ax.barh(ys - h/2, unc_v, height=h, color=UNC, label="Uncatalogued")
ax.set_yticks(ys)
labels_short = {"Cervical screening programme": "Cx scr. prog.",
    "Breast screening programme": "Breast scr. prog.",
    "Chemotherapy availability": "Chemotherapy", "Dialysis availability": "Dialysis",
    "Breast screening at PHC": "Breast scr. PHC", "Radiotherapy accessibility": "Radiotherapy",
    "Bowel screening at PHC": "Bowel scr. PHC", "Renal transplant availability": "Renal transp.",
    "Oral morphine availability": "Oral morphine", "Palliative care at PHC": "Palliative care"}
ax.set_yticks(ys - h/2)
ax.set_yticklabels([labels_short.get(r["service"], r["service"]) for r in sv], fontsize=5.6)
# ensure y tick labels are inside the figure: shrink left margin via subplotspec
for tlabel in ax.get_yticklabels():
    tlabel.set_color(INK)
ax.tick_params(axis="y", pad=1.5)
ax.set_xlim(0, 104)
ax.set_xlabel("Reporting countries (%)", fontsize=7)
ax.legend(fontsize=5.6, loc="lower right", handlelength=1.0)
panel_label(ax, "d")

# ---------------- e: equipment ratios ----------------
ax = fig.add_subplot(gs[2, 1])
eq = load("fig1_panel_k_equipment.csv")
eq = sorted(eq, key=lambda r: float(r["catalogued_mean"]) / float(r["uncatalogued_mean"]))
ys = np.arange(len(eq))
cat_m = [float(r["catalogued_mean"]) for r in eq]
unc_m = [float(r["uncatalogued_mean"]) for r in eq]
ax.barh(ys + h/2, cat_m, height=h, color=CAT)
ax.barh(ys - h/2, unc_m, height=h, color=UNC)
for i, r in enumerate(eq):
    ratio = float(r["catalogued_mean"]) / float(r["uncatalogued_mean"])
    ax.text(max(cat_m[i], unc_m[i]) * 1.25, i, f"{ratio:.1f}x",
            va="center", fontsize=6.5, fontweight="bold", color=INK)
ax.set_yticks(ys)
ax.set_yticklabels([r["item"].replace(" units", "").replace(" scanners", "") for r in eq], fontsize=6)
ax.set_xscale("log"); ax.set_xlim(0.5, 80)
ax.set_xlabel("Per million (log)", fontsize=7)
panel_label(ax, "e")

# ---------------- f: financing scatter ----------------
ax = fig.add_subplot(gs[2, 2])
fin = load("fig1_panel_l_financing.csv")
for grp, col, lab in [(True, CAT, "Catalogued"), (False, UNC, "Uncatalogued")]:
    xs2 = [float(r["govt_exp_gdp"]) for r in fin if r["catalogued"] == str(grp)]
    ys2 = [float(r["oop_pct_che"]) for r in fin if r["catalogued"] == str(grp)]
    ax.scatter(xs2, ys2, s=4, alpha=0.5, color=col, edgecolors="none", label=lab)
    ax.scatter([np.mean(xs2)], [np.mean(ys2)], s=70, marker="D", color=col,
               edgecolors=INK, linewidths=0.7, zorder=5)
ax.text(1.2, 66, "OOP 37.2%", fontsize=6, color=UNC, fontweight="bold", ha="left")
ax.text(np.mean([float(r["govt_exp_gdp"]) for r in fin if r["catalogued"]=="True"]) + 0.35,
        np.mean([float(r["oop_pct_che"]) for r in fin if r["catalogued"]=="True"]) + 8.5,
        "OOP 22.9%", fontsize=6, color=CAT, fontweight="bold")
ax.set_xlabel("Govt health exp (% GDP)", fontsize=7)
ax.set_ylabel("Out-of-pocket (% CHE)", fontsize=7)
ax.legend(fontsize=5.6, loc="upper right", handletextpad=0.2)
panel_label(ax, "f")

# ---------------- g: UHC index ----------------
ax = fig.add_subplot(gs[2, 3])
uhc = load("fig1_panel_m_uhc.csv")
u_cat = [float(r["uhc_index"]) for r in uhc if r["catalogued"] == "True"]
u_unc = [float(r["uhc_index"]) for r in uhc if r["catalogued"] == "False"]
bp = ax.boxplot([u_unc, u_cat], positions=[0, 1], widths=0.55, patch_artist=True,
                medianprops=dict(color=INK, lw=0.9),
                boxprops=dict(lw=0.7), whiskerprops=dict(lw=0.7), capprops=dict(lw=0.7),
                flierprops=dict(markersize=2, marker="o", markerfacecolor=GREY, markeredgecolor="none"))
for patch, col in zip(bp["boxes"], [UNC, CAT]):
    patch.set_facecolor(col); patch.set_alpha(0.75); patch.set_edgecolor(INK)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Uncatalogued", "Catalogued"], fontsize=6.5)
ax.set_ylabel("UHC service index", fontsize=7)
ax.set_ylim(0, 104)
ax.text(1.0, 97, "79.8 vs 61.2", ha="center", fontsize=6.5, fontweight="bold", color=INK)
panel_label(ax, "g")

# ============================== panel labels (fixed x anchor) ==============================
fig.canvas.draw()
draw_panel_labels(fig)

# ============================== alignment gate ==============================
# Rows: [b, c] and [d, e, f, g] are equal-grid comparable groups.
report = require_matplotlib_panel_alignment(
    fig,
    json_out=os.path.join(OUT, "Fig1_v4.alignment.json"),
    overlay_svg=os.path.join(OUT, "Fig1_v4.alignment.svg"),
    tolerance_pt=1.5,
    strict=True,
)

# ============================== export ==============================
base = os.path.join(OUT, "Fig1_v4_nature")
fig.savefig(base + ".svg", bbox_inches=None)
fig.savefig(base + ".pdf", bbox_inches=None)
fig.savefig(base + ".png", dpi=600, bbox_inches=None)
fig.savefig(base + ".tiff", dpi=600, bbox_inches=None)

# source data
for name, rows in [("Fig1_v4_services.csv", sv), ("Fig1_v4_equipment.csv", eq),
                   ("Fig1_v4_financing.csv", fin), ("Fig1_v4_uhc.csv", uhc),
                   ("Fig1_v4_top20.csv", top20)]:
    with open(os.path.join(SRCDIR, name), "w", newline="", encoding="utf-8") as fh:
        if rows:
            w = csv.DictWriter(fh, fieldnames=rows[0].keys())
            w.writeheader(); w.writerows(rows)
print("Fig1 v4 exported: 183x170mm, 7 panels a-g")
