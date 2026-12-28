"""Publication-sized vector figures for the preprint."""
from pathlib import Path
from fractions import Fraction
import csv,os,json,sys
os.environ['SOURCE_DATE_EPOCH']='1798434000'
os.environ['MPLBACKEND']='Agg'
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np
import orx_figstyle as sty
sty.use_style()
# Preserve the original hash salt so the six reviewed SVGs reproduce exactly.
plt.rcParams.update({'svg.hashsalt':'iiams-private-2026','font.size':9,'axes.labelsize':9,
                     'xtick.labelsize':8,'ytick.labelsize':8,'axes.labelpad':4})
ink='#152f42';slate='#435c6d';grid='#c9d6df'
blue=sty.PALETTE['blue'];orange=sty.PALETTE['red']
folder=Path(__file__).resolve().parent
root=folder.parents[1]
dest=Path(sys.argv[1]) if len(sys.argv)>1 else folder
dest.mkdir(parents=True,exist_ok=True)
def read(name):return list(csv.DictReader((root/'results'/name).open()))
def save(fig,k):
    print('vector',k)
    sty.save(fig,str(dest/k))


def overview():
    data=read('cases.csv')
    fig,ax=plt.subplots(figsize=(sty.TEXT,2.14))
    fig.subplots_adjust(bottom=.218,left=.348,right=.97,top=.85)
    ax.grid(False);ax.spines['left'].set_visible(False)
    ax.set_xticks(range(0,71,10));ax.set_xlim(0,70);ax.set_ylim(-.55,3.57)
    ax.set_yticks([3,2,1,0],['Recorded · documented','Extended · documented',
                             'Recorded · completed','Extended · completed'])
    ax.tick_params(axis='y',length=0,pad=6)
    ax.tick_params(axis='x',colors=slate)
    ax.set_xlabel('Maximum share of positive days (%)')
    ax.axhline(1.5,color=grid,lw=.55)
    ax.axvline(50,color=slate,lw=.9,ls=(0,(2,2)))
    for h,(c,col,marker)in enumerate([(700,blue,'o'),(816,orange,'s')]):
        for j,label in enumerate(['recorded-soft-documented','both-soft-documented',
                                  'recorded-soft-possible','both-soft-possible']):
            r,=[v for v in data if v['case']==label and int(v['start'])==c]
            t=100*float(Fraction(r['sharp'])); y=3-j+.172*(1-2*h)
            ax.plot([0,t],[y,y],color=col,lw=1.05,alpha=.72)
            ax.plot(t,y,marker=marker,color=col,ms=4.0,ls='none',
                    label=f'Days {c}–862'if not j else None)
            ax.text(t+1.8,y,f'{t:.2f}',fontsize=7.25,color=ink,va='center')
    ax.legend(loc='lower left',bbox_to_anchor=(0,1),borderaxespad=0,frameon=False,
              ncol=2,columnspacing=1.55,fontsize=8,handletextpad=.45,handlelength=1.3)
    save(fig,'overview')


def timeline():
    rows=list(csv.DictReader((root/'evidence/panel.csv').open()))
    fig,ax=plt.subplots(figsize=(sty.TEXT,2.55))
    fig.subplots_adjust(left=.111,right=.976,bottom=.199,top=.905)
    ax.set_xlim(573,876);ax.set_ylim(-.64,2.96);ax.set_yticks([0,1,2])
    ax.set_yticklabels(['m335','m397','m415'])
    ax.set_xticks([585,627,669,711,753,795,836,862])
    ax.tick_params(axis='y',length=0)
    ax.set_xlabel('Age (days)')
    ax.grid(False)
    for s in ('left','right','top'):ax.spines[s].set_visible(False)
    for c in (700,816,862):ax.axvline(c,color=slate,lw=.65,ls=(0,(2,2)),zorder=1)
    for c,side in [(700,'center'),(816,'center'),(862,'center')]:
        ax.text(c,2.63,str(c),ha=side,va='center',fontsize=8,color=slate)
    for i,id in enumerate(['m335','m397','m415']):
        v,=[r for r in rows if r['id']==id]
        end=min(int(v['day']),862)
        ax.plot([700,end],[i,i],lw=3,color=ink,solid_capstyle='butt')
        ax.plot(end,i,marker='|',color=ink,ms=7)
        if end<862:ax.text(end+4,i,str(end),color=ink,ha='left',va='center',fontsize=7.5)
        b=float(v['w585'])
        for a in range(585,690,21):
            good=float(v[f'w{a}'])>=b
            col=blue if good else orange
            if a==585:col=slate
            ax.add_patch(Rectangle((a,i-.215),19.7,.43,facecolor=col,edgecolor='none'))
            ax.text(a+9.85,i,'B' if a==585 else ('+' if good else '−'),va='center',ha='center',color='white',fontweight='bold',fontsize=8)
    ax.text(585,2.63,'Five score labels',fontsize=8.1,color=ink,va='center',fontweight='bold')
    save(fig,'sequence')


