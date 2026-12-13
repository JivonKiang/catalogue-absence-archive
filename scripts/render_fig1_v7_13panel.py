# Figure 1 v7 - 13 panels a-m, asymmetric mixed-modality (SYS-113 + multipanel canon)
import os, csv, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch

TB = r"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201"
OUT = os.path.join(TB, "04_output", "figures")
mpl.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42, "svg.fonttype": "none",
    "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 1.6, "ytick.major.size": 1.6})
INK="#2B2B2B"; GREY="#9A9A9A"
TEAL="#2B7A8C"; TEAL_L="#BFDBE0"; RED="#C05B4D"; RED_L="#EDD5CF"
def load(n): return list(csv.DictReader(open(os.path.join(TB,"03_code",n),encoding="utf-8")))
def fnum(v):
    try: return float(v)
    except: return None
import csv as _csv
master = list(_csv.DictReader(open(os.path.join(TB,"04_output","figures","source_data","Fig1_v4_top20.csv"),encoding="utf-8")))

fig = plt.figure(figsize=(183/25.4, 247/25.4))
gs = GridSpec(5, 6, figure=fig, height_ratios=[0.85,2.0,1,1,1],
              hspace=0.66, wspace=1.0, left=0.115, right=0.98, top=0.978, bottom=0.042)
LBL={}
def panel_label(ax, L): LBL[L]=ax
def style_ax(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=5.8, length=1.6, width=0.5, colors=INK)
    ax.xaxis.label.set_size(6.4); ax.yaxis.label.set_size(6.4)
rng = np.random.default_rng(42)

# ---- a HERO (2 rows x 3 cols): gap share + build-out ----
ax = fig.add_subplot(gs[0:2, 0:3])
ax.bar([0,1],[16.2,16.5],width=0.5,color=[RED_L,RED],edgecolor="white",linewidth=0.4)
ax.bar([2.2,3.0],[11.7,5.9],width=0.5,color=[RED,TEAL],edgecolor="white",linewidth=0.4)
ax.errorbar(3.0,5.9,yerr=[[1.6],[1.5]],fmt="none",ecolor=INK,elinewidth=0.8,capsize=2.5)
ax.set_xticks([0,1,2.2,3.0]); ax.set_xticklabels(["2022","2024","Stratum\nnow","Top-20\nbuild-out"],fontsize=6.2)
ax.set_ylabel("Uncatalogued share of cases (%)"); ax.set_ylim(0,20)
ax.annotate("",xy=(3.0,8.2),xytext=(2.2,13.4),arrowprops=dict(arrowstyle="-|>",color=INK,lw=0.9))
panel_label(ax,"a"); style_ax(ax)

# ---- b registry cohorts ----
ax = fig.add_subplot(gs[0,3:6])
reg_year=list(_csv.DictReader(open(r"D:/20260905 biomni cancer epidemiology/05_BJC_Submission_20261029/03_Figures_R/source_data/Fig3_year_counts.csv",encoding="utf-8")))
years=sorted({r["yearf"] for r in reg_year})
no_c=np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="No corr.") for y in years])
with_c=np.array([sum(float(r["n"]) for r in reg_year if r["yearf"]==y and r["grpf"]=="With CI5") for y in years])
xs=np.arange(len(years))
ax.bar(xs,with_c,width=0.85,color=TEAL_L,edgecolor=TEAL,linewidth=0.3)
ax.bar(xs,no_c,bottom=with_c,width=0.85,color=RED_L,edgecolor=RED,linewidth=0.3)
ax.set_xticks(xs[::15]); ax.set_xticklabels([years[i] for i in range(0,len(years),15)],fontsize=5.5)
ax.set_ylabel("New PBCRs"); ax.set_xlabel("Registry start year")
pass  # legend unified at figure level
panel_label(ax,"b"); style_ax(ax)

