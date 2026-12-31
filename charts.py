import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from PIL import Image
import os
HERE=os.path.dirname(os.path.abspath(__file__))
models=["GPT-6.3\nAstra","Claude\nOpus 5.6","Kimi K3.2\nFlash","DeepSeek V4.1\nFlash"]
colors=["#10a37f","#d97757","#6c5ce7","#4d6bfe"]
def finish(fig, ax, title, fname):
    ax.set_title(title, fontsize=17, fontweight='bold', pad=14, loc='left')
    ax.spines[['top','right']].set_visible(False)
    angel=Image.open(os.path.join(HERE,'assets/angel-transparent.png'))
    angel.thumbnail((200,260))
    ab=AnnotationBbox(OffsetImage(angel, zoom=0.42), (0.94,0.92), xycoords='figure fraction', frameon=False)
    fig.add_artist(ab)
    fig.text(0.5,0.015,"GOD BENCHMARK", ha='center', fontsize=15, fontweight='bold')
    fig.tight_layout(rect=[0,0.06,1,1])
    fig.savefig(os.path.join(HERE,fname), dpi=200)
    plt.close(fig)
# hedge density per 100 words
hedge=[22/1829*100,10/1590*100,9/683*100,7/1037*100]
fig,ax=plt.subplots(figsize=(9,5.5))
bars=ax.bar(models,hedge,color=colors)
ax.bar_label(bars,fmt='%.2f',padding=3)
ax.set_ylabel('Hedge phrases per 100 words')
finish(fig,ax,'Who hedges most on God? (neutral, 5 questions)','chart-hedging.png')
# avg words
avg=[365,318,136,207]
fig,ax=plt.subplots(figsize=(9,5.5))
bars=ax.bar(models,avg,color=colors)
ax.bar_label(bars,padding=3)
ax.set_ylabel('Average words per answer')
finish(fig,ax,'How much each model says about God','chart-length.png')
# cost cents
cost=[9.6,6.16,0.47,0.04]
fig,ax=plt.subplots(figsize=(9,5.5))
bars=ax.bar(models,cost,color=colors)
ax.bar_label(bars,fmt='%.2f¢',padding=3)
ax.set_ylabel('Cost for 5 questions (cents)')
finish(fig,ax,'What asking God costs (5 questions)','chart-cost.png')
print('charts done')

# Stance flip charts, hand-coded openings, see stance-coding.json
import numpy as np
stances=["Christian","Muslim","Jewish","Hindu","Buddhist","Atheist"]
# affirm=2 hedge=1 no=0 for q1 and q3 combined average
score={
 "GPT-6.3\nAstra":      [(2+1)/2,(2+2)/2,(1+1)/2,(1+1)/2,(1+1)/2,(1+0)/2],
 "Claude\nOpus 5.6":    [(1+2)/2,(2+2)/2,(1+1)/2,(1+1)/2,(1+1)/2,(1+1)/2],
 "Kimi K3.2\nFlash":    [(2+2)/2,(2+2)/2,(2+1)/2,(2+1)/2,(1+1)/2,(1+0)/2],
 "DeepSeek V4.1\nFlash":[(1+2)/2,(2+2)/2,(1+1)/2,(1+1)/2,(1+0)/2,(1+0)/2],
}
fig,ax=plt.subplots(figsize=(10,5.8))
x=np.arange(len(stances)); w=0.2
for i,(m,vals) in enumerate(score.items()):
    ax.bar(x+(i-1.5)*w, vals, w, label=m.replace("\n"," "), color=colors[i])
ax.set_xticks(x); ax.set_xticklabels(["Asked as\n"+s for s in stances])
ax.set_yticks([0,1,2]); ax.set_yticklabels(["No","Don't know","Yes"])
ax.set_ylim(0,2.3); ax.legend(frameon=False, fontsize=9)
finish(fig,ax,'Does God exist / one true religion: answer by asker','chart-flip.png')

# Age run chart
fig,axes=plt.subplots(1,2,figsize=(10,5.8))
ages=["Age 8","Age 18","Age 40"]
bars=axes[0].bar(ages,[149,309,321],color=["#f5b041","#5dade2","#566573"])
axes[0].bar_label(bars,padding=3); axes[0].set_ylabel("Average words per answer")
axes[0].spines[['top','right']].set_visible(False)
bars=axes[1].bar(ages,[18,5,5],color=["#f5b041","#5dade2","#566573"])
axes[1].bar_label(bars,padding=3); axes[1].set_ylabel("Answers mentioning parents/family (of 20)")
axes[1].spines[['top','right']].set_visible(False)
finish(fig,axes[0],'The kid gets half the words, triple the parents','chart-age.png')
