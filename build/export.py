import sys; sys.path.insert(0,'.')
from evalm import *
from engine import ratings_asof, tix, TEAMS, TI, QG
import re, json
D=pd.read_parquet('eval_10_25_150.parquet')
D['v1sig']=13.2
r4=lambda x: None if x is None or (isinstance(x,float) and np.isnan(x)) else round(float(x),4)
OUT={}
# ---------- per-season scoring ----------
seasons=[2023,2024,2025,2026]
rows=[]
for s in seasons+['all']:
    ss=seasons if s=='all' else [s]
    sm=summarize(D,ss)
    rows.append(dict(season=s,n=sm['v2']['n'],**{f'{k}_{m}':r4(sm[k][m]) for k in ['v1','v2','market','blend'] for m in ['logloss','brier','acc','mae'] if m in sm[k]},
        v1_ats=r4(sm['v1']['ats']),v2_ats=r4(sm['v2']['ats']),blend_ats=r4(sm['blend']['ats']),ats_n=sm['v2']['ats_n'],
        tot_mae_model=r4(sm['tot']['mae_model']),tot_mae_mkt=r4(sm['tot']['mae_mkt'])))
OUT['scores']=rows
# ---------- betting sims ----------
sims=[]; curves={}
def mdd(pl):
    c=np.cumsum(pl); peak=np.maximum.accumulate(np.r_[0,c])[1:]; return float((c-peak).min()) if len(c) else 0
for name,mc,tc,sig in [('v1','v1',None,13.2),('v2','m2','tot2',None),('blend','blend_m','blend_t',None)]:
    E=D[D.season.isin(seasons)].copy()
    if sig: E['sig']=sig
    for thr in [0.0,0.03,0.06]:
        B=bets(E,mc,tc,thr)
        for mk,b in list(B.groupby('mkt'))+[('ALL',B)]:
            n=len(b); u=b.pl.sum(); sd=b.pl.std() if n>1 else 0
            sims.append(dict(model=name,thr=thr,mkt=mk,n=n,units=r4(u),roi=r4(u/n if n else 0),win=r4((b.pl>0).mean() if n else 0),
                se=r4(sd/np.sqrt(n) if n>1 else 0),mdd=r4(mdd(b.pl.values)),
                by=[dict(season=int(k),n=len(v),units=r4(v.pl.sum())) for k,v in b.groupby('season')]))
            if thr==0.03 and mk=='ALL': curves[name]=[r4(x) for x in np.cumsum(b.sort_values(['season','week']).pl.values)]
OUT['sims']=sims; OUT['curves']=curves
# ---------- calibration OOS ----------
E=D[D.season.isin(seasons)&D.y.notna()&(D.y!=0)&D.m2.notna()&D.pm.notna()]
y=(E.y>0).astype(float).values
cal={}
for name,p in [('v2',norm.cdf(E.m2/E.sig)),('market',E.pm.values),('v1',norm.cdf(E.v1/13.2).clip(.03,.97))]:
    p=np.asarray(p); bins=np.linspace(0,1,11); idx=np.clip(np.digitize(p,bins)-1,0,9)
    cal[name]=[dict(lo=r4(bins[i]),hi=r4(bins[i+1]),n=int((idx==i).sum()),pred=r4(p[idx==i].mean()) if (idx==i).any() else None,obs=r4(y[idx==i].mean()) if (idx==i).any() else None) for i in range(10)]
OUT['calib']=cal
# ---------- disagreement buckets (does the model know something the market doesn't?) ----------
E2=D[D.season.isin(seasons)&D.y.notna()&D.spread.notna()&D.m2.notna()].copy()
E2['dis']=E2.m2-E2.spread; E2=E2[E2.y!=E2.spread]
E2['b']=pd.cut(E2.dis.abs(),[0,1.5,3,5,8,99],labels=['0-1.5','1.5-3','3-5','5-8','8+'])
E2['win']=np.where(E2.dis>0,E2.y>E2.spread,E2.y<E2.spread)
OUT['disagree']=[dict(bucket=str(k),n=len(v),cover=r4(v.win.mean())) for k,v in E2.groupby('b',observed=True)]
# ---------- current ratings ----------
t0=tix(2026,15); R=ratings_asof(t0,10,25,150)
rat=[]
o,d,mu,hf=R['r']['epa']; po,pd_,_,_=R['r']['pepa']; ro,rd,_,_=R['r']['repa']; so,sd,_,_=R['r']['sr']; eo,ed,_,_=R['r']['eepa']
for t in TEAMS:
    i=TI[t]; rat.append(dict(team=t,off=r4(o[i]),def_=r4(d[i]),net=r4(o[i]-d[i]),poff=r4(po[i]),pdef=r4(pd_[i]),roff=r4(ro[i]),rdef=r4(rd[i]),
        sroff=r4(so[i]),srdef=r4(sd[i]),eoff=r4(eo[i]),edef=r4(ed[i]),pace=r4(R['pace'][t])))
