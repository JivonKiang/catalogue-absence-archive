# -*- coding: utf-8 -*-
"""build Fig1 v11 trinity page — 正典形态照抄 EXP-TRINITY-20261126 + 20261202 红色引用版.
四件：图(PDF 200dpi base64) + 图注双语(红粗 Fig.1X + 隐藏单字母 span) + Methods 全文 + Results 连贯议论段.
一面板一句完整陈述句；引用首现序 a→m 严格递增；中文逐句全译 0 省略."""
import base64, datetime
import pymupdf

PDF = "D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201/04_output/figures/Fig1_v11_13panel.pdf"
_b = pymupdf.open(PDF)[0].get_pixmap(dpi=200).tobytes("png")
b64 = base64.b64encode(_b).decode()

RED = "#B64342"  # 2026-12-02 主任令：引用标签色定版红

def cap_ref(c):
    return (f'<b style="color:{RED}">Fig.1{c}</b>'
            f'<span style="display:none"><b style="color:{RED}">{c}</b></span>')

def ref(c):
    return f'<b style="color:{RED}">Fig.1{c}</b>'

cap_en = (
 "Fig.1 | Catalogue absence marks a chain-wide service deficit, not a reporting technicality (13 panels). "
 + f"{cap_ref('a')}, Uncatalogued share of estimated 2024 all-cancer cases across CI5 volumes and the top-20 RPI-ranked build-out, shown as bars with the 95% CI on the build-out estimate and an arrow marking the 6.1-fold headroom from the 11.7% stratum share to the 5.9% build-out target. "
 + f"{cap_ref('b')}, New population-based cancer registries by start year, stacked by CI5 correspondence status; the uncatalogued contribution has not resumed growth since the 1990s. "
 + f"{cap_ref('c')}, Absolute ASR revision for the top-15 burden countries as a lollipop coloured by current CI5 coverage, ranging from 1.5% to 22.6%. "
 + f"{cap_ref('d')}, Absolute ASR revision by WHO region on a log scale with medians marked, medians descending from WPR 3.9% to EMR 18.1%. "
 + f"{cap_ref('e')}, Spearman association of each Registry Gap Priority Index component with the composite, shown as stem dots with diamonds for rho, all five components negative from -0.49 for physicians to -0.19 for HDI. "
 + f"{cap_ref('f')}, Top-15 burden countries split by CI5 coverage as paired jitter with grey spokes linking each country's slot to its group axis, 11 with and 4 without correspondence. "
 + f"{cap_ref('g')}, Availability of ten WHO-reported services as diverging bars with percentage-point labels; every service runs lower outside the catalogue, the widest gap being renal transplantation at 24.1% versus 81.2%. "
 + f"{cap_ref('h')}, Mean equipment density per million as log-scale dumbbells with ratio arrows: 6.1-fold for MRI, 4.1-fold for CT and radiotherapy units and 1.6-fold for hospital beds. "
 + f"{cap_ref('i')}, Government health expenditure against out-of-pocket share with group means marked as diamonds, 2.58% and 37.2% uncatalogued versus 5.17% and 22.9% catalogued. "
 + f"{cap_ref('j')}, UHC service index distributions as empirical CDFs with dotted median lines at 64 versus 82. "
 + f"{cap_ref('k')}, System-capacity ratios as log-scale bars against the dashed reference of 1, physicians 2.3-fold and nurses 2.6-fold lower outside the catalogue. "
 + f"{cap_ref('l')}, Risk-factor levels by stratum for smoking and obesity in percent and alcohol in grams per 100 mL, boxes for IQR with 25th-75th percentile whiskers and diamonds for means; the null smoking and obesity contrast shows the service deficit is not a risk-factor proxy. "
 + f"{cap_ref('m')}, Cause-of-death completeness as box and jitter, median 90.2% uncatalogued versus 100.0% catalogued."
)
cap_zh = (
 "Fig.1 | 目录缺席标记的是链条全程的服务缺口，而非报告技术细节（13 面板）。"
 + f"{cap_ref('a')}，2024 年估算全癌症病例的无目录份额，横跨 CI5 各卷与前 20 RPI 排名国家的建设情景，柱形附建设情景估计的 95% CI，箭头标注从 11.7% 层份额到 5.9% 建设目标的 6.1 倍空间。"
 + f"{cap_ref('b')}，按起始年份堆叠的新增人口癌症登记处，按 CI5 对应状态分层；无目录一侧的贡献自 1990 年代以来未恢复增长。"
 + f"{cap_ref('c')}，负担前 15 国的绝对 ASR 修订幅度棒棒糖图，按当前 CI5 覆盖着色，范围 1.5% 至 22.6%。"
 + f"{cap_ref('d')}，按 WHO 区域的绝对 ASR 修订（对数轴、标出中位数），中位数自 WPR 3.9% 至 EMR 18.1% 递增。"
 + f"{cap_ref('e')}，登记缺口优先指数各组分与综合指数的 Spearman 关联，茎点图、菱形为 rho，五个组分全为负：自医生的 -0.49 至 HDI 的 -0.19。"
 + f"{cap_ref('f')}，负担前 15 国按 CI5 覆盖拆分的成对抖动图，灰色辐条连接各国槽位与组轴，11 有对应、4 无对应。"
 + f"{cap_ref('g')}，十项 WHO 报告服务的可得性对开条形图附百分点标签；每项服务在目录外都更低，差距最大的是肾移植 24.1% 对 81.2%。"
 + f"{cap_ref('h')}，每百万设备密度的对数轴哑铃图附倍数箭头：MRI 6.1 倍、CT 与放疗单位 4.1 倍、医院床位 1.6 倍。"
 + f"{cap_ref('i')}，政府卫生支出对自付份额散点，组均值以菱形标出：无目录 2.58% 与 37.2%，有目录 5.17% 与 22.9%。"
 + f"{cap_ref('j')}，UHC 服务指数分布的经验 CDF，虚线中位数 64 对 82。"
 + f"{cap_ref('k')}，系统容量比值的对数轴条形图，虚线参考线为 1：目录外医生密度低 2.3 倍、护士低 2.6 倍。"
 + f"{cap_ref('l')}，分层危险因素水平：吸烟与肥胖（%）、酒精（每 100 毫升克数），箱体为 IQR、须线为 25-75 分位、菱形为均值；吸烟与肥胖的零差异表明服务缺口不是危险因素的代理。"
 + f"{cap_ref('m')}，死因完整性箱线加抖动，中位数 90.2%（无目录）对 100.0%（有目录）。"
)

