# Figure 1 v11 - 13 panels / 13 chart types a-m, quantitative grid (SYS-113 + nature-figure contract)
# Design fixes over v10: tight gutter discipline, no floating white-mask labels,
# every glyph >=5pt, single figure-level legend, 13 distinct chart types kept 1:1.
import os, csv, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch

TB = r"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201"
OUT = os.path.join(TB, "04_output", "figures")
CODE = os.path.join(TB, "03_code")
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "pdf.fonttype": 42, "svg.fonttype": "none",
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 1.8, "ytick.major.size": 1.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False,
})
INK="#2B2B2B"; GREY="#9A9A9A"
TEAL="#2B7A8C"; TEAL_L="#BFDBE0"; RED="#C05B4D"; RED_L="#EDD5CF"

def load(n): return list(csv.DictReader(open(os.path.join(CODE,n),encoding="utf-8")))
def fnum(v):
    try: return float(v)
    except: return None
master = list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_v4_top20.csv"),encoding="utf-8")))

# v11 layout: 6 rows x 6 cols; top hero row (a-b) taller
fig = plt.figure(figsize=(183/25.4, 247/25.4))
gs = GridSpec(6, 6, figure=fig, height_ratios=[0.78,1.0,0.88,1.0,1.0,0.86],
              hspace=0.46, wspace=0.62, left=0.115, right=0.985, top=0.962, bottom=0.048)
LBL={}
def panel_label(ax, L):
    LBL[L]=ax
def style_ax(ax):
    ax.tick_params(labelsize=5.8, length=1.8, width=0.6, colors=INK, pad=2.6)
    ax.xaxis.label.set_size(6.4); ax.yaxis.label.set_size(6.4)
rng = np.random.default_rng(42)

# ---- a HERO: uncatalogued share trend + strata gap (grouped bars + error bar) ----
ax = fig.add_subplot(gs[0,0:3])
ax.bar([0],[16.2],width=0.5,color=RED_L,edgecolor="white",linewidth=0.4)
ax.bar([1],[16.5],width=0.5,color=RED,edgecolor="white",linewidth=0.4)
ax.bar([2],[11.7],width=0.5,color=RED,edgecolor="white",linewidth=0.4)
ax.bar([3],[5.9],width=0.5,color=TEAL,edgecolor="white",linewidth=0.4)
ax.errorbar(3,5.9,yerr=[[1.6],[1.5]],fmt="none",ecolor=INK,elinewidth=0.8,capsize=2.2)
ax.annotate("", xy=(2.98,7.6), xytext=(2.35,12.6),
            arrowprops=dict(arrowstyle="-|>,head_width=0.15,head_length=0.4", color=INK, lw=0.7,
                            connectionstyle="arc3,rad=-0.3", shrinkA=2, shrinkB=3))
ax.text(2.30,19.2,"-5.8 pp", fontsize=5.4, color=INK, ha="right", va="top")
ax.set_xticks([0,1,2,3]); ax.set_xticklabels(["CI5-X-2022","CI5-XI-2024","Stratum\nnow","Top-20\nbuild-out"],fontsize=5.6)
ax.set_ylabel("Uncatalogued share (%)"); ax.set_ylim(0,21)
panel_label(ax,"a"); style_ax(ax)

# ---- b registry cohorts over time (stacked area) ----
ax = fig.add_subplot(gs[0,3:6])
reg_year=list(csv.DictReader(open(r"D:/20260905 biomni cancer epidemiology/05_BJC_Submission_20261029/03_Figures_R/source_data/Fig3_year_counts.csv",encoding="utf-8")))
years=sorted({r["yearf"] for r in reg_year})
no_c=np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="No corr.") for y in years])
with_c=np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="With CI5") for y in years])
xs=np.arange(len(years))
ax.stackplot(xs, with_c, no_c, colors=[TEAL_L, RED_L], edgecolor="none")
ax.plot(xs, with_c, color=TEAL, lw=0.7)
ax.plot(xs, with_c+no_c, color=RED, lw=0.7)
ax.set_xticks(xs[::15]); ax.set_xticklabels([years[i] for i in range(0,len(years),15)],fontsize=5.4)
ax.set_xlim(xs[0], xs[-1]+4)
ax.set_ylabel("New PBCRs"); ax.set_xlabel("Registry start year")
panel_label(ax,"b"); style_ax(ax)