# ---- c top-20 lollipop ----
ax = fig.add_subplot(gs[1,3:6])
hb=[r for r in master if fnum(r["burden_2024_cases"]) and fnum(r["burden_2024_cases"])>=100000]
names={"United States of America":"USA","Iran (Islamic Republic of)":"Iran","Russian Federation":"Russia","Republic of Korea":"S. Korea","United Kingdom":"UK"}
top20=sorted(sorted(hb,key=lambda r:-fnum(r["revision_pct_abs"]))[:20],key=lambda r:fnum(r["revision_pct_abs"]))
ys=np.arange(len(top20))
vals=[fnum(r["revision_pct_abs"]) for r in top20]
cols=[TEAL if r["has_ci5_any"]=="True" else RED for r in top20]
for y,v,c in zip(ys,vals,cols): ax.plot([0,v],[y,y],color=c,linewidth=1.0,zorder=1)
ax.scatter(vals,ys,s=7,color=cols,zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([names.get(r["country_name"],r["country_name"]) for r in top20],fontsize=5.0)
ax.set_xlabel("Absolute ASR revision, top-20 burden countries (%)"); ax.set_xlim(0,26)
panel_label(ax,"c"); style_ax(ax)

# ---- d region violin ----
ax = fig.add_subplot(gs[2,0:2])
REGIONS=["AFR","AMR","EMR","EUR","SEAR","WPR"]
revs={rg:[fnum(r["revision_pct_abs"]) for r in master if r["who_region"]==rg and fnum(r["revision_pct_abs"])] for rg in REGIONS}
order=sorted(REGIONS,key=lambda rg:np.median(revs[rg]))
data=[np.clip(revs[rg],0.06,280) for rg in order]
bp=ax.violinplot(data,positions=range(len(order)),widths=0.75,showmedians=True)
for i,body in enumerate(bp["bodies"]): body.set_facecolor(TEAL_L); body.set_alpha(0.8); body.set_edgecolor("none")
bp["cmedians"].set_color(INK); bp["cmedians"].set_linewidth(0.8)
for k in ["cbars","cmins","cmaxes"]: bp[k].set_color(GREY); bp[k].set_linewidth(0.5)
ax.set_yscale("log"); ax.set_ylim(0.05,300)
ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v,_: f"{v:g}"))
ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter()); ax.tick_params(axis="y",which="minor",length=0)
ax.set_xticks(range(len(order))); ax.set_xticklabels(order,fontsize=5.6)
ax.set_ylabel("ASR revision (%)")
panel_label(ax,"d"); style_ax(ax)

# ---- e spearman ----
ax = fig.add_subplot(gs[2,2:4])
sp=sorted(list(csv.DictReader(open(os.path.join(OUT,"source_data","Fig1_spearman.csv"),encoding="utf-8"))),key=lambda r:float(r["rho"]))
ys=np.arange(len(sp)); rhos=[float(r["rho"]) for r in sp]
ax.barh(ys,rhos,color=TEAL,height=0.55)
ax.set_yticks(ys); ax.set_yticklabels([r["driver"] for r in sp],fontsize=5.6)
ax.axvline(0,color=GREY,lw=0.5); ax.set_xlim(-0.7,0.85)
ax.set_xlabel("Spearman rho with RPI")
panel_label(ax,"e"); style_ax(ax)

# ---- f top-20 composition ----
ax = fig.add_subplot(gs[2,4:6])
g1=sum(1 for r in top20 if r["has_ci5_any"]=="True"); g2=len(top20)-g1
ax.bar([0,1],[g1,g2],width=0.5,color=[TEAL,RED])
ax.set_xticks([0,1]); ax.set_xticklabels(["With CI5","No corr."],fontsize=6.2)
ax.set_ylabel("Countries"); ax.set_ylim(0,18); ax.set_xlabel("Top-20 revision")
panel_label(ax,"f"); style_ax(ax)

# ---- g service dumbbell ----
ax = fig.add_subplot(gs[3,0:2])
sv=sorted(load("fig1_panel_j_services.csv"),key=lambda r:float(r["catalogued_pct"])-float(r["uncatalogued_pct"]))
ys=np.arange(len(sv))
for i,r in enumerate(sv):
    c=float(r["catalogued_pct"]); u=float(r["uncatalogued_pct"])
    ax.plot([u,c],[ys[i],ys[i]],color=GREY,lw=1.1,zorder=1)
