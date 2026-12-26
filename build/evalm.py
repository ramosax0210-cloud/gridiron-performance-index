import pandas as pd, numpy as np, sys, json
from scipy.stats import norm
sys.path.insert(0,'.')
TG=pd.read_parquet('./teamgames.parquet')
def nvp(hml,aml):
    ih=100/(hml+100) if hml>0 else -hml/(-hml+100); ia=100/(aml+100) if aml>0 else -aml/(-aml+100)
    return ih/(ih+ia)
def dec(ml): return 1+(ml/100 if ml>0 else 100/-ml)
def v1_margin(D):
    TG['tw']=TG.plays
    res=[]
    for _,g in D.iterrows():
        s,w=g.season,g.week
        def r(tm,side):
            col='posteam' if side=='o' else 'defteam'
            a=TG[(TG[col]==tm)&(TG.season==s-1)]; b=TG[(TG[col]==tm)&(TG.season==s)&(TG.week<w)]
            v25=np.average(a.raw_epa,weights=a.plays) if len(a) else 0
            v26=np.average(b.raw_epa,weights=b.plays) if len(b) else 0
            return v25,v26,len(b)
        oh=r(g.home,'o'); dh=r(g.home,'d'); oa=r(g.away,'o'); da=r(g.away,'d')
        # league games each so far (approx: team games)
        n=(oh[2]+oa[2])/2; W=min(0.85,n/(n+6))
        b=lambda x:(1-W)*x[0]+W*x[1]
        res.append(0.65*63*((b(oh)+b(da))-(b(oa)+b(dh)))+1.8)
    return np.array(res)

def logloss(p,y): p=np.clip(p,1e-4,1-1e-4); return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
def brier(p,y): return np.mean((p-y)**2)

MF=['net','pass','rush','early','qbd','rest']
TF=['offsum','passsum','pace','lg','qbsum','dome','wind']
def fit_ols(X,y,ridge=1.0):
    X1=np.c_[X,np.ones(len(X))]; P=np.eye(X1.shape[1])*ridge; P[-1,-1]=0
    return np.linalg.solve(X1.T@X1+P,X1.T@y)
def pred(beta,X): return np.c_[X,np.ones(len(X))]@beta

def walk(D, mf=MF, tf=TF, start_t=None):
    D=D.sort_values('t').copy(); D['y']=D.hs-D.as_; D['tot']=D.hs+D.as_
    D['m2']=np.nan; D['tot2']=np.nan; D['sig']=np.nan; D['tsig']=np.nan; D['wb']=np.nan; D['blend_m']=np.nan; D['tb']=np.nan; D['blend_t']=np.nan
    D['pm']=[nvp(a,b) if not(np.isnan(a) or np.isnan(b)) else np.nan for a,b in zip(D.hml,D.aml)]
    for t0 in sorted(D.t.unique()):
        tr=D[(D.t<t0)&D.y.notna()]; te=D.t==t0
        if len(tr)<200: continue
        b=fit_ols(tr[mf].values,tr.y.values,ridge=0.5)
        D.loc[te,'m2']=pred(b,D.loc[te,mf].values)
        res=tr.y.values-pred(b,tr[mf].values); D.loc[te,'sig']=res.std()
        bt=fit_ols(tr[tf].values,tr.tot.values,ridge=0.5)
        D.loc[te,'tot2']=pred(bt,D.loc[te,tf].values); D.loc[te,'tsig']=(tr.tot.values-pred(bt,tr[tf].values)).std()
        # blend weights: regress y on [model, spread] using only rows that have the OOS model prediction
        tb=tr[tr.m2.notna()&tr.spread.notna()]
        if len(tb)>=150:
            X=np.c_[tb.m2.values,tb.spread.values]; wts=np.linalg.lstsq(X,tb.y.values,rcond=None)[0]
            wm=float(np.clip(wts[0]/(wts[0]+wts[1]),0,1)) if (wts[0]+wts[1])>0 else 0
            D.loc[te,'wb']=wm
            X=np.c_[tb.tot2.values,tb.total_line.values]; wt=np.linalg.lstsq(X,tb.tot.values,rcond=None)[0]
            D.loc[te,'tb']=float(np.clip(wt[0]/(wt[0]+wt[1]),0,1)) if (wt[0]+wt[1])>0 else 0
    D['wb']=D.wb.fillna(0.0); D['tb']=D.tb.fillna(0.0)
    D['blend_m']=D.wb*D.m2+(1-D.wb)*D.spread
    D['blend_t']=D.tb*D.tot2+(1-D.tb)*D.total_line
    return D