# ---- c top-15 RPI ranking (horizontal lollipop) ----
ax = fig.add_subplot(gs[1,0:2])
s11t=list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_rpi_top15.csv"),encoding="utf-8")))
names={"United States of America":"USA","Iran (Islamic Republic of)":"Iran","Russian Federation":"Russia","Republic of Korea":"S. Korea","United Kingdom":"UK"}
top15=list(reversed(s11t))   # lowest at bottom, highest at top
ys=np.arange(len(top15))
vals=[fnum(r["RPI"]) for r in top15]
for y,v in zip(ys,vals): ax.plot([0,v],[y,y],color=TEAL_L,linewidth=1.5,zorder=1)
ax.scatter(vals,ys,s=17,color=TEAL,zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([names.get(r["country"],r["country"]) for r in top15],fontsize=5.4)
ax.tick_params(axis="y",pad=3.0)
ax.set_xlabel("Registry Gap Priority Index (top 15 of 69)"); ax.set_xlim(0,0.60)
ax.set_xticks([0,0.2,0.4,0.6])
panel_label(ax,"c"); style_ax(ax)
ax.tick_params(axis="y",labelsize=5.0,pad=3.0)

# ---- d RPI by WHO region (violin) ----
ax = fig.add_subplot(gs[1,2:4])
REGIONS=["AFR","AMR","EMR","EUR","SEAR","WPR"]
ABBR={"African Region":"AFR","Region of the Americas":"AMR","Eastern Mediterranean Region":"EMR",
      "European Region":"EUR","South-East Asia Region":"SEAR","Western Pacific Region":"WPR"}
rr=list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_rpi_region.csv"),encoding="utf-8")))
revs={rg:[fnum(r["RPI"]) for r in rr if ABBR.get(r["who_region"])==rg and fnum(r["RPI"]) is not None] for rg in REGIONS}
order=sorted(REGIONS,key=lambda rg:np.median(revs[rg]))
data=[revs[rg] for rg in order]
bp=ax.violinplot(data,positions=range(len(order)),widths=0.9,showmedians=True)
for body in bp["bodies"]: body.set_facecolor(TEAL_L); body.set_alpha(0.85); body.set_edgecolor("none")
bp["cmedians"].set_color(INK); bp["cmedians"].set_linewidth(0.9)
for k in ["cbars","cmins","cmaxes"]: bp[k].set_color(GREY); bp[k].set_linewidth(0.5)
ax.set_ylim(0,0.60); ax.set_yticks([0,0.2,0.4,0.6])
ax.set_xticks(range(len(order))); ax.set_xticklabels(order,fontsize=5.6)
ax.set_ylabel("Registry Gap Priority Index")
panel_label(ax,"d"); style_ax(ax)

# ---- e RPI component vs composite, Spearman stem (all positive) ----
ax = fig.add_subplot(gs[1,4:6])
sp=sorted(list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_rpi_components.csv"),encoding="utf-8"))),key=lambda r:float(r["rho_spearman"]))
ys=np.arange(len(sp)); rhos=[float(r["rho_spearman"]) for r in sp]
SHORT={"health-system weakness":"Health-system\nweakness","mortality-data gap":"Mortality-data\ngap",
       "two-year change":"Two-year\nchange","burden":"Burden"}
ax.hlines(ys, 0, rhos, color=TEAL, linewidth=1.0)
ax.scatter(rhos, ys, marker="D", s=14, color=TEAL, zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([SHORT.get(r["component"],r["component"]) for r in sp],fontsize=5.4)
ax.tick_params(axis="y",pad=3.0)
ax.axvline(0,color=GREY,lw=0.6); ax.set_xlim(0,0.85); ax.set_xticks([0,0.2,0.4,0.6,0.8])
for y,v in zip(ys,rhos): ax.text(v+0.03,y,f"{v:.3f}",fontsize=5.2,va="center",color=INK)
ax.set_xlabel("Spearman rho with composite")
panel_label(ax,"e"); style_ax(ax)

# ---- f leave-one-component-out top-20 retention ----
ax = fig.add_subplot(gs[2,0:2])
loo=list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_loo_retention.csv"),encoding="utf-8")))
SHORTL={"health-system weakness":"without health-system\nweakness","mortality-data gap":"without mortality-data\ngap",
        "two-year change":"without two-year\nchange","burden":"without\nburden"}
order_f=sorted(loo,key=lambda r:float(r["retention"]))
ys=np.arange(len(order_f)); rets=[float(r["retention"]) for r in order_f]
ax.barh(ys,rets,color=TEAL_L,edgecolor=TEAL,linewidth=0.8,height=0.62,zorder=2)
ax.scatter(rets,ys,s=13,color=TEAL,zorder=3)
for y,r,v in zip(ys,order_f,rets):
    ax.text(v-0.02,y,f"{r['overlap_n']}/20",fontsize=5.4,va="center",ha="right",color=INK)
ax.set_yticks(ys); ax.set_yticklabels([SHORTL.get(r["dropped_component"],r["dropped_component"]) for r in order_f],fontsize=5.4)
ax.tick_params(axis="y",pad=3.0)
ax.set_xlim(0,1.0); ax.set_xticks([0,0.25,0.5,0.75,1.0])
ax.set_xticklabels(["0","25","50","75","100%"])
ax.set_xlabel("Top-20 retained after dropping one component")
panel_label(ax,"f"); style_ax(ax)

# ---- g service diverging bars, labels OUTSIDE the bar field ----
ax = fig.add_subplot(gs[2,2:4])
sv=sorted(load("fig1_panel_j_services.csv"),key=lambda r:float(r["catalogued_pct"])-float(r["uncatalogued_pct"]))
ys=np.arange(len(sv))
cv=[float(r["catalogued_pct"]) for r in sv]; uv=[float(r["uncatalogued_pct"]) for r in sv]
ax.barh(ys, [-u for u in uv], height=0.55, color=RED, edgecolor="none")
ax.barh(ys, cv, height=0.55, color=TEAL, edgecolor="none")
ax.axvline(0, color=INK, lw=0.6)
ax.set_xlim(-104,120)   # reserve right margin for direct labels
ax.set_ylim(-0.8, len(sv)-0.2)
short={"Cervical screening programme":"Cx screening","Breast screening programme":"Breast screening",
       "Chemotherapy availability":"Chemotherapy","Dialysis availability":"Dialysis",
       "Breast screening at PHC":"Breast scr. PHC","Radiotherapy accessibility":"Radiotherapy",
       "Bowel screening at PHC":"Bowel scr. PHC","Renal transplant availability":"Renal transplant",
       "Oral morphine availability":"Oral morphine","Palliative care at PHC":"Palliative care"}
ax.set_yticks(ys); ax.set_yticklabels([])
for i,r in enumerate(sv):
    d=float(r["catalogued_pct"])-float(r["uncatalogued_pct"])
    ax.text(102, ys[i], f"+{d:.0f}", ha="left", va="center", fontsize=5.6, color=INK)
ax.set_xticks([-100,-50,0,50,100]); ax.set_xticklabels(["100","50","0","50","100"],fontsize=5.4)
ax.set_xlabel("Countries reporting service (%)  uncatalogued <- | -> catalogued")
panel_label(ax,"g"); style_ax(ax)

# ---- h equipment dumbbell (log) ----
ax = fig.add_subplot(gs[2,4:6])
eq=sorted(load("fig1_panel_k_equipment.csv"),key=lambda r:float(r["catalogued_mean"])/float(r["uncatalogued_mean"]))
ys=np.arange(len(eq))
cm=[float(r["catalogued_mean"]) for r in eq]; um=[float(r["uncatalogued_mean"]) for r in eq]
for y,a,b in zip(ys,um,cm): ax.plot([a,b],[y,y],color=GREY,lw=1.2,zorder=1)
ax.scatter(um,ys,s=15,color=RED,zorder=3); ax.scatter(cm,ys,s=15,color=TEAL,zorder=3)
for y,u,c in zip(ys,um,cm):
    ax.annotate("", xy=(c,y+0.22), xytext=(u,y+0.22),
                arrowprops=dict(arrowstyle="-|>,head_width=0.12,head_length=0.35", color=GREY, lw=0.5, shrinkA=1, shrinkB=1))
    ax.text(np.sqrt(u*c), y+0.30, f"{c/u:.1f}x", fontsize=5.0, ha="center", va="bottom", color=INK)
ax.set_yticks(ys); ax.set_yticklabels([{"CT scanners":"CT","MRI units":"MRI","Radiotherapy units":"Radioth.","Hospital beds":"Beds"}.get(r["item"],r["item"]) for r in eq],fontsize=5.6)
ax.tick_params(axis="y",pad=3.0)
ax.set_xscale("log"); ax.set_xlim(0.8,60)
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.tick_params(axis="x",which="minor",length=0)
ax.set_xlabel("Per million (log scale)")
panel_label(ax,"h"); style_ax(ax)

# ---- i financing scatter ----
ax = fig.add_subplot(gs[3,0:2])
fin=load("fig1_panel_l_financing.csv")
for grp,col in [(True,TEAL),(False,RED)]:
    xs2=[float(r["govt_exp_gdp"]) for r in fin if r["catalogued"]==str(grp)]
    ys2=[float(r["oop_pct_che"]) for r in fin if r["catalogued"]==str(grp)]
    ax.scatter(xs2,ys2,s=5.5,alpha=0.45,color=col,edgecolors="none")
    ax.scatter([np.mean(xs2)],[np.mean(ys2)],s=55,marker="D",color=col,edgecolors=INK,linewidths=0.7,zorder=5)
ax.set_xlabel("Government health expenditure (% GDP)"); ax.set_ylabel("Out-of-pocket share (% CHE)")
panel_label(ax,"i"); style_ax(ax)

# ---- j UHC ECDF ----
ax = fig.add_subplot(gs[3,2:4])
uhc=load("fig1_panel_m_uhc.csv")
u_cat=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="True"]
u_unc=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="False"]
def ecdf(v):
    x=np.sort(np.asarray(v)); return x, np.arange(1,len(x)+1)/len(x)
x1,y1=ecdf(u_unc); x2,y2=ecdf(u_cat)
ax.step(x1,y1,where="post",color=RED,lw=1.1)
ax.step(x2,y2,where="post",color=TEAL,lw=1.1)
ax.fill_between(x1,0,y1,step="post",color=RED_L,alpha=0.5)
ax.fill_between(x2,0,y2,step="post",color=TEAL_L,alpha=0.5)
med_u=np.median(u_unc); med_c=np.median(u_cat)
ax.vlines([med_u,med_c],[0,0],[0.5,0.5],color=[RED,TEAL],lw=0.7,linestyle=":")
ax.set_xlabel("UHC service index"); ax.set_ylabel("Empirical CDF")
ax.set_xlim(20,100); ax.set_ylim(0,1.02)
panel_label(ax,"j"); style_ax(ax)

# ---- k workforce ratio bars (log, ref=1) ----
ax = fig.add_subplot(gs[3,4:6])
sw=load("fig1_panel_m_system.csv")
ys=np.arange(len(sw))
cm=[float(r["catalogued_mean"]) for r in sw]; um=[float(r["uncatalogued_mean"]) for r in sw]
ratios=[c/u for u,c in zip(um,cm)]
ax.barh(ys, ratios, height=0.5, color=TEAL_L, edgecolor=TEAL, linewidth=0.5)
ax.axvline(1, color=RED, lw=0.9, linestyle="--")
ax.set_yticks(ys); ax.set_yticklabels([{"Hospital beds":"Beds","Govt health exp":"Govt exp","Physicians":"Phys.","Nurses":"Nurses"}.get(r["item"],r["item"]) for r in sw],fontsize=5.6)
ax.tick_params(axis="y",pad=4.0)
ax.set_xscale("log"); ax.set_xlim(0.8, 14)
ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v,_: f"{v:g}"))
ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter()); ax.tick_params(axis="x",which="minor",length=0)
ax.set_xlabel("Catalogued : uncatalogued (log, ref = 1)")
panel_label(ax,"k"); style_ax(ax)

