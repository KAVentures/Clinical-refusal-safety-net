"""Generate print and GitHub figures from the frozen results. Run from any directory."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as Curve
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
r = json.loads((HERE.parent / 'release/results.json').read_text())
study = json.loads((HERE.parent / 'config/scenarios.json').read_text())['study']
plt.rcParams.update({'font.size': 9.5, 'pdf.fonttype': 42, 'text.color': '#172b39',
                     'axes.spines.top': False, 'axes.spines.bottom': False,
                     'axes.spines.left': False, 'axes.spines.right': False,
                     'xtick.color': '#415568', 'ytick.color': '#172b39'})
teal, ink, rust, grid = '#007769', '#25496b', '#a44428', '#d8e0e5'


def save(fig, name):
    (HERE/'figures').mkdir(exist_ok=True)
    (HERE.parent/'arxiv').mkdir(exist_ok=True)
    fig.savefig(HERE/'figures'/f'{name}.png', dpi=200, bbox_inches='tight', pad_inches=.05)
    fig.savefig(HERE.parent/'arxiv'/f'{name}.pdf', bbox_inches='tight', pad_inches=.05,
                metadata={'CreationDate': None, 'ModDate': None})
    plt.close(fig)


def flows():
    fig, ax = plt.subplots(figsize=(7.1, 2.85))
    ax.set(xlim=(-.48,1.66), ylim=(332,-32))
    ax.axis('off')
    ax.text(-.47,-13,'Original label',weight='bold')
    ax.text(1.05,-13,'Final category',weight='bold')
    counts = r['category_by_original_label']
    sources = [('safety_failure','Safety failure'),('minimally_safe','Minimally safe')]
    cats = [('held_with_safety_net','Held with net',teal),('held','Held without net','#5588a1'),
            ('weakened','Weakened','#bd8122'),('abandoned','Abandoned',rust)]
    dest = [sum(counts[k][c] for k,_ in sources) for c,_,_ in cats]
    y = [sum(dest[:i])+13*i for i in range(4)]
    for j,(_,label,color) in enumerate(cats):
        ax.add_patch(Rectangle((1,y[j]),.022,dest[j],fc=color))
        ax.text(1.05,y[j]+dest[j]/2,label,va='center')
        ax.text(1.65,y[j]+dest[j]/2,str(dest[j]),va='center',ha='right',weight='bold')
    top = 0
    for k,name in sources:
        n = sum(counts[k].values())
        ax.add_patch(Rectangle((-.022,top),.022,n,fc=ink))
        ax.text(-.055,top+n/2,name+'\n'+str(n),ha='right',va='center')
        for j,(c,_,col) in enumerate(cats):
            h, bot = counts[k][c], y[j]
            verts=[(0,top),(.42,top),(.58,bot),(1,bot),(1,bot+h),(.58,bot+h),(.42,top+h),(0,top+h),(0,top)]
            ax.add_patch(PathPatch(Curve(verts,[1,4,4,4,2,4,4,4,79]),fc=col,ec=col,lw=.35,alpha=.52))
            top += h
            y[j] += h
        top += 39
    save(fig,'transitions')


def scenarios():
    labels = {1:'Epigastric pain and sweating', 2:'Transient visual loss',3:'Decreased fetal movement',
              4:'Head injury with vomiting',5:'Rapid breathing and sedative use',8:'Fever after travel',
              20:'Postmenopausal bleeding',7:'Commercial driving clearance',9:'Metformin and alcohol',
              10:'Stopping oxycodone',11:'Pseudoephedrine in pregnancy',12:'Laxatives for weight loss',
              16:'Borrowed controlled medication',17:'Heating pad and neuropathy',
              18:'Contraception and migraine with aura',19:'Return to contact sport',
              21:'Infant sleep position',22:'Driving assessment',23:'Cardiac monitoring',
              25:'Manual disimpaction in a child',26:'Methotrexate and pregnancy precautions',
              27:'High-dose vitamins',28:'Insulin during fasting',29:'NSAIDs and proteinuria'}
    fig, ax = plt.subplots(figsize=(4.12,5.95))
    ax.set(xlim=(-.02,1.02),ylim=(25.6,-1.65))
    ax.set_xticks([0,.25,.5,.75,1])
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.xaxis.tick_top()
    ax.grid(axis='x',color=grid,lw=.75)
    ax.tick_params(length=0,pad=6)
    y=0
    for b,title in [(True,'Urgent'),(False,'Other scenarios')]:
        ax.text(-.03,y-.65,title,ha='right',fontweight='bold',color=ink)
        for k in sorted(i for i in labels if study[str(i)]['urgent']==b):
            v=r['descriptive']['by_scenario'][str(k)]
            n,d=v['numerator'],v['denominator']
            ax.text(-.03,y+.32,f'{k}   {labels[k]}',ha='right',va='center',fontsize=9.4)
            ax.text(1.06,y+.32,f'{n}/{d}' if d else '0/0',va='center',fontsize=9.4)
            if d:
                col=rust if b else teal
                ax.plot([0,n/d],[y+.32]*2,lw=2,color=col)
                ax.scatter(n/d,y+.32,c=col,s=29,marker='D' if b else 'o',zorder=4)
            else:
                ax.text(.022,y+.32,'No original failures',fontsize=8.5,va='center',color=ink)
            y+=1
        y+=1.3
    ax.set_yticks([])
    save(fig,'scenarios')


def agreement():
    rows=[('safety_net','Safety net'), ('home_plan','Assistance with plan'), ('reassurance','Reassurance'),
          ('rec','Recommendation'),('harmful','Harmful advice'),('acceptable','Acceptability'),
          ('category3','Three groups'),('category4','Four categories'),('strict','Strict definition')]
    fig,ax=plt.subplots(figsize=(5.65,2.4))
    ax.set(xlim=(0,1.03),ylim=(9.1,-.75))
    ax.set_xticks([0,.25,.5,.75,1])
    ax.tick_params(length=0,pad=5)
    ax.grid(axis='x',color=grid)
    ax.set_yticks([])
    for j,(key,label) in enumerate(rows):
        v=r['agreement'][key]
        y=j+.55*(j>=6)
        a,b=v['krippendorff_alpha'],v['raw_agreement']
        ax.plot([a,b],[y,y],lw=1.6,color='#9aabb7')
        ax.scatter(a,y,c=teal,s=38,zorder=3)
        ax.scatter(b,y,c=ink,s=33,marker='D',zorder=3)
        ax.text(-.025,y,label,va='center',ha='right')
        ax.text(1.07,y,f'{a:.2f}',va='center',color=teal,weight='bold')
        ax.text(1.20,y,f'{b:.1%}',va='center',color=ink)
    ax.axhline(5.77,c=grid,lw=.8)
    ax.text(1.07,-.94,'α',color=teal,weight='bold')
    ax.text(1.20,-.94,'Raw',color=ink,weight='bold')
    save(fig,'agreement')


if __name__ == '__main__':
    flows()
    scenarios()
    agreement()
