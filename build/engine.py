import pandas as pd, numpy as np, json, math, sys
from scipy.stats import norm
MAP={'LA':'LAR','WAS':'WSH','OAK':'LV','SD':'LAC','STL':'LAR'}
TG=pd.read_parquet('./teamgames.parquet')
QG=pd.read_parquet('./qbgames.parquet')
G=pd.read_csv('../data/raw/games.csv')
G=G[(G.season>=2021)&(G.game_type=='REG')].copy()
for c in ['away_team','home_team']: G[c]=G[c].replace(MAP)
def tix(s,w): return (s-2021)*30+w
TG['t']=tix(TG.season,TG.week); QG['t']=tix(QG.season,QG.week); G['t']=tix(G.season,G.week)
TEAMS=sorted(TG.posteam.unique()); TI={t:i for i,t in enumerate(TEAMS)}; NT=len(TEAMS)

def ridge_ratings(sub, col, wcol, decay, lam):
    """y = mu + off[posteam] + def[defteam] + hfa*home ; returns off, def(allowed), mu"""
    sub=sub[sub[col].notna()]
    n=len(sub); X=np.zeros((n,2*NT+2)); 
    X[np.arange(n),sub.posteam.map(TI).values]=1
    X[np.arange(n),NT+sub.defteam.map(TI).values]=1
    X[:,2*NT]=sub.home.values; X[:,2*NT+1]=1
    w=sub[wcol].values*decay[sub.index.get_indexer(sub.index)] if False else sub[wcol].values*sub['dw'].values
    y=sub[col].values
    P=np.full(2*NT+2,lam); P[-1]=0; P[-2]=lam*0.01
    A=(X.T*w)@X+np.diag(P); b=(X.T*w)@y
    beta=np.linalg.solve(A,b)
    return beta[:NT],beta[NT:2*NT],beta[-1],beta[-2]

def ratings_asof(t0, H=10.0, lam=25.0, K=150.0, qbprior=-0.25):
    sub=TG[TG.t<t0].copy()
    sub=sub[sub.t>=t0-60]
    sub['dw']=0.5**((t0-sub.t)/H)
    r={}
    for col,wc in [('epa','w'),('pepa','np'),('repa','nr'),('sr','w'),('eepa','w')]:
        o,d,mu,h=ridge_ratings(sub,col,wc,None,lam)
        r[col]=(o,d,mu,h)
    # pace: plays per game decayed
    pace={}
    for tm in TEAMS:
        s=sub[sub.posteam==tm]; pace[tm]=np.average(s.plays,weights=s.dw) if len(s) else 62
    # team recent pass epa per db (unadjusted)
    tp={}
    for tm in TEAMS:
        s=sub[(sub.posteam==tm)&sub.pepa.notna()]; tp[tm]=np.average(s.pepa,weights=s.np*s.dw) if len(s) else 0
    # qb ratings
    q=QG[(QG.t<t0)&(QG.t>=t0-90)].copy(); q['dw']=0.5**((t0-q.t)/(H*1.6))
    q['wq']=q.qepa*q.dw; q['wd']=q.db*q.dw
    qq=q.groupby('id').agg(wq=('wq','sum'),wd=('wd','sum'),name=('name','last'),team=('posteam','last'),db=('db','sum'))
    qq['rating']=(qq.wq+qbprior*K)/(qq.wd+K)
    # league pts per team-game recent
    gg=G[(G.t<t0)&G.home_score.notna()&(G.t>=t0-40)]
    lw=0.5**((t0-gg.t)/20.0)
    lgpts=np.average((gg.home_score+gg.away_score)/2,weights=lw) if len(gg) else 22.5
    return dict(r=r,pace=pace,tp=tp,qb=qq,lgpts=lgpts)

QB_UNKNOWN=-0.25
def team_starter(tm, t0):
    q=QG[(QG.posteam==tm)&(QG.t<t0)]
    if not len(q): return None
    last=q[q.t==q.t.max()].sort_values('db',ascending=False)
    return last.id.iloc[0]