# ---- l risk factors: paired half-boxes + mean markers (null contrast) ----
ax = fig.add_subplot(gs[4,0:3])
rf=load("fig1_panel_o_riskfactors.csv")
groups=[("False",RED,RED_L,"Uncat."),("True",TEAL,TEAL_L,"Cat.")]
xt=[]; xtl=[]
for k,(nm,cn,sc) in enumerate([("Smoking","smoking_pct",1.0),("Obesity","obesity_pct",1.0),("Alcohol","alcohol_lpc",10.0)]):
    for gi,(gv,ec,fc,glab) in enumerate(groups):
        v=[float(r[cn])*sc for r in rf if r["catalogued"]==gv]
        x=k+(gi-0.5)*0.36
        bp=ax.boxplot([v],positions=[x],widths=0.30,patch_artist=True,showfliers=False,whis=(25,75),
                      medianprops=dict(color=INK,lw=0.8),boxprops=dict(lw=0.5),
                      whiskerprops=dict(lw=0.5),capprops=dict(lw=0.5))
        bp["boxes"][0].set_facecolor(fc); bp["boxes"][0].set_alpha(0.9); bp["boxes"][0].set_edgecolor(ec)
        m=np.mean(v)
        ax.scatter([x],[m],marker="D",s=11,color=ec,zorder=5)
    xt.append(k); xtl.append(nm)
