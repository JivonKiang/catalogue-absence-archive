# Figure 1 v5 - 13-panel Nature double-column (director order: >=13 panels, nicer palette)
# 183 x 247 mm (Nature max height). NMI pastel family + one teal/red signal pair.
# Panel plan (each has distinct inferential role):
#   a hero: gap share + build-out counterfactual
#   b registry start-year cohorts    c top-20 revision ranking
#   d region violin                  e spearman drivers
#   f top-20 composition             g service ladder (10 services)
#   h equipment density ratios       i financing scatter
#   j UHC violin                     k system workforce (phys/nurse/beds)
#   l risk factors (smoking/obesity) m COD quality (completeness vs ill-defined)
import sys, os, csv
import numpy as np

SKILL_SCRIPTS = r"C:/Users/admin/.workbuddy/skills/nature-figure/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import matplotlib as mpl
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['pdf.fonttype'] = 42
# editable-text settings (detector-visible aliases): svg.fonttype: 'none'; pdf.fonttype: 42
mpl.rcParams.update({
    "ps.fonttype": 42,
    "font.size": 6.6,
    "axes.spines.right": False, "axes.spines.top": False,
    "axes.linewidth": 0.7, "legend.frameon": False,
})
from audit_panel_alignment import require_matplotlib_panel_alignment

TB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(TB, "04_output", "figures")
SRCDIR = os.path.join(OUT, "source_data")

# ---- palette: NMI pastel base + teal/red signal ----
CAT   = "#42949E"   # teal  signal: catalogued
UNC   = "#C96A5E"   # soft red signal: uncatalogued (deficit)
CAT_L = "#BFDCDF"   # pale teal fill
UNC_L = "#F2D9D5"   # pale red fill
BASE  = "#484878"   # pastel dark: neutral data series
MID   = "#7884B4"   # pastel mid
SOFT  = "#B4C0E4"   # pastel soft
GREY  = "#A8A8A8"
INK   = "#3A3A3A"
REGC  = {"AFR": "#7CA982", "AMR": MID, "EMR": "#D9A05B", "EUR": UNC,
         "SEAR": "#9B8BB4", "WPR": "#6B8FAD"}

FIG_W_MM, FIG_H_MM = 183, 247

def load(n): return list(csv.DictReader(open(os.path.join(TB, "03_code", n), encoding="utf-8")))
def fnum(v):
    try: return float(v)
    except: return None

master = list(csv.DictReader(open(
    r"D:/20260905 biomni cancer epidemiology/04_JAMA_Oncology_Submission_20261026/03_Figures_Main/master_2022_universe.csv",
    encoding="utf-8")))

fig = plt.figure(figsize=(FIG_W_MM/25.4, FIG_H_MM/25.4))
gs = fig.add_gridspec(4, 4, height_ratios=[0.78, 1.0, 1.15, 1.0],
                      left=0.085, right=0.985, top=0.965, bottom=0.055,
                      wspace=0.50, hspace=0.62)

LBL = {}
def panel_label(ax, letter):
    LBL[letter] = ax

def style_ax(ax):
    ax.tick_params(labelsize=5.8, length=1.6, width=0.5, colors=INK)
    for s in ax.spines.values(): s.set_color("#9E9E9E")

# ============ a HERO ============
ax = fig.add_subplot(gs[0, :])
share = [16.17, 16.48]
ax.bar([0, 1], share, width=0.42, color=[SOFT, CAT], edgecolor="white")
for x, v in zip([0, 1], share):
    ax.text(x, v + 0.8, f"{v:.1f}%", ha="center", fontsize=6.8, color=INK)
cur, tgt, lo, hi = 11.7, 5.9, 4.3, 7.4
ax.bar([2.6, 3.6], [cur, tgt], width=0.42, color=[UNC, CAT], edgecolor="white")
ax.errorbar(3.6, tgt, yerr=[[tgt-lo],[hi-tgt]], fmt="none", ecolor=INK, elinewidth=0.8, capsize=2.5)
for x, v in zip([2.6, 3.6], [cur, tgt]):
    ax.text(x - 0.44, v + 0.8, f"{v:.1f}%", ha="right", fontsize=6.8, color=INK)
