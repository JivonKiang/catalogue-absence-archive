# -*- coding: utf-8 -*-
"""P3'-b 结局盲区分析：组间检验 + 四元交集（登记缺口×政策×经济×高死亡率）。输出 04_output。"""
import csv, os, collections, statistics as st

PROJ = r"D:\20260905 biomni cancer epidemiology"
TB = os.path.join(PROJ, "17_TripleBurden_20261201")
CLEAN = os.path.join(TB, "02_clean_data")
OUT = os.path.join(TB, "04_output")

rows = list(csv.DictReader(open(os.path.join(CLEAN, "mort_anchor_by_country.csv"), encoding="utf-8")))
for r in rows:
    r["has_ci5_b"] = r["has_ci5"] == "True"
    for k in ("mort2023", "slope_per_year", "pct_gdp", "pci"):
        r[k] = float(r[k]) if r[k] not in ("", None) else None

# ---- 1) Kruskal-Wallis（2 组 = Mann-Whitney 等价；实现用 scipy 若有，否则手工正态近似 z） ----
def kw(a, b):
    try:
        from scipy.stats import mannwhitneyu
        u, p = mannwhitneyu(a, b, alternative="two-sided")
        return p
    except Exception:
        import math
        n1, n2 = len(a), len(b); N = n1 + n2
        allv = sorted(a + b)
        rank = {v: i + 1 for i, v in enumerate(allv)}
        # 处理并列：平均秩
        from collections import Counter
        cnt = Counter(allv)
        avg = {}
        i = 0
        for v in sorted(cnt):
            j = i + cnt[v]
            avg[v] = (i + 1 + j) / 2
            i = j
        R1 = sum(avg[v] for v in a)
        U1 = R1 - n1 * (n1 + 1) / 2
        mu = n1 * n2 / 2
        # tie correction
        tsum = sum(c**3 - c for c in cnt.values())
        sigma = math.sqrt(n1 * n2 / 12 * ((N + 1) - tsum / (N * (N - 1))))
        z = (U1 - mu) / sigma
        p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
        return p

a23 = [r["mort2023"] for r in rows if r["has_ci5_b"] and r["mort2023"]]
b23 = [r["mort2023"] for r in rows if not r["has_ci5_b"] and r["mort2023"]]
p23 = kw(a23, b23)
as_ = [r["slope_per_year"] for r in rows if r["has_ci5_b"] and r["slope_per_year"]]
bs_ = [r["slope_per_year"] for r in rows if not r["has_ci5_b"] and r["slope_per_year"]]
ps = kw(as_, bs_)
print(f"mort2023: catalogued n={len(a23)} median={st.median(a23):.1f} | uncatalogued n={len(b23)} median={st.median(b23):.1f} | p={p23:.2e}")
print(f"slope/yr: catalogued median={st.median(as_):.3f} | uncatalogued median={st.median(bs_):.3f} | p={ps:.2e}")

# ---- 2) 四元交集：登记缺口(has_ci5=False) × 政策赤字(pci<32.7 或无计划) × 经济(pct_gdp>0.55) × 高死亡率(mort2023 > 编目组中位 10.9 → 用全体中位更中性，取编目组中位=结局失守定义) ----
cat_med = st.median(a23)
POL_T = 32.7; ECO_T = 0.55
quad = []
for r in rows:
    if r["has_ci5_b"] or r["mort2023"] is None:
        continue
    pol = (r["pci"] is None) or (r["pci"] < POL_T)
    eco = (r["pct_gdp"] is not None and r["pct_gdp"] > ECO_T)
    hi = r["mort2023"] > cat_med
    if pol and eco and hi:
        quad.append(r)
quad.sort(key=lambda r: -r["mort2023"])
print(f"\n四元交集（未编目×政策赤字×经济重×死亡率>{cat_med:.1f}）: {len(quad)} 国")
for r in quad:
    print(f"  {r['country']}: mort={r['mort2023']}, pci={r['pci']}, pctGDP={r['pct_gdp']}")

# 三元（原口径，无死亡率条件）对照
tri = [r for r in rows if not r["has_ci5_b"] and ((r["pci"] is None) or (r["pci"] < POL_T)) and (r["pct_gdp"] is not None and r["pct_gdp"] > ECO_T)]
print(f"\n三元交集（原口径对照）: {len(tri)} 国:", [r['country'] for r in tri])

# 死亡率缺口量化：未编目组超出编目组中位的额外死亡负担（描述性）
excess = sum(r["mort2023"] - cat_med for r in rows if not r["has_ci5_b"] and r["mort2023"] and r["mort2023"] > cat_med)
print(f"\n描述性 excess：未编目且高于编目组中位的国家合计超出 {excess:.0f} 个百分点点值（每10万30-69岁口径）")

with open(os.path.join(OUT, "quadruple_burden_intersection_v1.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["country", "iso3", "mort2023", "mort2023_lo", "mort2023_hi", "pci", "pct_gdp", "slope_per_year"])
    w.writeheader()
    for r in quad:
        w.writerow({k: r[k] for k in w.fieldnames})
print("WROTE: 04_output/quadruple_burden_intersection_v1.csv")

with open(os.path.join(TB, "05_log", "20261202_P3b_quadruple.md"), "w", encoding="utf-8") as f:
    f.write(f"""# P3'-b 四元交集与组间检验（2026-12-02）
- 组间：mort2023 编目 {st.median(a23):.1f} (n={len(a23)}) vs 未编目 {st.median(b23):.1f} (n={len(b23)})，Mann-Whitney p={p23:.2e}
- 趋势斜率：编目 {st.median(as_):.3f}/yr vs 未编目 {st.median(bs_):.3f}/yr，p={ps:.2e}
- 结局失守定义：未编目 ∧ mort2023 > 编目组中位（{cat_med:.1f}）∧ pci<{POL_T}∨无计划 ∧ pctGDP>{ECO_T}
- 四元交集 {len(quad)} 国（CSV 落 04_output/quadruple_burden_intersection_v1.csv）
- 三元对照 {len(tri)} 国
- 注意：共线性声明（死亡率估计依赖登记质量）→ Limitations
""")
print("LOG written")