def feats(R, h, a, hq, aq):
    r=R['r']; i,j=TI[h],TI[a]
    o,d,mu,hf=r['epa']; po,pd_,pmu,_=r['pepa']; ro,rd,rmu,_=r['repa']; so,sd,_,_=r['sr']; eo,ed,_,_=r['eepa']
    f={}
    f['net']=(o[i]+d[j])-(o[j]+d[i])
    f['pass']=(po[i]+pd_[j])-(po[j]+pd_[i])
    f['rush']=(ro[i]+rd[j])-(ro[j]+rd[i])
    f['sr']=(so[i]+sd[j])-(so[j]+sd[i])
    f['early']=(eo[i]+ed[j])-(eo[j]+ed[i])
    def qd(tm,qid):
        qb=R['qb']
        if qid is None or qid not in qb.index: rq=QB_UNKNOWN  # unknown / rookie: replacement level
        else: rq=qb.loc[qid,'rating']
        return rq-R['tp'][tm]
    f['qbd']=qd(h,hq)-qd(a,aq)
    f['qbh']=qd(h,hq); f['qba']=qd(a,aq)
    f['offsum']=(o[i]+d[j])+(o[j]+d[i])
    f['passsum']=(po[i]+pd_[j])+(po[j]+pd_[i])
    f['pace']=(R['pace'][h]+R['pace'][a])/2
    f['lg']=R['lgpts']
    f['qbsum']=qd(h,hq)+qd(a,aq)
    f['hp']=(o[i]+d[j]); f['ap']=(o[j]+d[i])
    return f

def nv(ml):
    return 100/(ml+100) if ml>0 else -ml/(-ml+100)
def dec(ml): return 1+ (ml/100 if ml>0 else 100/-ml)

import os
QBO=json.load(open('./qb_overrides.json')) if os.path.exists('./qb_overrides.json') else {}
def build(H=10.0, lam=25.0, K=150.0, seasons=range(2022,2027)):
    out=[]
    for s in seasons:
        for w in range(1,19):
            gs=G[(G.season==s)&(G.week==w)]
            if not len(gs): continue
            t0=tix(s,w); R=ratings_asof(t0,H,lam,K)
            for _,g in gs.iterrows():
                h,a=g.home_team,g.away_team
                hq=g.home_qb_id if isinstance(g.home_qb_id,str) else team_starter(h,t0)
                aq=g.away_qb_id if isinstance(g.away_qb_id,str) else team_starter(a,t0)
                ov=QBO.get(g.game_id,{}); hqn,aqn=g.home_qb_name,g.away_qb_name
                if 'home' in ov: hq=ov['home']['id']; hqn=ov['home']['name']
                if 'away' in ov: aq=ov['away']['id']; aqn=ov['away']['name']
                f=feats(R,h,a,hq,aq)
                f.update(dict(game_id=g.game_id,season=s,week=w,t=t0,home=h,away=a,hs=g.home_score,as_=g.away_score,
                    spread=g.spread_line,total_line=g.total_line,hml=g.home_moneyline,aml=g.away_moneyline,
                    hso=g.home_spread_odds,aso=g.away_spread_odds,oo=g.over_odds,uo=g.under_odds,
                    rest=(g.home_rest-g.away_rest) if not pd.isna(g.home_rest) else 0,div=g.div_game,
                    dome=1 if g.roof in ('dome','closed') else 0, wind=g.wind if not pd.isna(g.wind) else (0 if g.roof in('dome','closed') else 8),
                    hqn=hqn,aqn=aqn))
                out.append(f)
        print('built',s,file=sys.stderr)
    return pd.DataFrame(out)

if __name__=='__main__':
    H=float(sys.argv[1]) if len(sys.argv)>1 else 10; lam=float(sys.argv[2]) if len(sys.argv)>2 else 25; K=float(sys.argv[3]) if len(sys.argv)>3 else 150
    D=build(H,lam,K); D.to_parquet(f'./feat_{int(H)}_{int(lam)}_{int(K)}.parquet')