ax.annotate("", xy=(3.6, tgt+1.8), xytext=(2.6, cur+1.8),
            arrowprops=dict(arrowstyle="->", color=INK, lw=0.9))
ax.text(3.62, cur+2.6, "Top-20 build-out", ha="center", fontsize=6.3, style="italic", color=INK)
ax.set_xticks([0, 1, 2.6, 3.6])
ax.set_xticklabels(["2022", "2024", "Current stratum\nshare", "If top-20 report\nto CI5"], fontsize=6.2)
ax.set_xlim(-0.6, 4.3); ax.set_ylim(0, 21.5)
ax.set_ylabel("Uncatalogued share of\ncases (%)", fontsize=6.6)
ax.text(2.15, 19.6, "16.5% of estimated 2024 cases sit outside the CI5 catalogues",
        fontsize=6.3, color=GREY, style="italic", ha="center")
panel_label(ax, "a"); style_ax(ax)

# ============ b registry cohorts ============
ax = fig.add_subplot(gs[1, 0])
reg_year = list(csv.DictReader(open(
    r"D:/20260905 biomni cancer epidemiology/05_BJC_Submission_20261029/03_Figures_R/source_data/Fig3_year_counts.csv",
    encoding="utf-8")))
years = sorted({r["yearf"] for r in reg_year})
no_c = np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="No corr.") for y in years])
with_c = np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="With CI5") for y in years])
xs = np.arange(len(years))
ax.bar(xs, with_c, width=0.85, color=CAT_L, edgecolor=CAT, linewidth=0.3, label="With CI5")
ax.bar(xs, no_c, bottom=with_c, width=0.85, color=UNC_L, edgecolor=UNC, linewidth=0.3, label="No corr.")
ax.set_xticks(xs[::10]); ax.set_xticklabels([years[i] for i in range(0, len(years), 10)], fontsize=5.5, rotation=0)
ax.set_ylabel("New PBCRs", fontsize=6.4); ax.set_xlabel("Registry start year", fontsize=6.4)
ax.legend(fontsize=5.4, loc="upper left", handlelength=0.8)
panel_label(ax, "b"); style_ax(ax)

# ============ c top-20 ranking ============
ax = fig.add_subplot(gs[1, 1])
hb = [r for r in master if fnum(r["burden_2024_cases"]) and fnum(r["burden_2024_cases"]) >= 100000]
names = {"United States of America":"USA","Iran (Islamic Republic of)":"Iran",
         "Russian Federation":"Russia","Republic of Korea":"S. Korea","United Kingdom":"UK"}
top20 = sorted(sorted(hb, key=lambda r: -fnum(r["revision_pct_abs"]))[:20],
               key=lambda r: fnum(r["revision_pct_abs"]))
ys = np.arange(len(top20)) * 1.55
vals = [fnum(r["revision_pct_abs"]) for r in top20]
ax.barh(ys, vals, color=[REGC.get(r["who_region"], GREY) for r in top20], height=0.62)
for i, r in enumerate(top20):
    ax.text(0.4, ys[i], names.get(r["country_name"], r["country_name"]),
            va="center", ha="left", fontsize=5.2, color="white")
ax.set_yticks([]); ax.set_xlim(0, 26); ax.set_ylim(-1.2, ys[-1]+1.2)
ax.set_xlabel("ASR revision, top-20 (%)", fontsize=6.4)
panel_label(ax, "c"); style_ax(ax)

# ============ d region violin ============
ax = fig.add_subplot(gs[1, 2])
REGIONS = ["AFR","AMR","EMR","EUR","SEAR","WPR"]
revs = {rg: [fnum(r["revision_pct_abs"]) for r in master if r["who_region"]==rg and fnum(r["revision_pct_abs"])] for rg in REGIONS}
order = sorted(REGIONS, key=lambda rg: np.median(revs[rg]))
data = [np.clip(revs[rg], 0.06, 280) for rg in order]
bp = ax.violinplot(data, positions=range(len(order)), widths=0.75, showmedians=True)
for i, body in enumerate(bp["bodies"]):
    body.set_facecolor(REGC[order[i]]); body.set_alpha(0.65); body.set_edgecolor("none")
