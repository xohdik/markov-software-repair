"""Create all report figures using Python and Matplotlib. Run after simulate.py."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Polygon
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter
import numpy as np

root = Path(__file__).resolve().parent
out = root / 'figures'
out.mkdir(exist_ok=True)
def data(name):
    return np.genfromtxt(root/'data'/(name+'.csv'),names=True,delimiter=',')
r = data('results')
s = data('sensitivity')
k = r['cap']
h = r['next_exact']
blue,green,orange = '#24577f','#107872','#c55820'
ice,mint,sand = '#f0f5fa','#edf8f6','#fdf4ed'
grid = '#d1dce4'
mpl.rcParams.update({
    'font.family':'DejaVu Sans','font.size':10.5,'text.color':'black',
    'axes.labelcolor':'black','xtick.color':'black','ytick.color':'black',
    'axes.titlecolor':'black','axes.titlesize':11,'axes.titleweight':'bold',
    'axes.titlepad':9,'axes.edgecolor':'black','axes.linewidth':.8,
    'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,
    'mathtext.fontset':'dejavusans','xtick.labelsize':9.5,'ytick.labelsize':9.5,
    'xtick.major.size':3,'ytick.major.size':3,'legend.frameon':False,
    'legend.fontsize':9.5,'legend.handlelength':2.1})
def save(name):
    fig = plt.gcf()
    fig.canvas.draw()
    for t in fig.findobj(mpl.text.Text):
        if t.get_visible() and t.get_text().strip():
            assert mpl.colors.to_rgb(t.get_color()) == (0,0,0),t.get_text()
    fig.savefig(out/(name+'.pdf'),bbox_inches='tight',pad_inches=.055,
                metadata={'CreationDate':None})
    plt.close(fig)
def canvas(height):
    fig=plt.figure(figsize=(7.6,height/100))
    a=fig.add_axes([0,0,1,1], xlim=(0,760), ylim=(0,height))
    a.axis('off')
    return a
def label(x,y,t,size=11,bold=False,align='center',family='DejaVu Sans',**kwargs):
    ax.text(x,y,t,fontsize=size,fontweight='bold' if bold else 'normal',ha=align,
            va='center',family=family,linespacing=1.23,**kwargs)
def box(x,y,w,l,fill,edge,head,detail):
    ax.add_patch(FancyBboxPatch((x-w/2,y-l/2),w,l,boxstyle='round,pad=0,rounding_size=4',
                                fc=fill,ec=edge,lw=1))
    label(x,y+13,head,11,True)
    label(x,y-12,detail,10.4)
def diamond(x,y,w,l,line1,line2):
    ax.add_patch(Polygon([(x-w/2,y),(x,y+l/2),(x+w/2,y),(x,y-l/2)],
                         ec=blue,lw=1.1,fc=ice))
    label(x,y,line1+'\n'+line2,10.4,True)
def path(*points,color='#202020'):
    if len(points)>2:
        ax.plot(*zip(*points[:-1]),c=color,lw=1.1,solid_capstyle='butt')
    ax.add_patch(FancyArrowPatch(points[-2],points[-1],arrowstyle='-|>',lw=1.1,
                   color=color,shrinkA=0,shrinkB=1,mutation_scale=11))
# 1. Decisions are diamonds. A cycle is taken only after a failed test.
ax=canvas(291)
box(103,227,194,72,ice,blue,'Propose a patch','Edit checkout code')
diamond(378,227,190,111,'All tests','pass?')
box(653,227,199,72,mint,green,'Accept patch','End the AI loop')
diamond(378,65,207,113,'Attempts','left?')
box(653,65,199,72,sand,orange,'Hand off','Engineer takes over')
path((200,227),(283,227))
path((473,227),(553,227),color=green)
label(514,244,'Yes',10.5,True)
path((378,171.5),(378,121.5))
label(399,147,'No',10.5,True)
path((481.5,65),(553,65),color=orange)
label(515,82,'No',10.5,True)
path((274.5,65),(103,65),(103,191),color=blue)
label(191,82,'Yes',10.5,True)
label(115,137,'Try a different\ncode change',10,False,'left')
save('workflow')
# 2. Every failure moves one step to the right. A pass goes to the common terminal state.
ax=canvas(234)
centers=[52,198,344,490]
for i,x in enumerate(centers):
    ax.add_patch(Circle((x,154),30,fc=ice,ec=blue,lw=1.2))
    label(x,154,rf'$U_{i}$',14,True)
    label(x,212,str(i)+' failure'+('' if i==1 else 's'),10,True)
    if i<3:
        path((x+30,154),(centers[i+1]-30,154),color=blue)
        label(x+73,173,f'{1-h[i]:.1%}',10)
    ax.plot([x,x],[124,42],color=green,lw=1.1)
    label(x+9,91,f'{h[i]:.1%}',10,False,'left')
    ax.scatter(x,42,s=13,c=green,zorder=5)
path((520,154),(599,154),color=orange)
label(560,173,f'{1-h[3]:.1%}',10)
path((52,42),(599,42),color=green)
box(676,154,154,70,sand,orange,'Handoff','Add 20 min')
box(676,42,154,70,mint,green,'Pass','Stop testing')
save('states')

def panel(a,title,xlab,ylab):
    a.set_title(title,loc='left')
    a.set(xlabel=xlab,ylabel=ylab)
    a.set_axisbelow(True)
    a.grid(axis='y',color=grid,lw=.68)
def pair(height=2.75):
    fig,ab=plt.subplots(1,2,figsize=(7.74,height))
    fig.subplots_adjust(wspace=.4)
    return ab
pct=PercentFormatter(100,decimals=0)
# 3. Conditional probabilities from the mixture, with integer failures.
a,b=pair(2.55)
panel(a,'a   Remaining bugs','Failed attempts','Share of unresolved bugs')
d=100*r['hard_given_failures']
a.bar(k,d,width=.78,color=blue,label='Difficult')
a.bar(k,100-d,bottom=d,width=.78,color='#a7d8ce',label='Easy')
a.set(ylim=(0,100),xlim=(-.65,10.65),xticks=k[::2])
a.yaxis.set_major_formatter(pct)
a.legend(loc='lower center',bbox_to_anchor=(.5,-.51),ncol=2,frameon=False,
         fancybox=False,edgecolor='none',borderpad=.4)
panel(b,'b   Will the next patch pass?','Failed attempts','Chance of a pass')
b.axhline(10,ls='--',color=orange,lw=1.5)
b.plot(k,100*h,'o-',c=green,lw=2,ms=4)
b.set(xlim=(-.2,10.2),ylim=(0,50),xticks=k[::2])
b.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
for i,x,y in [(3,3.65,28),(4,5.3,19)]:
    b.annotate(f'{h[i]:.1%}',(i,h[i]*100),(x,y),fontsize=10,
               arrowprops=dict(arrowstyle='-',lw=.85))
b.text(9.8,12,'10% cutoff',ha='right',fontsize=9.3)
save('threshold')
# 4. Open circles show estimates. Small discrepancies are visible on a magnified scale.
fig,axes=plt.subplots(1,3,figsize=(8.45,2.58),gridspec_kw={'wspace':.54})
for i,(a,key,title,ylab) in enumerate(zip(axes,['pass','time','time'],
    ['a   Test passes','b   Total time','c   Near the minimum'],['Bugs passing','Minutes per bug','Minutes per bug'])):
    panel(a,title,'Attempt limit',ylab)
    scale=100 if i==0 else 1
    sl=slice(3,7) if i==2 else slice(None)
    a.plot(k[sl],scale*r[key+'_exact'][sl],lw=1.9,color=blue,label='Theory')
    a.plot(k[sl],scale*r[key+'_sim'][sl],'o',mew=1.25,mec=orange,mfc='white',ms=5,label='Simulation')
    a.set(xticks=k[::2],xlim=(-.3,10.3))
axes[0].yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
axes[0].set(ylim=(-4,90))
axes[0].legend(loc='lower right')
axes[1].set(ylim=(9,21),yticks=np.arange(10,21,2))
axes[2].set(xlim=(2.8,6.2),xticks=range(3,7),ylim=(9.69,10.01),yticks=np.arange(9.7,10.01,.1))
axes[2].annotate('4 attempts',(4,r['time_sim'][4]),(4.45,9.945),ha='center',
    arrowprops=dict(arrowstyle='->',lw=.9,shrinkB=5),fontsize=10)
save('policy')

# 5. Sampling error at a fixed cap.
a,b=pair()
conv=data('convergence')
batch=data('batches')
ref=r['time_exact'][4]
panel(a,'a   Running mean','Bugs simulated','Minutes per bug')
panel(b,'b   Independent batches','Batch number','Minutes per bug')
a.set_xscale('log')
a.fill_between(conv['bugs'],conv['lower'],conv['upper'],color='#bce2dc')
a.plot(conv['bugs'],conv['running_mean'],c=green,lw=1.5)
a.set(xlim=(100,1e6),ylim=(6.6,13.4),xticks=[100,1000,1e4,1e5,1e6],
      xticklabels=['100','1k','10k','100k','1M'])
a.minorticks_off()
b.scatter(batch['batch'],batch['mean_minutes'],color=blue,s=15,lw=0)
b.set(xlim=(-1,102),xticks=[1,25,50,75,100])
for axis in (a,b):
    axis.axhline(ref,color=orange,lw=1.6,ls='--')
save('convergence')
# 6. Surface for the baseline mix, sampled at integer attempt limits.
fig=plt.figure(figsize=(7.75,4.45))
a=fig.add_axes([0,0,1,1],projection='3d',proj_type='ortho',computed_zorder=False)
ss=s[np.isclose(s['easy_fraction'],.7)]
z=np.column_stack([ss['t'+str(i)] for i in range(11)])
x,y=np.meshgrid(k,ss['ai_minutes'])
cmap=LinearSegmentedColormap.from_list('repair',['#204f79','#2a8686','#9fd4c8','#ffe2a9','#d7763f'])
a.plot_surface(x,y,z,cmap=cmap,edgecolor='#ffffffac',linewidth=.36,
               shade=False,rcount=21,ccount=11,zorder=1)
a.set_box_aspect((2.1,1.1,.77),zoom=1.07)
a.view_init(28,-55)
a.set(xlim=(0,10),ylim=(1.1,4.1),zlim=(6,21),xticks=k[::2],
      yticks=[1.5,2,2.5,3,3.5,4],zticks=[6,10,14,18,20])
a.set_xlabel('Attempt limit',labelpad=5)
a.set_ylabel('Minutes per attempt',labelpad=6)
a.text2D(1.2,.49,'Mean total time (min)',transform=a.transAxes,rotation=90,ha='center',va='center')
a.text2D(-.19,.5,' ',transform=a.transAxes)
a.tick_params(pad=0)
for axis in (a.xaxis,a.yaxis,a.zaxis):
    axis.set_pane_color((.976,.982,.987,1))
    axis._axinfo['grid']['color']=grid
a.plot(k,[2]*11,r['time_exact'],lw=2.3,c='#722649',zorder=5)
a.scatter([4],[2],[ref],c='#722649',edgecolors='white',s=65,depthshade=False,zorder=6)
save('surface')
# 7. Discrete optimum by scenario. Right panel takes a slice through the map.
fig,(a,b)=plt.subplots(1,2,figsize=(8.12,2.88),gridspec_kw={'width_ratios':[1.4,1],'wspace':.48})
a.set_title('a   Best attempt limit',loc='left')
z=s['best_cap'].reshape(81,61).T
cmap=ListedColormap(['#fff6d5','#e3f3c0','#c0e7bb','#92d7bc','#54bfba','#299cb2','#247999','#255681','#153453'])
im=a.imshow(z,extent=[9.5,90.5,1.075,4.125],origin='lower',aspect='auto',
            cmap=cmap,interpolation='nearest',vmin=-.5,vmax=8.5)
a.set(xlabel='Initial share of easy bugs',ylabel='Minutes per attempt',xticks=[10,30,50,70,90],
      yticks=[1.5,2,2.5,3,3.5,4])
a.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
a.axvline(70,ls='--',color='black',lw=1)
a.scatter([70],[2],s=50,c='white',edgecolors='black',zorder=4)
cb=fig.colorbar(im,ax=a,ticks=range(9),pad=.03,aspect=16)
cb.ax.tick_params(length=2)
panel(b,'b   At 70% easy bugs','Minutes per attempt','Best attempt limit')
b.step(ss['ai_minutes'],ss['best_cap'],c=blue,where='mid',lw=2)
b.set(xlim=(1,4.15),xticks=[1.1,2,3,4],ylim=(2.45,7.4),yticks=range(3,8))
for c in [1.5,2,3]:
    n=ss['best_cap'][np.isclose(ss['ai_minutes'],c)][0]
    b.plot(c,n,'o',mfc='white',mec='black',ms=6,mew=1.25)
    b.text(c+.11,n+.2,f'{n:.0f} tries',fontsize=9.6)
save('map')

# 8th illustration. The first panel uses an uncapped history of up to ten attempts.
surv=data('survival')
dist=data('times')
a,b=pair(2.6)
panel(a,'a   Still unresolved','Failures so far','Share of all bugs')
a.plot(k,surv['mixture']*100,lw=1.9,c=blue,label='Two groups')
a.plot(k,surv['constant']*100,lw=1.7,ls='--',c=orange,label='Constant chance')
a.scatter(k,surv['simulated']*100,s=19,facecolors='white',edgecolors=blue,zorder=3,label='Simulation')
a.set(xlim=(-.15,10.15),xticks=k[::2],ylim=(-3,104))
a.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
a.legend(loc='upper right',fontsize=9)
panel(b,'b   With a four-attempt limit','Total time (minutes)','Probability')
t=dist['minutes']
p=dist['probability']*100
b.bar(t,p,width=1.55,color=[green]*4+[orange])
b.set(xticks=[2,4,6,8,14,20,28],xlim=(.1,30.2),ylim=(0,51))
b.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
b.annotate('Handoff\n26.2%',(28,p[-1]),(19,37),ha='center',fontsize=10,
           arrowprops=dict(arrowstyle='->',lw=.9))
b.text(4.2,45,'43.5%',ha='center',fontsize=10)
b.text(17.5,5,'No finishes\nfrom 9 to 27',ha='center',fontsize=9.5)
save('duration')