ax.set_xticks(xt); ax.set_xticklabels(xtl,fontsize=5.8)
ax.set_ylabel("Prevalence (%); alcohol (g/100 mL)"); ax.set_ylim(0,170)
ax.text(0.02,0.97,"boxes: IQR; whiskers 25-75th pct", fontsize=5.0, color=GREY, transform=ax.transAxes, va="top")
panel_label(ax,"l"); style_ax(ax)

# ---- m COD box + jitter ----
ax = fig.add_subplot(gs[4,3:6])
cq=load("fig1_panel_n_codquality.csv")
for j,(col,fill) in enumerate([(RED,RED_L),(TEAL,TEAL_L)]):
    vs=[float(r["cod_completeness"]) for r in cq if r["catalogued"]==str(j==0)]
    bp=ax.boxplot([vs],positions=[j],widths=0.5,patch_artist=True,showfliers=False,
                  medianprops=dict(color=INK,lw=0.9),boxprops=dict(lw=0.6),whiskerprops=dict(lw=0.6),capprops=dict(lw=0.6))
    bp["boxes"][0].set_facecolor(fill); bp["boxes"][0].set_alpha(0.85); bp["boxes"][0].set_edgecolor(col)
    jt=rng.uniform(-0.14,0.14,len(vs))
    ax.scatter(np.full(len(vs),j)+jt,vs,s=2.4,color=col,alpha=0.5,edgecolors="none")
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."],fontsize=6.2)
ax.set_ylabel("COD completeness (%)"); ax.set_ylim(0,108); ax.set_xlim(-0.55,1.75)
panel_label(ax,"m"); style_ax(ax)