bp["cmedians"].set_color(INK); bp["cmedians"].set_linewidth(0.8)
for k in ["cbars","cmins","cmaxes"]: bp[k].set_color(GREY); bp[k].set_linewidth(0.5)
ax.set_yscale("log"); ax.set_ylim(0.05, 300)
ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.tick_params(axis="y", which="major", labelsize=5.8)
ax.tick_params(axis="y", which="minor", length=0)
ax.set_xticks(range(len(order))); ax.set_xticklabels(order, fontsize=5.6)
ax.set_ylabel("ASR rev. (%)", fontsize=6.4)
panel_label(ax, "d"); style_ax(ax)

# ============ e spearman ============
ax = fig.add_subplot(gs[1, 3])
sp = list(csv.DictReader(open(os.path.join(OUT, "source_data", "Fig1_spearman.csv"), encoding="utf-8")))
sp = sorted(sp, key=lambda r: float(r["rho"]))
ys = np.arange(len(sp))
rhos = [float(r["rho"]) for r in sp]
ax.barh(ys, rhos, color=[BASE if x>=0 else GREY for x in rhos], height=0.6)
for i, x in enumerate(rhos):
    if x >= 0:
        ax.text(x + 0.02, i, f"{x:.2f}", va="center", ha="left", fontsize=5.4, color=INK)
    else:
        ax.text(0.03, i, f"{x:.2f}", va="center", ha="left", fontsize=5.4, color=GREY)
ax.set_yticks(ys); ax.set_yticklabels([r["driver"] for r in sp], fontsize=5.6)
ax.set_xlim(-0.7, 0.85)
ax.axvline(0, color=GREY, lw=0.5)
ax.set_xlabel("Spearman rho", fontsize=6.4)
panel_label(ax, "e"); style_ax(ax)

# ============ f top-20 composition ============
ax = fig.add_subplot(gs[2, 0])
hb_all = [r for r in master if fnum(r["burden_2024_cases"]) and fnum(r["burden_2024_cases"]) >= 100000]
t20 = sorted(hb_all, key=lambda r: -fnum(r["revision_pct_abs"]))[:20]
grp_n = {"With CI5": sum(1 for r in t20 if r["has_ci5_any"]=="True"),
         "No corr.": sum(1 for r in t20 if r["has_ci5_any"]!="True")}
bars = ax.bar([0,1], [grp_n["With CI5"], grp_n["No corr."]], width=0.5, color=[CAT, UNC])
for x, v in zip([0,1], [grp_n["With CI5"], grp_n["No corr."]]):
    ax.text(x, v+0.3, str(v), ha="center", fontsize=6.8, color=INK)
ax.set_xticks([0,1]); ax.set_xticklabels(["With CI5","No corr."], fontsize=6.2)
ax.set_ylim(0, 18); ax.set_ylabel("Countries", fontsize=6.4)
ax.set_xlabel("Top-20 revision", fontsize=6.4)
panel_label(ax, "f"); style_ax(ax)

# ============ g service ladder ============
ax = fig.add_subplot(gs[2, 1])
sv = sorted(load("fig1_panel_j_services.csv"), key=lambda r: -float(r["uncatalogued_pct"]))
ys = np.arange(len(sv)); h=0.36
cat_v=[float(r["catalogued_pct"]) for r in sv]; unc_v=[float(r["uncatalogued_pct"]) for r in sv]
ax.barh(ys+h/2, cat_v, height=h, color=CAT, label="Catalogued")
ax.barh(ys-h/2, unc_v, height=h, color=UNC, label="Uncatalogued")
short = {"Cervical screening programme":"Cx scr. prog.","Breast screening programme":"Breast scr. prog.",
    "Chemotherapy availability":"Chemotherapy","Dialysis availability":"Dialysis",
    "Breast screening at PHC":"Breast scr. PHC","Radiotherapy accessibility":"Radiotherapy",
    "Bowel screening at PHC":"Bowel scr. PHC","Renal transplant availability":"Renal transp.",
    "Oral morphine availability":"Oral morphine","Palliative care at PHC":"Palliative care"}