def sensitivity():
    nums=read('error-count.csv')
    fig,axes=plt.subplots(1,2,figsize=(sty.TEXT,2.47),sharey=True)
    fig.subplots_adjust(left=.109,bottom=.233,right=.96,top=.789,wspace=.14)
    for i,(p,lab) in enumerate([('recorded','Recorded dates'),('both','Extended dates')]):
        ax=axes[i];ax.axhline(50,color=slate,lw=.9,ls=(0,(3,2)))
        ax.set_xticks(range(5));ax.set_xlim(-.16,4.21);ax.set_ylim(17,76)
        ax.set_yticks([20,30,40,50,60,70])
        for start,mark,color,style in [(700,'o',blue,'-'),(816,'s',orange,'--')]:
            series=sorted((int(r['budget']),100*float(Fraction(r['share'])))for r in nums if r['clock']==p and int(r['start'])==start and int(r['budget'])<=4)
            x,y=zip(*series)
            ax.plot(x,y,marker=mark,color=color,ls=style,ms=4,mfc='white'if mark=='s'else color,lw=1.3,
                    label=f'Days {start}–862')
        ax.text(0,1.08,('a    'if i==0 else 'b    ')+lab,fontsize=8.5,fontweight='bold',color=ink,transform=ax.transAxes)
        ax.set_xlabel('Relabelled mice')
    axes[0].set_ylabel('Maximum share (%)')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',frameon=False,ncol=2,bbox_to_anchor=(.54,1.026),fontsize=7.9)
    save(fig,'sensitivity')


def levels():
    rows=list(csv.DictReader((root/'evidence/panel.csv').open()))
    v=json.loads((root/'results/perturb.json').read_text())
    fig,axes=plt.subplots(1,2,figsize=(sty.TEXT,2.63),sharey=True)
    fig.subplots_adjust(left=.152,right=.956,bottom=.212,top=.802,wspace=.165)
    for j,(id,base,policy)in enumerate([('m335',585,'recorded'),('m367',711,'both')]):
        ax=axes[j];x=[base+21*k for k in range(5)]
        line,=[z for z in rows if z['id']==id]
        obs=[float(line['w'+str(a)])for a in x]; changed=list(map(float,v[policy]['values'][j][id]))
        ax.plot(x,obs,'o-',ms=4,color=blue,label='Published scores')
        ax.plot(x,changed,'s--',ms=4,color=orange,mfc='white',label='A feasible perturbation')
        ax.set_ylim(-1.158,-1.016);ax.set_xticks(x);ax.set_xlabel('Block start (days)')
        ax.text(0,1.08,('a    'if not j else 'b    ')+id,fontsize=8.5,fontweight='bold',color=ink,transform=ax.transAxes)
    axes[0].set_ylabel('Standardized wheel score')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.55,1.02),frameon=False,ncol=2,fontsize=8)
    save(fig,'levels')


def choice():
    data=json.loads((root/'certificates/pairing-choice.json').read_text())
    fig,ax=plt.subplots(figsize=(sty.TEXT,2.24))
    fig.subplots_adjust(bottom=.225,left=.341,right=.981,top=.84)
    ax.grid(False)
    ax.spines['left'].set_visible(False)
    ax.set_xticks([0,.1,.2,.3]);ax.set_xlim(0,.415);ax.set_ylim(-.48,3.54)
    ax.set_yticks([3,2,1,0],['Free pairing','Some original optimum',
                             'One specified optimum','Every original optimum'])
    ax.tick_params(axis='y',length=0,pad=6)
    ax.set_xlabel('Required score radius (standardized units)')
    ax.axhline(2.5,color=grid,lw=.65)
    for k,(policy,name,col,sym)in enumerate([('recorded','Recorded',blue,'o'),
                                             ('both','Extended',orange,'s')]):
        for i,t in enumerate(data[policy]):
            x=float(t['radius'])
            y=3-i+.193*(1-2*k)
            ax.plot([0,x],[y,y],color=col,lw=1.1,alpha=.72)
            ax.plot(x,y,marker=sym,mec=col,mfc='white' if t['open']else col,
                    ms=4.7,lw=0,label=name if i==3 else None)
            ax.text(x+.014,y,f'{x:.4f}',fontsize=7.35,color=ink,va='center')
    ax.legend(loc='lower left',bbox_to_anchor=(0,1),borderaxespad=0,frameon=False,
              ncol=2,columnspacing=1.5,fontsize=8,handletextpad=.45,handlelength=1.3)
    save(fig,'choice')


def size_map():
    with (root/'certificates/size-map.csv').open()as source:
        data=list(csv.DictReader(source))
    assert len(data)==45
    fig,ax=plt.subplots(figsize=(sty.TEXT,1.89))
    fig.subplots_adjust(left=.119,right=.976,top=.778,bottom=.281)
    marks=[('1/2','1/2'),('3/5','3/5'),('2/3','2/3')]
    ax.grid(False)
    for k,(label,unused) in enumerate(marks):
        y=2-k
        ax.plot([19,33],[y,y],color=grid,lw=.64,zorder=0)
        for state in (0,1):
            xs=[int(t['m'])for t in data if t['q']==label and int(t['forced_interior_possible'])==state]
            ax.plot(xs,[y]*len(xs),marker=('o'if state else 'x'),color=(blue if state else slate),
                    ms=5.2 if state else 4.5,lw=0,markeredgewidth=1,
                    label=('Possible' if state else 'Impossible')if not k else None)
    ax.add_patch(Rectangle((25.52,.62),2.96,.76,edgecolor=orange,facecolor='none',lw=1))
    for p in ('top','left','right','bottom'):ax.spines[p].set_visible(False)
    ax.set_xticks(range(19,34));ax.set_xlim(18.55,33.45)
    ax.set_yticks([2,1,0],[t[0]for t in marks]);ax.set_ylim(-.5,2.5)
    ax.tick_params(axis='both',length=0,pad=2)
    ax.set_xlabel('Number of treated rows, m (10 controls)')
    ax.set_ylabel('Target, q')
    ax.legend(loc='lower center',bbox_to_anchor=(.50,1.02),frameon=False,fontsize=8,ncol=2,columnspacing=2)
    save(fig,'size-map')


if __name__=='__main__':
    overview()
    timeline()
    sensitivity()
    levels()
    choice()
    size_map()