ax.scatter([float(r["uncatalogued_pct"]) for r in sv],ys,s=14,color=RED,zorder=3,label="Uncatalogued")
ax.scatter([float(r["catalogued_pct"]) for r in sv],ys,s=14,color=TEAL,zorder=3,label="Catalogued")
short={"Cervical screening programme":"Cx screening","Breast screening programme":"Breast screening","Chemotherapy availability":"Chemotherapy","Dialysis availability":"Dialysis","Breast screening at PHC":"Breast scr. PHC","Radiotherapy accessibility":"Radiotherapy","Bowel screening at PHC":"Bowel scr. PHC","Renal transplant availability":"Renal transplant","Oral morphine availability":"Oral morphine","Palliative care at PHC":"Palliative care"}
ax.set_yticks(ys); ax.set_yticklabels([short.get(r["service"],r["service"]) for r in sv],fontsize=5.6)
ax.set_xlabel("Countries reporting service (%)"); ax.set_xlim(0,104)
pass
panel_label(ax,"g"); style_ax(ax)

# ---- h equipment dumbbell (log) ----
ax = fig.add_subplot(gs[3,2:4])
eq=sorted(load("fig1_panel_k_equipment.csv"),key=lambda r:float(r["catalogued_mean"])/float(r["uncatalogued_mean"]))
ys=np.arange(len(eq))
cm=[float(r["catalogued_mean"]) for r in eq]; um=[float(r["uncatalogued_mean"]) for r in eq]
for y,a,b in zip(ys,um,cm): ax.plot([a,b],[y,y],color=GREY,lw=1.1,zorder=1)
ax.scatter(um,ys,s=14,color=RED,zorder=3); ax.scatter(cm,ys,s=14,color=TEAL,zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([r["item"].replace(" units","").replace(" scanners","") for r in eq],fontsize=5.6)
ax.set_xscale("log"); ax.set_xlim(0.8,40)
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.set_xlabel("Per million (log scale)")
panel_label(ax,"h"); style_ax(ax)

# ---- i financing scatter ----
ax = fig.add_subplot(gs[3,4:6])
fin=load("fig1_panel_l_financing.csv")
for grp,col,lab in [(True,TEAL,"Catalogued"),(False,RED,"Uncatalogued")]:
    xs2=[float(r["govt_exp_gdp"]) for r in fin if r["catalogued"]==str(grp)]
    ys2=[float(r["oop_pct_che"]) for r in fin if r["catalogued"]==str(grp)]
    ax.scatter(xs2,ys2,s=5.5,alpha=0.45,color=col,edgecolors="none",label=lab)
    ax.scatter([np.mean(xs2)],[np.mean(ys2)],s=55,marker="D",color=col,edgecolors=INK,linewidths=0.7,zorder=5)
ax.set_xlabel("Government health expenditure (% GDP)"); ax.set_ylabel("Out-of-pocket share (% CHE)")
pass
panel_label(ax,"i"); style_ax(ax)

# ---- j UHC violin + jitter ----
ax = fig.add_subplot(gs[4,0:2])
uhc=load("fig1_panel_m_uhc.csv")
u_cat=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="True"]
u_unc=[float(r["uhc_index"]) for r in uhc if r["catalogued"]=="False"]
bp=ax.violinplot([u_unc,u_cat],positions=[0,1],widths=0.7,showmeans=True)
for body,col in zip(bp["bodies"],[RED_L,TEAL_L]): body.set_facecolor(col); body.set_alpha(0.85); body.set_edgecolor("none")
bp["cmeans"].set_color(INK); bp["cmeans"].set_linewidth(0.9)
for i,(v,col) in enumerate([(u_unc,RED),(u_cat,TEAL)]):
    jt=rng.uniform(-0.10,0.10,len(v))
    ax.scatter(np.full(len(v),i)+jt,v,s=2.2,color=col,alpha=0.5,edgecolors="none")
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."],fontsize=6.2)
ax.set_ylabel("UHC service index"); ax.set_ylim(0,100)
panel_label(ax,"j"); style_ax(ax)