methods_en = (
 "The analysis universe was fixed at 185 entities: 183 WHO member states plus 2 territories with complete GLOBOCAN 2024 estimates, defined once at design time and never reweighted (Design and universe). Exposure was CI5 correspondence: an entity is catalogued if any of its registries appears in CI5-X-2022 or CI5-XI-2024, and uncatalogued otherwise (Exposure classification). Survey-reported registry existence was taken from the WHO 2017-2019 national cancer control capacity survey, and the two classifications were held strictly apart: the survey measures whether a registry is reported to exist, the catalogue measures whether it has been submitted and accepted.<br>"
 "Outcomes were revision magnitude, defined as the absolute percentage difference between GLOBOCAN 2022 and 2024 all-cancer age-standardized rates; the four-part Registry Gap Priority Index (health-system weakness, mortality-data gap, revision, burden), whose component association with the composite was quantified by Spearman rank correlation; service, equipment, workforce and financing coverage from WHO UHC and system-capacity sources; and cause-of-death completeness from the WHO mortality database. Group contrasts use the fixed 185-entity denominator throughout; the counterfactual build-out scenario rescales the registry-reporting stratum share under CI5-XII-standard registration in the top-5, top-10 and top-20 RPI-ranked countries, with Monte Carlo scenario ranges. Group differences were described with medians and interquartile ranges, Kruskal-Wallis H across regions and income groups, and group means marked as diamonds where individual countries are plotted. All panels are descriptive cross-classifications and do not assign instruments."
)
methods_zh = (
 "分析全域在设计时一次性固定为 185 个实体：183 个 WHO 成员国加上 2 个有完整 GLOBOCAN 2024 估计的属地，此后不再重加权（设计与全域）。暴露为 CI5 对应关系：实体任一登记处出现在 CI5-X-2022 或 CI5-XI-2024 即为有目录，否则为无目录（暴露分类）。调查申报的登记处存在性取自 WHO 2017-2019 国家癌症控制能力调查，两种分类严格分开：调查测的是是否申报存在，目录测的是是否已提交并被接受。<br>"
 "结局包括：修订幅度，即 GLOBOCAN 2022 与 2024 全癌症年龄标化率的绝对百分比差；四组分登记缺口优先指数（卫生系统薄弱、死亡数据缺口、修订、负担），组分与综合的关联以 Spearman 秩相关量化；来自 WHO UHC 与系统容量来源的服务、设备、人力与筹资覆盖；以及来自 WHO 死亡数据库的死因完整性。组间对比全程使用固定的 185 实体分母；反事实建设情景在前 5、前 10、前 20 个 RPI 排名国家按 CI5-XII 标准登记的假设下重算申报层的份额，附蒙特卡洛情景区间。组间差异以中位数与四分位距描述，跨区域与收入组用 Kruskal-Wallis H，散点图中组均值以菱形标出。所有面板均为描述性交叉分类，不assign因果工具。"
)

