"""Generate the synthetic cohort, paired comparisons and sensitivity grid."""
from pathlib import Path
import csv
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'data'
OUT.mkdir(exist_ok=True)
SEED=20261223
M=1_000_000
K=10
C,H=2.,20.
W,P,Q=.70,.60,.05
def survival(k,w=W):
    return w*(1-P)**k+(1-w)*(1-Q)**k
def table(filename,cols,rows):
    with (OUT/filename).open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(cols)
        wr.writerows(rows)
def ci(x):
    m=x.mean()
    d=1.96*x.std(ddof=1)/np.sqrt(x.size)
    return m,m-d,m+d
def time_cost(x,k,c=C,h=H):
    return c*np.minimum(x,k)+h*(x>k)
def run():
    rng=np.random.Generator(np.random.PCG64(SEED))
    easy=rng.random(M)<W
    # The sentinel K+1 means no pass by the last simulated attempt.
    x=np.full(M,K+1,dtype=np.int16)
    for k in range(1,K+1):
        ids=np.flatnonzero(x>k)
        accept=rng.random(len(ids))<np.where(easy[ids],P,Q)
        x[ids[accept]]=k
    table('cohort.csv',['first_pass_or_censored','easy','difficult'],
          [(i if i<=K else '>10',((x==i)&easy).sum(),((x==i)&~easy).sum()) for i in range(1,K+2)])
    n=np.arange(K+1)
    s=survival(n)
    attempts=np.r_[0,np.cumsum(s[:-1])]
    h=1-survival(n+1)/s
    costs=C*attempts+H*s
    ref=time_cost(x,4)
    rows=[]
    for k in n:
        y=time_cost(x,k)
        rows.append((k,1-s[k],(x<=k).mean(),attempts[k],costs[k],*ci(y),*ci(y-ref),h[k],(x==k+1).sum()/(x>k).sum() if k<K else '',(1-W)*(1-Q)**k/s[k]))
    table('results.csv',['cap','pass_exact','pass_sim','mean_attempts','time_exact','time_sim','low','high','diff_vs_4','diff_low','diff_high','next_exact','next_sim','hard_given_failures'],rows)
    sizes=np.unique(np.geomspace(100,M,180).astype(int))
    batches=ref.reshape(100,10000)
    table('convergence.csv',['bugs','running_mean','lower','upper'],[(i,*ci(ref[:i])) for i in sizes])
    table('batches.csv',['batch','mean_minutes'],enumerate(batches.mean(axis=1),1))
    grid=[]
    for w in np.linspace(.1,.9,81):
        surv=survival(n,w)
        a=np.r_[0,np.cumsum(surv[:-1])]
        for c in np.linspace(1.1,4.1,61):
            t=c*a+H*surv
            grid.append([w,c,int(t.argmin()),*t])
    table('sensitivity.csv',['easy_fraction','ai_minutes','best_cap']+['t'+str(i) for i in n],grid)
    assert np.isclose(s[4],.262271875) and np.argmin(costs)==4
    assert np.allclose(np.diff(costs),s[:-1]*(C-H*h[:-1]))
    assert np.isclose(batches.mean(),ref.mean())
    print('Largest absolute error in minutes',abs(np.array(rows,dtype=object)[:,5].astype(float)-costs).max())
    print('Share resolved at 4, simulation', (x<=4).mean())
if __name__=='__main__':
    run()
