# -*- coding: utf-8 -*-
import io, os
src = open(r"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201/03_code/render_fig1_v8_13panel.py", encoding="utf-8").read()
R = []
# b stacked bar -> stacked area (type 2)
R.append(('''ax.bar(xs,with_c,width=0.85,color=TEAL_L,edgecolor=TEAL,linewidth=0.3)
ax.bar(xs,no_c,bottom=with_c,width=0.85,color=RED_L,edgecolor=RED,linewidth=0.3)''',
'''ax.stackplot(xs, with_c, no_c, colors=[TEAL_L, RED_L], edgecolor="none")'''))
# e spearman hbar -> diverging forest dots with stems (distinct: forest/dot-stem)
R.append(('ax.barh(ys,rhos,color=TEAL,height=0.55)',
'''ax.hlines(ys, 0, rhos, color=TEAL, linewidth=1.0)
ax.scatter(rhos, ys, marker="D", s=12, color=TEAL, zorder=3)'''))
# g dumbbell -> butterfly back-to-back bars (distinct)
R.append(('''for i,r in enumerate(sv):
    c=float(r["catalogued_pct"]); u=float(r["uncatalogued_pct"])
    ax.plot([u,c],[ys[i],ys[i]],color=GREY,lw=1.1,zorder=1)
ax.scatter([float(r["uncatalogued_pct"]) for r in sv],ys,s=14,color=RED,zorder=3,label="Uncatalogued")
ax.scatter([float(r["catalogued_pct"]) for r in sv],ys,s=14,color=TEAL,zorder=3,label="Catalogued")''',
'''cv=[float(r["catalogued_pct"]) for r in sv]; uv=[float(r["uncatalogued_pct"]) for r in sv]
ax.barh(ys, [-u for u in uv], height=0.55, color=RED, edgecolor="none")
ax.barh(ys, cv, height=0.55, color=TEAL, edgecolor="none")
ax.axvline(0, color=INK, lw=0.5)
ax.set_xlim(-104,104)
ax.set_xticks([-100,-50,0,50,100]); ax.set_xticklabels(["100","50","0","50","100"],fontsize=5.4)
ax.set_xlabel("Countries reporting service (%)  uncatalogued <- | -> catalogued", fontsize=6.0)'''))
# k dumbbell -> ratio dot bars with ref line at 1 (distinct: ratio+refline)
R.append(('''for y,a,b in zip(ys,um,cm): ax.plot([a,b],[y,y],color=GREY,lw=1.1,zorder=1)
ax.scatter(um,ys,s=12,color=RED,zorder=3); ax.scatter(cm,ys,s=12,color=TEAL,zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([r["item"] for r in sw],fontsize=5.4)
ax.set_xscale("log"); ax.set_xlim(0.4,30)
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.set_xlabel("Per 1,000 or % (log)")''',
'''ratios=[c/u for u,c in zip(um,cm)]
ax.barh(ys, ratios, height=0.5, color=TEAL_L, edgecolor=TEAL, linewidth=0.4)
ax.axvline(1, color=RED, lw=0.9, linestyle="--")
ax.scatter(ratios, ys, s=16, color=TEAL, zorder=3)
ax.set_yticks(ys); ax.set_yticklabels([r["item"] for r in sw],fontsize=5.4)
ax.set_xscale("log"); ax.set_xlim(0.8, 5)
ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v,_: f"{v:g}"))
ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.set_xlabel("Catalogued : uncatalogued ratio (log, ref=1)")'''))
# l paired dots -> slopegraph (distinct)
R.append(('''mcat=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="True"]) for _,cn in items]
munc=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="False"]) for _,cn in items]
for k in range(2): ax.plot([munc[k],mcat[k]],[xs3[k],xs3[k]],color=GREY,lw=1.1,zorder=1)
ax.scatter(munc,xs3,s=16,color=RED,zorder=3,label="Uncatalogued")
ax.scatter(mcat,xs3,s=16,color=TEAL,zorder=3,label="Catalogued")
ax.set_yticks(xs3); ax.set_yticklabels([i[0] for i in items],fontsize=5.6)
ax.set_xlabel("Prevalence (%)"); ax.set_xlim(10,32)''',
'''mcat=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="True"]) for _,cn in items]
munc=[np.mean([float(r[cn]) for r in rf if r["catalogued"]=="False"]) for _,cn in items]
for k in range(2):
    ax.plot([0,1],[munc[k],mcat[k]],color=GREY,lw=1.1,zorder=1)
    ax.scatter([0],[munc[k]],s=16,color=RED,zorder=3)
    ax.scatter([1],[mcat[k]],s=16,color=TEAL,zorder=3)
ax.set_xticks([0,1]); ax.set_xticklabels(["Uncat.","Cat."],fontsize=6.0)
ax.set_ylabel("Prevalence (%)"); ax.set_xlim(-0.35,1.35); ax.set_ylim(0,32)
for k,(nm,_) in enumerate(items):
    ax.text(-0.06, munc[k], f"{munc[k]:.0f}", ha="right", va="center", fontsize=5.0, color=RED)
    ax.text(1.06, mcat[k], f"{mcat[k]:.0f}", ha="left", va="center", fontsize=5.0, color=TEAL)'''))
for a,b in R:
    assert a in src, "MISS: "+a[:50]
    src = src.replace(a,b)
src = src.replace('Fig1_v8','Fig1_v9')
src = src.replace('# Figure 1 v8','# Figure 1 v9')
open(r"D:/20260905 biomni cancer epidemiology/17_TripleBurden_20261201/03_code/render_fig1_v9_13panel.py","w",encoding="utf-8").write(src)
print("v9 written")