def cover_p(mu,line,sig):
    # P(result > line), P(push)
    if float(line).is_integer():
        pp=norm.cdf((line+0.5-mu)/sig)-norm.cdf((line-0.5-mu)/sig)
        return 1-norm.cdf((line+0.5-mu)/sig), pp
    return 1-norm.cdf((line-mu)/sig),0.0

def bets(D, mcol, tcol, thr=0.03, label=''):
    rec=[]
    for _,g in D.iterrows():
        if np.isnan(g[mcol]) or np.isnan(g.y): continue
        sig=g.sig
        # moneyline
        if not np.isnan(g.hml):
            ph=norm.cdf(g[mcol]/sig)
            for side,p,ml,win in [('H',ph,g.hml,g.y>0),('A',1-ph,g.aml,g.y<0)]:
                ev=p*dec(ml)-1
                if ev>thr: rec.append(('ML',g.season,g.week,ev,(dec(ml)-1) if win else (0 if g.y==0 else -1),p))
        # spread: home covers if y>spread
        if not np.isnan(g.spread) and not np.isnan(g.hso):
            pc,pp=cover_p(g[mcol],g.spread,sig)
            for side,p,o,res in [('H',pc,g.hso,g.y-g.spread),('A',1-pc-pp,g.aso,g.spread-g.y)]:
                ev=p*dec(o)-1+pp*1 - pp  # push returns stake: ev = p*(d-1) - (1-p-pp)
                ev=p*(dec(o)-1)-(1-p-pp)
                if ev>thr: rec.append(('ATS',g.season,g.week,ev,(dec(o)-1) if res>0 else (0 if res==0 else -1),p))
        if tcol and not np.isnan(g.total_line) and not np.isnan(g.oo) and not np.isnan(g[tcol]):
            po,pp=cover_p(g[tcol],g.total_line,g.tsig)
            for side,p,o,res in [('O',po,g.oo,g.tot-g.total_line),('U',1-po-pp,g.uo,g.total_line-g.tot)]:
                ev=p*(dec(o)-1)-(1-p-pp)
                if ev>thr: rec.append(('TOT',g.season,g.week,ev,(dec(o)-1) if res>0 else (0 if res==0 else -1),p))
    return pd.DataFrame(rec,columns=['mkt','season','week','ev','pl','p'])

def summarize(D, seasons):
    E=D[D.season.isin(seasons)&D.y.notna()&D.m2.notna()&D.pm.notna()&(D.y!=0)]
    y=(E.y>0).astype(float).values
    out={}
    for name,p in [('v1',norm.cdf(E.v1/13.2).clip(.03,.97)),('v2',norm.cdf(E.m2/E.sig)),('market',E.pm.values),('blend',norm.cdf(E.blend_m/E.sig)),('home_only',np.full(len(E),0.56))]:
        p=np.asarray(p); out[name]=dict(n=len(E),logloss=logloss(p,y),brier=brier(p,y),acc=float(np.mean((p>0.5)==(y==1))))
    # ATS straight: pick side by model vs closing spread
    for name,col in [('v1','v1'),('v2','m2'),('blend','blend_m')]:
        A=E[E.spread.notna()&(E.y!=E.spread)]
        pick_home=A[col]>A.spread; win=np.where(pick_home,A.y>A.spread,A.y<A.spread)
        out[name]['ats']=float(win.mean()); out[name]['ats_n']=len(A)
        out[name]['mae']=float(np.mean(np.abs(E[col]-E.y)))
    out['market']['mae']=float(np.mean(np.abs(E.spread-E.y)))
    T=D[D.season.isin(seasons)&D.tot.notna()&D.tot2.notna()]
    out['tot']=dict(mae_model=float(np.mean(np.abs(T.tot2-T.tot))),mae_mkt=float(np.mean(np.abs(T.total_line-T.tot))),mae_blend=float(np.mean(np.abs(T.blend_t-T.tot))))
    return out