results = [
 ("The analysis opened with the size and structure of the catalogue gap itself. Of the fixed 185 entities, 67 (36.2%) had CI5 correspondence and 118 had none, and the uncatalogued side held 16.5% of estimated 2024 all-cancer cases against 16.2% in 2022, so the gap has not closed on its own (" + ref('a') + "). Half of self-reported registries sit outside the catalogue: of 132 countries reporting an existing registry, 63 had correspondence and 69 did not, a 52.3% near-parity that fixes the interpretation of survey-reported existence (" + ref('b') + "). Within the gap set, revision pressure concentrated in identifiable places: median absolute ASR revision was 10.3% uncatalogued versus 5.6% catalogued over the full universe, the largest single revision being 229.5% for Sierra Leone, and the top-15 burden countries spanned 1.5% to 22.6% (" + ref('c') + "). The regional gradient was steep, with medians descending from WPR 3.9% to EMR 18.1% (" + ref('d') + "), and every index component pulled in the same direction, the composite correlating -0.49 with physician density and -0.19 with HDI (" + ref('e') + "). Coverage and burden overlapped only partially, 11 of the top-15 burden countries lacking correspondence (" + ref('f') + "), which is why the index trades burden concentration for system weakness."),
 ("分析从目录缺口自身的规模与结构开始。固定 185 实体中，67 个（36.2%）有 CI5 对应、118 个没有，无目录一侧占 2024 年估算全癌症病例的 16.5%（2022 年为 16.2%），缺口并未自行闭合（" + ref('a') + "）。自报登记处有一半在目录之外：132 个申报存在登记处的国家中 63 个有对应、69 个没有，52.3% 的接近对半固定了调查申报存在性的解释（" + ref('b') + "）。在缺口集合内，修订压力集中在可识别的位置：全全域口径下无目录中位绝对 ASR 修订 10.3% 对有目录 5.6%，最大单国修订为塞拉利昂 229.5%，负担前 15 国横跨 1.5% 至 22.6%（" + ref('c') + "）。区域梯度陡峭，中位数自 WPR 3.9% 至 EMR 18.1%（" + ref('d') + "），且指数每个组分同向拉动，综合指数与医生密度相关 -0.49、与 HDI 相关 -0.19（" + ref('e') + "）。覆盖与负担仅部分重叠，负担前 15 国中 11 个无对应（" + ref('f') + "），这正是指数用负担集中度换系统薄弱度的原因。"),
 ("The second movement followed the gap into the service chain, where the deficit stopped being a registry problem and became a system problem. Across ten WHO-reported services, availability ran systematically lower outside the catalogue, the widest gap being renal transplantation at 24.1% uncatalogued versus 81.2% catalogued (" + ref('g') + "). Equipment told the same story in per-million densities, MRI 6.1-fold and CT and radiotherapy units 4.1-fold lower outside the catalogue, with hospital beds 1.6-fold (" + ref('h') + "). Financing separated in the same direction, group means of 2.58% government health expenditure with 37.2% out-of-pocket uncatalogued against 5.17% and 22.9% catalogued (" + ref('i') + "), and system capacity tracked it, the UHC service index median at 64 uncatalogued versus 82 catalogued (" + ref('j') + ") with physician density 2.3-fold and nurse density 2.6-fold lower outside the catalogue (" + ref('k') + "). The null contrast anchored the interpretation: smoking and obesity prevalences were statistically indistinguishable across strata, 19.2% versus 19.7% and 21.3% versus 23.0%, so the service deficit is not a risk-factor proxy (" + ref('l') + "). Cause-of-death completeness closed the chain at its origin, median 90.2% uncatalogued versus 100.0% catalogued (" + ref('m') + "), completing the picture of a service chain that runs systematically lower outside the catalogue from death certification through financing to care delivery."),
 ("第二乐章沿缺口走进服务链，缺口在这里不再是登记问题，而成为系统问题。十项 WHO 报告服务的可得性在目录外系统性偏低，差距最大的是肾移植，无目录 24.1% 对有目录 81.2%（" + ref('g') + "）。设备以每百万密度讲了同一件事：目录外 MRI 低 6.1 倍、CT 与放疗单位低 4.1 倍、医院床位低 1.6 倍（" + ref('h') + "）。筹资同向分离，组均值为无目录政府卫生支出 2.58%、自付 37.2%，对有目录 5.17% 与 22.9%（" + ref('i') + "）；系统容量同步跟走，UHC 服务指数中位数无目录 64 对有目录 82（" + ref('j') + "），目录外医生密度低 2.3 倍、护士低 2.6 倍（" + ref('k') + "）。零对比锚定了解释：吸烟与肥胖患病率跨层不可区分，19.2% 对 19.7%、21.3% 对 23.0%，服务缺口不是危险因素的代理（" + ref('l') + "）。死因完整性在链条源头收束，中位数无目录 90.2% 对有目录 100.0%（" + ref('m') + "），补齐了从死因证明、筹资到服务递送在目录外系统性偏低的全景。"),
]

