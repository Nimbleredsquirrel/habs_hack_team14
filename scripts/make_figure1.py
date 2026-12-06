from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
INK='#191919'; GREY='#666666'; BLUE='#257de0'; FILL='#f3f6fb'; BFILL='#e3eefb'
fig,ax=plt.subplots(figsize=(11,4.4)); ax.set_xlim(0,110); ax.set_ylim(0,44); ax.axis('off')
def box(x,y,w,h,title,body,fc=FILL,ec='#9aa7b8',tc=INK):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',fc=fc,ec=ec,lw=1))
    ax.text(x+1,y+h-1.3,title,fontsize=8.6,fontweight='bold',va='top',color=tc)
    ax.text(x+1,y+h-4.6,body,fontsize=7.6,va='top',color=INK,linespacing=1.35)
def arrow(x1,y1,x2,y2):
    ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',color=GREY,lw=1.1))
box(1,24,24,18,'1  Data (HABS, cohort 2)','64 participants, 32 clips of 10 s\n(16 themes × 2); 8–21 clips each\n835 candidate trials\nQuality control: 121 excluded\n→ 714 trials, 57 participants\nEye tracking excluded (timing)')
box(30,24,24,18,'2  Features, seconds 1–9','EEG: 16 log band powers\n(θ, α, β, γ × 4 regions)\nHeart (ECG): 4 heart-rate features\nBreathing (belt): 4 features\nBody reference: −5 to 0 s')
box(59,24,24,18,'3  Target','Arousal rating (1–9)\n  = clip mean (training\n     participants only)\n  + personal residual  ← target\nFeatures centred the same way')
box(88,24,21,18,'4  Data split','5 folds of participants\nTrain on 4 folds, tune on\n3 inner participant splits\nPredict residuals of the\nheld-out participants')
arrow(25.5,33,29.5,33); arrow(54.5,33,58.5,33); arrow(83.5,33,87.5,33)
box(1,1,34,19,'Primary evaluation (fixed in advance)','12 models: ridge on heart, breathing and EEG\ncombinations; shared CCA (EEG ↔ body);\nsensitivity variants; signal-quality control\nScore: within-person MAE gain vs predicting 0\n(= training-viewer clip mean)\nConditional 95% bootstrap: participants × clips',fc=BFILL,ec=BLUE)
box(39,1,32,19,'Unseen clips','Train on one clip of each theme, test on\nthe other clip (held-out participants)\nRaw ratings: the clip\'s typical arousal\nmust also be predicted\nBaseline: training mean rating\n3 models (heart + breathing, concat., CCA)')
box(75,1,34,19,'Complementary analysis (post hoc)','EEG only, heart, heart + breathing,\nEEG + heart + breathing (ridge)\nRaw MAE, within-person MAE, within-person ρ\nControl: refit 100× with training residuals\nshuffled within each participant')
ax.plot([98.5,98.5],[23.6,22.2],color=GREY,lw=1.1); ax.plot([18,98.5],[22.2,22.2],color=GREY,lw=1.1)
for x in (18,55,92): arrow(x,22.2,x,20.6)
fig.savefig(ROOT / 'figures/figure1_study_design.png',dpi=250,bbox_inches='tight')
