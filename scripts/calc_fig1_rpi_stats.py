import csv
import numpy as np
from scipy import stats

S11 = "../../18_Annals_Submission_20261212/04_Supplement/Supp_Table_S11_rpi_ranking.csv"
rows = list(csv.DictReader(open(S11, encoding="utf-8")))


def f(x):
    return float(x)


rpi = np.array([f(r["RPI"]) for r in rows])
comps = {
    "health-system weakness": "comp_H_system",
    "mortality-data gap": "comp_M_mortdata",
    "two-year change": "comp_R_revision",
    "burden": "comp_B_burden",
}

print("== component vs composite ==")
for name, col in comps.items():
    v = np.array([f(r[col]) for r in rows])
    sp = stats.spearmanr(v, rpi).statistic
    pe = stats.pearsonr(v, rpi).statistic
    print("  %-24s spearman=%.3f  pearson=%.3f" % (name, sp, pe))

print("== leave-one-component-out top20 retention ==")
full_order = sorted(range(len(rows)), key=lambda i: -rpi[i])
full_top20 = set(full_order[:20])
for name, col in comps.items():
    others = [c for c in comps.values() if c != col]
    r2 = np.array([np.mean([f(rows[i][c]) for c in others]) for i in range(len(rows))])
    top20 = set(sorted(range(len(rows)), key=lambda i: -r2[i])[:20])
    ret = len(top20 & full_top20) / 20.0
    print("  drop %-24s retention=%.2f (overlap %d/20)" % (name, ret, len(top20 & full_top20)))

print("== top-15 RPI (panel c) ==")
for r in rows[:15]:
    print("  %2s %-24s %.3s  %s" % (r["rank"], r["country"], r["RPI"], r["who_region"][:20]))

print("== RPI by WHO region (panel d), Kruskal ==")
REG = {}
for r in rows:
    REG.setdefault(r["who_region"], []).append(f(r["RPI"]))
groups = list(REG.values())
H, p = stats.kruskal(*groups)
print("  H=%.1f, p=%.4g   (manuscript: H = 40.1, p < 0.001)" % (H, p))
for k in sorted(REG, key=lambda k: -np.median(REG[k])):
    print("    %-34s n=%2d median=%.3f" % (k, len(REG[k]), np.median(REG[k])))