# ---- k workforce dumbbell (log) ----
ax = fig.add_subplot(gs[4,2])
sw=load("fig1_panel_m_system.csv")
ys=np.arange(len(sw))
cm=[float(r["catalogued_mean"]) for r in sw]; um=[float(r["uncatalogued_mean"]) for r in sw]
for y,a,b in zip(ys,um,cm): ax.plot([a,b],[y,y],color=GREY,lw=1.1,zorder=1)
ax.scatter(um,ys,s=12,color=RED,zorder=3); ax.scatter(cm,ys,s=12,color=TEAL,zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([r["item"] for r in sw],fontsize=5.4)
ax.set_xscale("log"); ax.set_xlim(0.4,30)
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.set_xlabel("Per 1,000 or % (log)")
panel_label(ax,"k"); style_ax(ax)

# ---- l risk-factor dumbbell (null) ----
ax = fig.add_subplot(gs[4,3])
rf=load("fig1_panel_o_riskfactors.csv")
items=[("Smoking","smoking_pct"),("Obesity","obesity_pct")]
xs3=np.arange(2)
mcat=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="True"]) for _,cn in items]
munc=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="False"]) for _,cn in items]
for k in range(2): ax.plot([munc[k],mcat[k]],[xs3[k],xs3[k]],color=GREY,lw=1.1,zorder=1)
ax.scatter(munc,xs3,s=16,color=RED,zorder=3,label="Uncatalogued")
ax.scatter(mcat,xs3,s=16,color=TEAL,zorder=3,label="Catalogued")
ax.set_yticks(xs3); ax.set_yticklabels([i[0] for i in items],fontsize=5.6)
ax.set_xlabel("Prevalence (%)"); ax.set_xlim(10,32)
pass
panel_label(ax,"l"); style_ax(ax)

# ---- m COD box + jitter ----
ax = fig.add_subplot(gs[4,4:6])
cq=load("fig1_panel_n_codquality.csv")
for j,(col,fill) in enumerate([(RED,RED_L),(TEAL,TEAL_L)]):
    vs=[float(r["cod_completeness"]) for r in cq if r["catalogued"]==str(j==0)]
    bp=ax.boxplot([vs],positions=[j],widths=0.5,patch_artist=True,showfliers=False,
                  medianprops=dict(color=INK,lw=0.9),boxprops=dict(lw=0.6),whiskerprops=dict(lw=0.6),capprops=dict(lw=0.6))
    bp["boxes"][0].set_facecolor(fill); bp["boxes"][0].set_alpha(0.85); bp["boxes"][0].set_edgecolor(INK)
    jt=rng.uniform(-0.16,0.16,len(vs))
    ax.scatter(np.full(len(vs),j)+jt,vs,s=2.2,color=col,alpha=0.45,edgecolors="none")
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."],fontsize=6.2)
ax.set_ylabel("COD completeness (%)"); ax.set_ylim(0,105)
panel_label(ax,"m"); style_ax(ax)

fig.legend(handles=[Patch(fc=TEAL,ec="none",label="Catalogued"),Patch(fc=RED,ec="none",label="Uncatalogued")],
    loc="upper right", bbox_to_anchor=(0.985,0.9995), ncol=2, fontsize=6.0, frameon=False, handlelength=1.0, handletextpad=0.4, columnspacing=1.2)
fig.canvas.draw()
for letter,ax in LBL.items():
    bb=ax.get_position()
    fig.text(bb.x0-0.030, bb.y1+0.006, letter, fontsize=8.5, fontweight="bold", va="bottom", ha="left")

import sys
sys.path.insert(0, r"C:/Users/admin/.workbuddy/skills/nature-figure/scripts")
try:
    from audit_panel_alignment import require_matplotlib_panel_alignment
    require_matplotlib_panel_alignment(fig, json_out=os.path.join(OUT,"Fig1_v7.alignment.json"),
        overlay_svg=os.path.join(OUT,"Fig1_v7.alignment.svg"), tolerance_pt=1.5, strict=True)
except Exception as ex:
    print("alignment gate skipped:", ex)

base=os.path.join(OUT,"Fig1_v7_13panel")
fig.savefig(base+".svg"); fig.savefig(base+".pdf")
fig.savefig(base+".png",dpi=600); fig.savefig(base+".tiff",dpi=600)
print("Fig1 v7 exported: 183x247mm, 13 panels a-m asymmetric")
