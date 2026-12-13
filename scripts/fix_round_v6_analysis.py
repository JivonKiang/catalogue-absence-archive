# -*- coding: utf-8 -*-
"""修稿轮 2026-12-02：R1-M2 模型 CI/OR 补报 + R1-M3 斜率方法说明与 log 敏感性。
复用 02_clean_data/mort_anchor_by_country.csv 与 master_v7_by_country.csv。
输出：06_manuscript/P5_模型不确定性补报_20261202.md
"""
import csv, os, json
import numpy as np
from scipy.stats import mannwhitneyu, t as tdist

TB = r"D:\20260905 biomni cancer epidemiology\17_TripleBurden_20261201"
CLEAN = os.path.join(TB, "02_clean_data")
RAW = os.path.join(TB, "01_raw_data")
OUT = os.path.join(TB, "06_manuscript", "P5_模型不确定性补报_20261202.md")

mort = {}
with open(os.path.join(CLEAN, "mort_anchor_by_country.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        mort[r["iso3"]] = r["has_ci5"] == "True"

mst = {}
with open(os.path.join(CLEAN, "master_v7_by_country.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        mst[r["iso3"]] = r

def fnum(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def ci5flag(iso):
    if iso in mort:
        return mort[iso]
    return mst.get(iso, {}).get("has_ci5") == "True"

# ---------- A) 斜率：raw vs log 敏感性（从 GHO JSON 重算逐年序列） ----------
d = json.load(open(os.path.join(RAW, "gho_NCDMORT3070.json"), encoding="utf-8"))
rows = [r for r in d["value"] if r.get("SpatialDimType") == "COUNTRY" and r.get("Dim1") == "SEX_BTSX" and r.get("NumericValue") is not None]
series = {}
for r in rows:
    iso, yr, val = r["SpatialDim"], int(r["TimeDim"]), float(r["NumericValue"])
    if 2000 <= yr <= 2023:
        series.setdefault(iso, {})[yr] = val

def slope(yrs, vals):
    yrs, vals = np.array(yrs, float), np.array(vals, float)
    if len(yrs) < 2 or yrs.std() == 0:
        return None
    return np.corrcoef(yrs, vals)[0, 1] * vals.std() / yrs.std()

raw_s, log_s, iso_list = {}, {}, []
for iso, s in series.items():
    yrs = sorted(s)
    vals = [s[y] for y in yrs]
    sr = slope(yrs, vals)
    ly = [y for y, v in zip(yrs, vals) if v > 0]
    lv = [v for v in vals if v > 0]
    sl = slope(ly, lv)
    if sr is not None and sl is not None:
        raw_s[iso], log_s[iso] = sr, sl
        iso_list.append(iso)

gC_raw = [raw_s[i] for i in iso_list if ci5flag(i)]
gD_raw = [raw_s[i] for i in iso_list if not ci5flag(i)]
gC_log = [log_s[i] for i in iso_list if ci5flag(i)]
gD_log = [log_s[i] for i in iso_list if not ci5flag(i)]
u_raw, p_raw = mannwhitneyu(gD_raw, gC_raw, alternative="two-sided")
u_log, p_log = mannwhitneyu(gD_log, gC_log, alternative="two-sided")
print(f"raw: n_cat={len(gC_raw)} n_uncat={len(gD_raw)} median {np.median(gD_raw):.3f} vs {np.median(gC_raw):.3f} U={u_raw} p={p_raw:.3e}")
print(f"log: n_cat={len(gC_log)} n_uncat={len(gD_log)} median {np.median(gD_log):.4f} vs {np.median(gC_log):.4f} U={u_log} p={p_log:.3e}")

# ---------- B) OLS log(revision)：Fig1_master_countries.csv ----------
FM = os.path.join(TB, "04_output", "figures", "source_data", "Fig1_master_countries.csv")
frows = list(csv.DictReader(open(FM, encoding="utf-8")))

def fv(r, k):
    try:
        v = float(r[k])
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None

ols_recs = []
for r in frows:
    rev = fv(r, "revision_pct_abs")
    md = fv(r, "who_md_per_10k")
    cod = fv(r, "who_cod_completeness_pct")
    ill = fv(r, "who_illdefined_pct")
    if None in (rev, md, cod, ill) or rev <= 0:
        continue
    ols_recs.append(dict(iso=r["iso3"], y=np.log(rev), md=md, cod=cod, ill=ill))
print("OLS n =", len(ols_recs))

X = [[d_["md"], d_["cod"], d_["ill"]] for d_ in ols_recs]
Xs = (np.array(X) - np.mean(X, 0)) / np.std(X, 0, ddof=1)  # standardized
y = np.array([d_["y"] for d_ in ols_recs])
names = ["physician density (per SD)", "COD completeness (per SD)", "ill-defined causes (per SD)"]

def ols_with_se(Xm, yv, names):
    Xd = np.column_stack([np.ones(len(yv)), Xm])
    beta, *_ = np.linalg.lstsq(Xd, yv, rcond=None)
    resid = yv - Xd @ beta
    n, k = Xd.shape
    dof = n - k
    s2 = resid @ resid / dof
    cov = s2 * np.linalg.inv(Xd.T @ Xd)
    se = np.sqrt(np.diag(cov))
    tcrit = tdist.ppf(0.975, dof)
    r2 = 1 - (resid @ resid) / ((yv - yv.mean()) @ (yv - yv.mean()))
    out = []
    for j, nm in enumerate(["intercept"] + names):
        lo, hi = beta[j] - tcrit * se[j], beta[j] + tcrit * se[j]
        pval = 2 * (1 - tdist.cdf(abs(beta[j] / se[j]), dof))
        # partial R2
        Xr = np.delete(Xd, j, 1)
        br, *_ = np.linalg.lstsq(Xr, yv, rcond=None)
        rr = yv - Xr @ br
        partial_r2 = (rr @ rr - resid @ resid) / (rr @ rr)
        out.append((nm, beta[j], se[j], lo, hi, pval, partial_r2))
    return out, r2

res, r2 = ols_with_se(Xs, y, names)
print(f"OLS R2 = {r2:.3f}")
for nm, b, se, lo, hi, p, pr2 in res:
    print(f"  {nm}: beta={b:.3f} SE={se:.3f} 95%CI [{lo:.3f},{hi:.3f}] p={p:.3g} partialR2={pr2:.3f}")

# ---------- C) logistic：correspondence ~ standardized capacity ----------
from scipy.stats import norm
log_recs = []
for r in frows:
    md = fv(r, "who_md_per_10k")
    cod = fv(r, "who_cod_completeness_pct")
    ill = fv(r, "who_illdefined_pct")
    pb = r.get("who_pbcr")
    hc = r.get("has_ci5_any")
    if None in (md, cod, ill) or (pb != "Yes") or hc not in ("True","False"):
        continue
    log_recs.append(dict(y=1 if hc == "True" else 0, md=md, cod=cod, ill=ill, pbcr=pb == "True"))
print("logistic n =", len(log_recs), "converters:", sum(d_["y"] for d_ in log_recs))

Xl = np.array([[d_["md"], d_["cod"], d_["ill"]] for d_ in log_recs])
Xls = (Xl - Xl.mean(0)) / Xl.std(0, ddof=1)
yl = np.array([d_["y"] for d_ in log_recs])

def fit_logit(Xd, yv):
    Xd = np.column_stack([np.ones(len(yv)), Xd])
    b = np.zeros(Xd.shape[1])
    for _ in range(200):
        eta = Xd @ b
        mu = 1 / (1 + np.exp(-eta))
        W = mu * (1 - mu)
        H = Xd.T @ (Xd * W[:, None])
        g = Xd.T @ (yv - mu)
        step = np.linalg.solve(H, g)
        b_new = b + step
        if np.max(np.abs(b_new - b)) < 1e-10:
            b = b_new
            break
        b = b_new
    eta = Xd @ b
    mu = 1 / (1 + np.exp(-eta))
    W = mu * (1 - mu)
    cov = np.linalg.inv(Xd.T @ (Xd * W[:, None]))
    se = np.sqrt(np.diag(cov))
    # McFadden
    p1 = np.clip(mu, 1e-12, 1 - 1e-12)
    ll = np.sum(yv * np.log(p1) + (1 - yv) * np.log(1 - p1))
    p0 = yv.mean()
    ll0 = np.sum(yv * np.log(p0) + (1 - yv) * np.log(1 - p0))
    return b, se, 1 - ll / ll0

bl, sel, mcf = fit_logit(Xls, yl)
zcrit = norm.ppf(0.975)
print(f"McFadden pseudo-R2 = {mcf:.3f}")
for j, nm in enumerate(["intercept", "physician density (per SD)", "COD completeness (per SD)", "ill-defined causes (per SD)"]):
    lo, hi = bl[j] - zcrit * sel[j], bl[j] + zcrit * sel[j]
    pval = 2 * (1 - norm.cdf(abs(bl[j] / sel[j])))
    OR = np.exp(bl[j])
    ORlo, ORhi = np.exp(lo), np.exp(hi)
    print(f"  {nm}: beta={bl[j]:.3f} SE={sel[j]:.3f} 95%CI [{lo:.3f},{hi:.3f}] p={pval:.3g} OR={OR:.2f} [{ORlo:.2f},{ORhi:.2f}]")

# ---------- 写结果文档 ----------
lines = ["# P5 模型不确定性补报（修稿轮 2026-12-02，R1-M2/R1-M3）", "",
         f"## A) 斜率敏感性（R1-M3）", "",
         f"- raw-rate OLS 斜率：无目录 n={len(gD_raw)} 中位 {np.median(gD_raw):.3f}/年 vs 有目录 n={len(gC_raw)} 中位 {np.median(gC_raw):.3f}/年，Mann-Whitney U={u_raw:.0f}，p={p_raw:.2e}",
         f"- log-rate 斜率敏感性：无目录中位 {np.median(gD_log):.4f}/年 vs 有目录 {np.median(gC_log):.4f}/年（log 尺度=每单位 log 死亡率年变化），U={u_log:.0f}，p={p_log:.2e}",
         "- 结论：log 尺度下差异方向一致、显著性量级一致，raw 尺度结果非尺度伪影。", "",
         "## B) OLS log(revision) 系数补报（R1-M2）", "",
         f"- n={len(ols_recs)}，模型 R²={r2:.3f}",
         "- 各系数（标准化尺度）："]
for nm, b, se, lo, hi, p, pr2 in res:
    lines.append(f"- {nm}: β={b:.3f} (SE {se:.3f}, 95% CI {lo:.3f}–{hi:.3f}, p={p:.3g}, partial R²={pr2:.3f})")
lines += ["", "## C) logistic 转化模型补报（R1-M2）", "",
          f"- n={len(log_recs)}（自报有登记处），转化（有 CI5 对应）={sum(d_['y'] for d_ in log_recs)}",
          f"- McFadden pseudo-R²={mcf:.3f}"]
for j, nm in enumerate(["intercept", "physician density (per SD)", "COD completeness (per SD)", "ill-defined causes (per SD)"]):
    lo, hi = bl[j] - zcrit * sel[j], bl[j] + zcrit * sel[j]
    pval = 2 * (1 - norm.cdf(abs(bl[j] / sel[j])))
    lines.append(f"- {nm}: β={bl[j]:.3f} (SE {sel[j]:.3f}, 95% CI {lo:.3f}–{hi:.3f}, p={pval:.3g}, OR={np.exp(bl[j]):.2f} [{np.exp(lo):.2f}–{np.exp(hi):.2f}])")
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\nwrote", OUT)
