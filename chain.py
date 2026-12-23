"""Independent checks of the four-attempt chain and its time distribution."""
import numpy as np
from simulate import survival, table, C, H, OUT


def run():
    n=4
    k=np.arange(n+1)
    s=survival(k)
    h=1-s[1:]/s[:-1]
    # State order U0, U1, U2, U3, pass, handoff. Rows are current states.
    P=np.eye(n+2)
    P[:n]=0
    for i in range(n):
        P[i,n]=h[i]
        P[i,i+1 if i<n-1 else n+1]=1-h[i]
    labels=['U0','U1','U2','U3','pass','handoff']
    table('transition.csv',['state']+labels,zip(labels,*P.T))
    paths=np.array([np.linalg.matrix_power(P,int(j))[0] for j in k])
    table('occupancy.csv',['step']+labels,zip(k,*paths.T))
    Q=P[:n,:n]
    F=np.linalg.inv(np.eye(n)-Q)
    B=F@P[:n,n:]
    table('absorption.csv',['state','expected_steps','pass','handoff'],
          zip(labels[:n],F.sum(1),*B.T))
    assert np.allclose(P.sum(1),1) and np.allclose(paths[-1,n:],B[0])
    assert np.allclose(F[0],s[:-1])
    t=np.r_[C*k[1:],C*n+H]
    prob=np.r_[-np.diff(s),s[-1]]
    cohort=np.loadtxt(OUT/'cohort.csv',skiprows=1,delimiter=',',usecols=(1,2)).sum(1)
    sim=np.r_[cohort[:n],cohort[n:].sum()]/cohort.sum()
    table('times.csv',['minutes','probability','simulated'],zip(t,prob,sim))
    a=np.arange(11)
    table('survival.csv',['failures','mixture','constant','simulated'],
          zip(a,survival(a),s[1]**a,1-np.r_[0,cohort[:10].cumsum()]/cohort.sum()))
    assert np.isclose(t@prob,C*F[0].sum()+H*B[0,1])
    assert np.isclose(t@sim,9.741046)
    print('Four-step occupancy',paths[-1])
    print('Mean attempts',F[0].sum(),'time',prob@t,'SD',np.sqrt(prob@(t-prob@t)**2))
    print('Pass chance given two failures',h[2])
    print('Approximate minutes, homogeneous unlimited and mixture unlimited',
          C/(1-s[1]), C*(.7/.60+.3/.05))
if __name__=='__main__':
    run()
