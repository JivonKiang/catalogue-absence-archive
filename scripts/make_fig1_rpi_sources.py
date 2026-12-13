"""Build source_data CSVs for Figure 1 panels c/d/e/f (RPI versions, 2026-12-13).
Reads Supp_Table_S11_rpi_ranking.csv; writes four CSVs into 04_output/figures/source_data.
Also prints component-vs-composite Spearman and leave-one-out top-20 retention for verification.
"""
import csv
import os
import numpy as np
from scipy import stats

TB = r"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201"
S11 = os.path.join(TB, "..", "18_Annals_Submission_20261212", "04_Supplement",
                   "Supp_Table_S11_rpi_ranking.csv")
SD = os.path.join(TB, "04_output", "figures", "source_data")

rows = list(csv.DictReader(open(S11, encoding="utf-8")))
f = float
rpi = np.array([f(r["RPI"]) for r in rows])
comps = [
    ("health-system weakness", "comp_H_system"),
    ("mortality-data gap", "comp_M_mortdata"),
    ("two-year change", "comp_R_revision"),
    ("burden", "comp_B_burden"),
]

# --- panel c: top-15 RPI ranking ---
p_c = os.path.join(SD, "Fig1_rpi_top15.csv")
with open(p_c, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["rank", "country", "iso3", "who_region", "RPI"])
    for r in rows[:15]:
        w.writerow([r["rank"], r["country"], r["iso3"], r["who_region"], r["RPI"]])
print("wrote", p_c, len(rows[:15]), "rows")

# --- panel d: RPI by WHO region (long) ---
p_d = os.path.join(SD, "Fig1_rpi_region.csv")
with open(p_d, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["who_region", "iso3", "RPI"])
    for r in rows:
        w.writerow([r["who_region"], r["iso3"], r["RPI"]])
print("wrote", p_d, len(rows), "rows")

# --- panel e: component vs composite (Spearman, same as manuscript) ---
p_e = os.path.join(SD, "Fig1_rpi_components.csv")
vals = {}
with open(p_e, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["component", "rho_spearman", "rho_pearson"])
    for name, col in comps:
        v = np.array([f(r[col]) for r in rows])
        sp = stats.spearmanr(v, rpi).statistic
        pe = stats.pearsonr(v, rpi).statistic
        vals[name] = sp
        w.writerow([name, "%.3f" % sp, "%.3f" % pe])
print("wrote", p_e, vals)

# --- panel f: leave-one-component-out top-20 retention ---
p_f = os.path.join(SD, "Fig1_loo_retention.csv")
full_top20 = set(sorted(range(len(rows)), key=lambda i: -rpi[i])[:20])
with open(p_f, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["dropped_component", "retention", "overlap_n", "of_n"])
    for name, col in comps:
        others = [c for c, _ in comps if c != col] if False else [c for _, c in comps if c != col]
        r2 = np.array([np.mean([f(rows[i][c]) for c in others]) for i in range(len(rows))])
        top20 = set(sorted(range(len(rows)), key=lambda i: -r2[i])[:20])
        ov = len(top20 & full_top20)
        w.writerow([name, "%.2f" % (ov / 20.0), ov, 20])
        print("  drop %-24s retention=%.2f (%d/20)" % (name, ov / 20.0, ov))
print("wrote", p_f)

# --- cross-checks against manuscript claims ---
REG = {}
for r in rows:
    REG.setdefault(r["who_region"], []).append(f(r["RPI"]))
H, p = stats.kruskal(*list(REG.values()))
print("Kruskal H=%.1f p=%.3g   (manuscript H = 40.1, p < 0.001)" % (H, p))
print("top5:", [(r["country"], round(f(r["RPI"]), 2)) for r in rows[:5]])
