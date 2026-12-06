from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
# Numbers come from the metrics table of notebook 2 (results/evaluation_metrics.csv)
m = pd.read_csv(ROOT / 'results/evaluation_metrics.csv').set_index(['regime', 'model'])
def g(regime, model):
    r = m.loc[(regime, model)]
    return r.within_person_mae_gain, r.conditional_two_way_gain_ci025, r.conditional_two_way_gain_ci975
spec = [  # model id, label, group, primary?
 ('ecg_ridge', 'Heart', 'Body signals', 0),
 ('resp_ridge', 'Breathing', 'Body signals', 0),
 ('body_ridge', 'Heart + breathing', 'Body signals', 0),
 ('eeg_ecg_ridge', 'EEG + heart', 'EEG + body signals', 0),
 ('eeg_resp_ridge', 'EEG + breathing', 'EEG + body signals', 0),
 ('concat_ridge', 'Concatenation (EEG + heart + breathing)', 'EEG + body signals', 1),
 ('shared_cca', 'Shared CCA (EEG ↔ heart + breathing)', 'EEG + body signals', 1),
 ('concat_ecg_regressed', 'Concatenation, cardiac-regressed EEG', 'Sensitivity variants', 0),
 ('cca_ecg_regressed', 'Shared CCA, cardiac-regressed EEG', 'Sensitivity variants', 0),
 ('concat_rsp_invariant', 'Concatenation, polarity-invariant breathing', 'Sensitivity variants', 0),
 ('cca_rsp_invariant', 'Shared CCA, polarity-invariant breathing', 'Sensitivity variants', 0),
 ('nuisance_ridge', 'Signal-quality features only', 'Control', 0),
]
prim = [(lab, *g('primary', mid), grp, p) for mid, lab, grp, p in spec]
crossed = [(lab, d, *g('crossed_' + d, mid)) for mid, lab in [('body_ridge', 'Heart + breathing'), ('concat_ridge', 'Concatenation'), ('shared_cca', 'Shared CCA')] for d in 'AB']
BLUE='#257de0'; GREY='#666666'; INK='#191919'
plt.rcParams.update({'font.size':8.5,'font.family':'DejaVu Sans','axes.edgecolor':'#999999'})
fig,(a,b)=plt.subplots(1,2,figsize=(9.4,5.0),gridspec_kw={'width_ratios':[2.3,1]})
# panel A
ypos=[];labels=[];y=0;groups=[]
cur=None
for lab,g,lo,hi,grp,p in prim:
    if grp!=cur:
        if cur is not None: y+=0.7
        groups.append((grp,y)); cur=grp
    ypos.append(y); labels.append(lab); y+=1
ypos=np.array(ypos)
for (lab,g,lo,hi,grp,p),yy in zip(prim,ypos):
    c=BLUE if p else GREY
    a.hlines(yy,lo,hi,color=c,lw=2)
    a.plot(g,yy,'o',color=c,ms=6,mec='white',mew=1)
a.axvline(0,color=INK,lw=0.8,ls='--')
a.set_yticks(ypos); a.set_yticklabels(labels)
for t,(lab,*_ ,p) in zip(a.get_yticklabels(),prim):
    if p: t.set_fontweight('bold')
a.invert_yaxis()
for grp,yy in groups:
    a.text(-0.087,yy-0.45,grp,fontsize=8,color=GREY,style='italic',ha='left',va='bottom')
a.set_xlim(-0.088,0.03)
a.set_xlabel('Within-person MAE gain over the clip-mean baseline (rating points)\n← worse than baseline        better →')
a.set_title('A  Held-out participants (714 trials, 57 participants)',loc='left',fontsize=9,pad=14)
a.spines[['top','right']].set_visible(False)
# panel B
yb=[];lb=[]
for i,(lab,d,g,lo,hi) in enumerate(crossed):
    yy=i+(i//2)*0.6
    yb.append(yy); lb.append(f'{lab}, clip set {d}')
    b.hlines(yy,lo,hi,color=GREY,lw=2); b.plot(g,yy,'o',color=GREY,ms=6,mec='white',mew=1)
b.axvline(0,color=INK,lw=0.8,ls='--'); b.set_xticks([-0.05,0,0.05])
b.set_yticks(yb); b.set_yticklabels(lb); b.invert_yaxis()
b.set_xlabel('Within-person MAE gain over the\ntraining mean (rating points)')
b.set_title('B  Unseen clips',loc='left',fontsize=9,pad=14)
b.spines[['top','right']].set_visible(False)
fig.text(0.01,0.005,'Points: gain; lines: Conditional 95% participant × clip bootstrap interval. Bold/blue: models declared primary.',fontsize=7.5,color=GREY)
fig.tight_layout(rect=(0,0.03,1,1))
fig.savefig(ROOT / 'figures/figure2_primary_evaluation.png',dpi=250,bbox_inches='tight')