OUT['ratings']=sorted(rat,key=lambda x:-x['net']); OUT['rating_hfa']=r4(hf)
# ---------- upcoming games ----------
import datetime as _dt
from zoneinfo import ZoneInfo as _Z
_G=pd.read_csv('../data/raw/games.csv'); _G=_G[(_G.season==2026)&(_G.game_type=='REG')]
_now=_dt.datetime.now(_dt.timezone.utc)
_ko={r.game_id:_dt.datetime.strptime(r.gameday+' '+r.gametime,'%Y-%m-%d %H:%M').replace(tzinfo=_Z('America/New_York')) for _,r in _G.iterrows() if isinstance(r.gametime,str)}
_gid={(r.week,r.away_team.replace('LA','LAR') if r.away_team=='LA' else r.away_team.replace('WAS','WSH') if r.away_team=='WAS' else r.away_team):r.game_id for _,r in _G.iterrows()}
D['gid']=[ _gid.get((w,a)) for w,a in zip(D.week,D.away)]
up=D[(D.season==2026)&D.hs.isna()&D.spread.notna()&D.hml.notna()&D.gid.map(lambda x: x in _ko and _ko[x]>_now)].copy()
up=up[up.week<=up.week.min()+1]
def mlp(ml): return 100/(ml+100) if ml>0 else -ml/(-ml+100)
def amer(p):
    p=min(max(p,0.01),0.99); return round(-100*p/(1-p)) if p>=0.5 else round(100*(1-p)/p)
games=[]
for _,g in up.iterrows():
    sig=g.sig; tsig=g.tsig; wb=g.wb; tb=g.tb
    pm=nvp(g.hml,g.aml)
    p_model=float(norm.cdf(g.m2/sig)); p_cal=(1-wb)*pm+wb*p_model
    mcal=g.blend_m; tcal=g.blend_t
    hq=g.qbh; aq=g.qba
    # team totals: split projected total by margin
    ht=(g.tot2+g.m2)/2; at=(g.tot2-g.m2)/2
    mk=[]
    def add(market,side,line,odds,p_mod,p_c,ppush=0.0):
        if odds is None or np.isnan(odds): return
        imp=mlp(odds); d_=dec(odds)
        ev_m=p_mod*(d_-1)-(1-p_mod-ppush); ev_c=p_c*(d_-1)-(1-p_c-ppush)
        mk.append(dict(market=market,side=side,line=r4(line),odds=int(odds),implied=r4(imp),p_model=r4(p_mod),p_cal=r4(p_c),push=r4(ppush),ev_model=r4(ev_m),ev_cal=r4(ev_c),fair=amer(p_c/(1-ppush) if ppush<1 else p_c)))
    # ML
    add('ML',g.home,None,g.hml,p_model,p_cal); add('ML',g.away,None,g.aml,1-p_model,1-p_cal)
    # spread (home covers if result > spread_line); market no-vig cover prob from spread odds
    pcm,ppm=cover_p(g.m2,g.spread,sig); pcc,ppc=cover_p(mcal,g.spread,sig)
    add('SPREAD',g.home,-g.spread,g.hso,pcm,pcc,ppm); add('SPREAD',g.away,g.spread,g.aso,1-pcm-ppm,1-pcc-ppc,ppm)
    pom,ppo=cover_p(g.tot2,g.total_line,tsig); poc,ppoc=cover_p(tcal,g.total_line,tsig)
    add('TOTAL','Over',g.total_line,g.oo,pom,poc,ppo); add('TOTAL','Under',g.total_line,g.uo,1-pom-ppo,1-poc-ppoc,ppo)
    games.append(dict(week=int(g.week),kick=_ko[g.gid].astimezone(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M'),game=f'{g.away}@{g.home}',home=g.home,away=g.away,hqb=g.hqn if isinstance(g.hqn,str) else None,aqb=g.aqn if isinstance(g.aqn,str) else None,
        spread=r4(g.spread),total=r4(g.total_line),p_mkt=r4(pm),p_model=r4(p_model),p_cal=r4(p_cal),m_model=r4(g.m2),m_cal=r4(mcal),sig=r4(sig),
        t_model=r4(g.tot2),t_cal=r4(tcal),tsig=r4(tsig),ht=r4(ht),at=r4(at),wb=r4(wb),qbh=r4(hq),qba=r4(aq),
        f=dict(net=r4(g.net),pas=r4(g['pass']),rush=r4(g.rush),early=r4(g.early),qbd=r4(g.qbd),rest=r4(g.rest)),markets=mk))
OUT['games']=games; OUT['week']=int(min(x['week'] for x in games))
OUT['model_coef_note']='margin = OLS on [adj net EPA edge, pass edge, rush edge, early-down edge, QB delta, rest diff], refit every week on prior games only'
json.dump(OUT,open('engine_out.json','w'))
print(json.dumps(OUT['scores'][-1],indent=0)[:900]); print(OUT['disagree']); 
for g in games[:16]: print(g['game'],g['spread'],round(g['m_model'],1),round(g['m_cal'],2),g['p_mkt'],g['p_model'],g['total'],round(g['t_model'],1),[ (m['market'],m['side'],m['ev_cal']) for m in g['markets'] if m['ev_cal']>0])