res_html = "".join(f'<div class="en">{results[i]}</div><div class="zh">{results[i+1]}</div>' for i in range(0, len(results), 2))

now = datetime.datetime.now()
html = f"""<!DOCTYPE html>
<html lang="zh">
<head><meta charset="utf-8">
<title>Fig.1 三位一体对照页（§2 ↔ §3 ↔ Figure 1，13 面板）</title>
<style>
body{{font-family:"Source Han Serif SC","Noto Serif SC",Georgia,serif;max-width:1080px;margin:2em auto;color:#1c2733;line-height:1.7}}
h1{{font-size:1.3em;border-bottom:3px solid {RED};padding-bottom:.4em}}
h2{{font-size:1.08em;color:{RED};margin-top:2.2em}}
.en{{color:#42576d}}
.zh{{color:#111}}
.figimg{{width:100%;border:1px solid #ccd6e0;padding:8px;background:#fff}}
.cap{{font-size:.9em;background:#faf4f4;padding:1em 1.2em;border-left:4px solid {RED}}}
.meta{{color:#7d8b99;font-size:.85em}}
</style></head>
<body>
<h1>第 1 部分｜§2（Methods）↔ §3（Results）↔ Figure 1（13 面板 a–m）</h1>
<p class="meta">三块结构：方法＋结果＋图。§3 按面板 a→m 讲解顺序，一面板一句完整陈述句；中文逐句全文翻译 0 省略；单文件自包含。生成={now:%Y%m%d_%H%M}</p>

<img src="data:image/png;base64,{b64}" class="figimg" alt="Figure 1 v11">

<h2>Figure 1 图注（双语全文）</h2>
<p class="cap"><span class="en">{cap_en}</span><br><br><span class="zh">{cap_zh}</span></p>

<h2>§2 Methods（EN 全文＋中文全文）</h2>
<div class="en">{methods_en}</div>
<div class="zh">{methods_zh}</div>

<h2>§3 Results（EN 全文＋中文全文；按面板讲解顺序 a→m，逻辑链贯通）</h2>
{res_html}
</body></html>"""

out = f"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201/04_output/figures/Fig1_trinity_{now:%Y%m%d_%H%M}.html"
open(out, "w", encoding="utf-8").write(html)
print("written", out, len(html))