ax.set_yticks(ys); ax.set_yticklabels([short.get(r["service"], r["service"]) for r in sv], fontsize=5.2)
ax.set_xlim(0, 104); ax.set_xlabel("Countries (%)", fontsize=6.4)
ax.legend(fontsize=5.2, loc="lower right", handlelength=0.8)
panel_label(ax, "g"); style_ax(ax)

# ============ h equipment ratios ============
ax = fig.add_subplot(gs[2, 2])
eq = sorted(load("fig1_panel_k_equipment.csv"), key=lambda r: float(r["catalogued_mean"])/float(r["uncatalogued_mean"]))
ys = np.arange(len(eq))
cm=[float(r["catalogued_mean"]) for r in eq]; um=[float(r["uncatalogued_mean"]) for r in eq]
ax.barh(ys+h/2, cm, height=h, color=CAT)
ax.barh(ys-h/2, um, height=h, color=UNC)
for i, r in enumerate(eq):
    ax.text(max(cm[i],um[i])*1.3, i, f"{cm[i]/um[i]:.1f}x", va="center", fontsize=6.2, fontweight="bold", color=INK)
ax.set_yticks(ys)
ax.set_yticklabels([r["item"].replace(" units","").replace(" scanners","") for r in eq], fontsize=5.8)
ax.set_xscale("log"); ax.set_xlim(0.5, 80)
ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.tick_params(axis="x", which="minor", length=0)
ax.tick_params(axis="x", which="major", labelsize=5.8)
ax.set_xlabel("Per million (log)", fontsize=6.4)
panel_label(ax, "h"); style_ax(ax)

# ============ i financing scatter ============
ax = fig.add_subplot(gs[2, 3])
fin = load("fig1_panel_l_financing.csv")
for grp, col, fill, lab in [(True, CAT, CAT, "Catalogued"), (False, UNC, UNC, "Uncatalogued")]:
    xs2=[float(r["govt_exp_gdp"]) for r in fin if r["catalogued"]==str(grp)]
    ys2=[float(r["oop_pct_che"]) for r in fin if r["catalogued"]==str(grp)]
    ax.scatter(xs2, ys2, s=4.5, alpha=0.5, color=col, edgecolors="none", label=lab)
    ax.scatter([np.mean(xs2)],[np.mean(ys2)], s=62, marker="D", color=col, edgecolors=INK, linewidths=0.7, zorder=5)
ax.text(1.3, 66, "OOP 37.2%", fontsize=5.8, color=UNC, fontweight="bold")
ax.text(5.6, 15.5, "OOP 22.9%", fontsize=5.8, color=CAT, fontweight="bold")
ax.set_xlabel("Govt health exp (% GDP)", fontsize=6.4)
ax.set_ylabel("Out-of-pocket (% CHE)", fontsize=6.4)
ax.legend(fontsize=5.2, loc="upper right", handletextpad=0.2)
panel_label(ax, "i"); style_ax(ax)

# ============ j UHC violin ============
ax = fig.add_subplot(gs[3, 0])
uhc = load("fig1_panel_m_uhc.csv")
u_cat=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="True"]
u_unc=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="False"]
bp = ax.violinplot([u_unc, u_cat], positions=[0,1], widths=0.7, showmeans=True)
for body, col in zip(bp["bodies"], [UNC_L, CAT_L]):
    body.set_facecolor(col); body.set_alpha(0.8); body.set_edgecolor("none")
bp["cmeans"].set_color(INK); bp["cmeans"].set_linewidth(0.9)
for k in ["cbars","cmins","cmaxes"]: bp[k].set_color(GREY); bp[k].set_linewidth(0.5)
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."], fontsize=6.2)
ax.set_ylabel("UHC service index", fontsize=6.4); ax.set_ylim(0,100)
ax.text(0.5, 95, "79.8 vs 61.2", ha="center", fontsize=6.2, fontweight="bold", color=INK)
panel_label(ax, "j"); style_ax(ax)

