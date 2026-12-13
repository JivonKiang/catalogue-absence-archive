# Fig 5 v2: failure chain, catalogued vs uncatalogued. GBD-free.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE, RED = "#1f4e79", "#c0392b"
# Panel a: binary availability (% of countries), unit=%
binary = [
    ("Cervical screening programme", 92.2, 53.6),
    ("Breast screening programme", 90.6, 46.4),
    ("Chemotherapy availability", 93.8, 72.3),
    ("Dialysis availability", 92.2, 61.6),
    ("Breast screening at PHC", 90.6, 67.0),
    ("Radiotherapy accessibility", 89.1, 55.4),
    ("Bowel screening at PHC", 84.4, 45.5),
    ("Renal-transplant availability", 81.3, 24.1),
    ("Oral morphine availability", 68.8, 36.6),
    ("Palliative care at PHC", 56.3, 29.5),
]
# Panel b: density (per million) or percentage points; unit kept separate
numeric = [
    ("CT scanners", 19.17, 4.69, "pm"),
    ("MRI units", 11.90, 1.95, "pm"),
    ("Radiotherapy units", 5.72, 1.41, "pm"),
    ("Hospital beds", 3.52, 2.24, "pk"),
    ("Government health expenditure", 5.17, 2.58, "%"),
    ("Out-of-pocket share", 22.9, 37.2, "%"),
]
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(180/25.4, 135/25.4),
                              gridspec_kw={"width_ratios": [1.1, 1], "wspace": 0.50})
# Panel a
labels = [b[0] for b in binary][::-1]
cat = np.array([b[1] for b in binary][::-1]); unc = np.array([b[2] for b in binary][::-1])
y = np.arange(len(labels))
ax.barh(y+0.19, cat, height=0.36, color=BLUE, label="CI5-catalogued (n=64)")
ax.barh(y-0.19, unc, height=0.36, color=RED, label="Uncatalogued (n=112)")
for i,(c,u) in enumerate(zip(cat,unc)):
    ax.text(c+1.2, i+0.19, f"{c:.0f}", va="center", fontsize=7, color=BLUE)
    ax.text(u+1.2, i-0.19, f"{u:.0f}", va="center", fontsize=7, color=RED)
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=8)
ax.set_xlim(0,106); ax.set_xticks([0,20,40,60,80,100])
ax.set_xlabel("Countries reporting availability (%)", fontsize=9)
ax.set_title("a  Service availability along the care chain", loc="left", fontsize=10, fontweight="bold")
ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, -0.13), frameon=False, ncol=2)
ax.spines[["top","right"]].set_visible(False)
# Panel b
labels2 = [(n[0], n[3]) for n in numeric][::-1]
c2 = np.array([n[1] for n in numeric][::-1]); u2 = np.array([n[2] for n in numeric][::-1])
y2 = np.arange(len(labels2))
ax2.barh(y2+0.19, c2, height=0.36, color=BLUE)
ax2.barh(y2-0.19, u2, height=0.36, color=RED)
unit_txt = {"pm": "per million", "pk": "per 1,000", "%": "%"}
for i,((lab,unit),c,u) in enumerate(zip(labels2,c2,u2)):
    if lab == "Out-of-pocket share":
        ax2.text(24.5, i, f"{u/c:.1f}x  (reverse)", va="center", fontsize=7.5, fontweight="bold", color=BLUE)
    else:
        ax2.text(max(c,u)*1.06, i, f"{c/u:.1f}x", va="center", fontsize=7.5, fontweight="bold", color=RED)
ax2.set_yticks(y2)
ax2.set_yticklabels([f"{l}  ({unit_txt[u]})" for l,u in labels2], fontsize=8)
ax2.set_xscale("log"); ax2.set_xlim(1, 80)
ax2.set_title("b  Equipment density and financing", loc="left", fontsize=10, fontweight="bold")
ax2.set_xlabel("Value (log scale)", fontsize=9)
ax2.spines[["top","right"]].set_visible(False)
fig.text(0.02, 0.005,
    "Percentages: countries reporting availability, WHO 2021 capacity survey via GHO. Densities: equipment per million population. "
    "Panel b ratios are catalogued/uncatalogued means; out-of-pocket annotated separately (higher is worse). "
    "Sources: WHO GHO and World Bank API; no GBD data used.", ha="left", fontsize=6.5, style="italic")
plt.subplots_adjust(bottom=0.20, top=0.82, wspace=0.55)
for ext in ["png","pdf","svg","tiff"]:
    plt.savefig(f"04_output/figures/Fig5_failure_chain.{ext}", dpi=300, bbox_inches="tight")
print("saved v2")