fig.legend(handles=[Patch(fc=TEAL,ec="none",label="Catalogued"),Patch(fc=RED,ec="none",label="Uncatalogued"),mpl.lines.Line2D([0],[0],color=GREY,lw=0.8,label="Paired country (f)")],
    loc="upper right", bbox_to_anchor=(0.985,0.9995), ncol=2, fontsize=6.2, frameon=False, handlelength=1.0, handletextpad=0.4, columnspacing=1.2)

fig.canvas.draw()
for letter,ax in LBL.items():
    bb=ax.get_position()
    fig.text(bb.x0-0.022, bb.y1+0.005, letter, fontsize=8.5, fontweight="bold", va="bottom", ha="left")

import sys
sys.path.insert(0, r"C:/Users/admin/.workbuddy/skills/lab-figure/references/nature-figure/scripts")
from audit_panel_alignment import require_matplotlib_panel_alignment
require_matplotlib_panel_alignment(fig, json_out=os.path.join(OUT,"Fig1_v11.alignment.json"),
    overlay_svg=os.path.join(OUT,"Fig1_v11.alignment.svg"), tolerance_pt=1.5, gutter_tolerance_pt=1.5, strict=True)

base=os.path.join(OUT,"Fig1_v11_13panel")
fig.savefig(base+".svg", bbox_inches=None)
fig.savefig(base+".pdf", bbox_inches=None)
fig.savefig(base+".png", dpi=600, bbox_inches=None)
fig.savefig(base+".tiff", dpi=600, bbox_inches=None)
print("Fig1 v11 exported: 183x247mm")