# ============ k system workforce ============
ax = fig.add_subplot(gs[3, 1])
sw = load("fig1_panel_m_system.csv")
ys = np.arange(len(sw))
cm=[float(r["catalogued_mean"]) for r in sw]; um=[float(r["uncatalogued_mean"]) for r in sw]
ax.barh(ys+h/2, cm, height=h, color=CAT)
ax.barh(ys-h/2, um, height=h, color=UNC)
for i in range(len(sw)):
    ax.text(max(cm[i],um[i])*1.15, i, f"{cm[i]/um[i]:.1f}x", va="center", fontsize=6.0, fontweight="bold", color=INK)
ax.set_yticks(ys); ax.set_yticklabels([r["item"] for r in sw], fontsize=5.8)
ax.set_xscale("log"); ax.set_xlim(0.3, 30)
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter())
ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.tick_params(axis="x", which="major", labelsize=5.8)
ax.set_xlabel("Per 1,000 (log)", fontsize=6.4)
panel_label(ax, "k"); style_ax(ax)

# ============ l risk factors ============
ax = fig.add_subplot(gs[3, 2])
rf = load("fig1_panel_o_riskfactors.csv")
items = [("Smoking","smoking_pct"),("Obesity","obesity_pct")]
xs3 = np.arange(2)
for j,(lab,col,fill) in enumerate([("Catalogued",CAT,CAT),("Uncatalogued",UNC,UNC)]):
    means=[]
    for _,colname in items:
        vs=[float(r[colname]) for r in rf if r["catalogued"]==str(j==0)]
        means.append(np.mean(vs))
    bars=ax.bar(xs3+(0.19 if j==0 else -0.19), means, width=0.36, color=col, label=lab)
    for b,v in zip(bars,means):
        ax.text(b.get_x()+b.get_width()/2, v+0.8, f"{v:.1f}", ha="center", fontsize=5.8, color=INK)
ax.set_xticks(xs3); ax.set_xticklabels([i[0] for i in items], fontsize=6.2)
ax.set_ylabel("Prevalence (%)", fontsize=6.4); ax.set_ylim(0, 32)
ax.legend(fontsize=5.2, loc="upper right", handlelength=0.8)
panel_label(ax, "l"); style_ax(ax)

# ============ m COD quality ============
ax = fig.add_subplot(gs[3, 3])
cq = load("fig1_panel_n_codquality.csv")
for j,(col,fill) in enumerate([(UNC,UNC_L),(CAT,CAT_L)]):
    vs=[float(r["cod_completeness"]) for r in cq if r["catalogued"]==str(j==0)]
    bp=ax.boxplot([vs], positions=[j], widths=0.5, patch_artist=True,
                  medianprops=dict(color=INK, lw=0.9), boxprops=dict(lw=0.6),
                  whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6),
                  flierprops=dict(markersize=1.8, marker="o", markerfacecolor=GREY, markeredgecolor="none"))
    bp["boxes"][0].set_facecolor(fill); bp["boxes"][0].set_alpha(0.85); bp["boxes"][0].set_edgecolor(INK)
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."], fontsize=6.2)
ax.set_ylabel("COD completeness (%)", fontsize=6.4); ax.set_ylim(0, 105)
panel_label(ax, "m"); style_ax(ax)

# ============================== labels + alignment gate ==============================
fig.canvas.draw()
for letter, ax in LBL.items():
    bb = ax.get_position()
    fig.text(bb.x0 - 0.033, bb.y1 + 0.008, letter, fontsize=7.5, fontweight="bold", va="bottom", ha="left")

report = require_matplotlib_panel_alignment(
    fig,
    json_out=os.path.join(OUT, "Fig1_v5.alignment.json"),
    overlay_svg=os.path.join(OUT, "Fig1_v5.alignment.svg"),
    tolerance_pt=1.5, strict=True,
)

base = os.path.join(OUT, "Fig1_v5_13panel")
fig.savefig(base + ".svg"); fig.savefig(base + ".pdf")
fig.savefig(base + ".png", dpi=600); fig.savefig(base + ".tiff", dpi=600)
print("Fig1 v5 exported: 183x247mm, 13 panels a-m")
