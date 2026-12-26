import re, json, pandas as pd, numpy as np
from evalm import nvp, dec
s=open('../site/index.html').read()
blk=s[s.index('const PICKS_LOG = {'):s.index('function loggedPick')]
G=pd.read_csv('../data/raw/games.csv'); G=G[(G.season==2026)&(G.game_type=='REG')]
M={'LA':'LAR','WAS':'WSH'}; G['a']=G.away_team.replace(M); G['h']=G.home_team.replace(M)
rows=[]; wk=None
for line in blk.split('\n'):
    m=re.match(r'\s*(\d+): \{',line)
    if m: wk=int(m.group(1)); continue
    m=re.match(r'\s*"(\w+)@(\w+)":\s*\["(\w+)",\s*([\d.]+),\s*(\d)\]',line)
    if m:
        a,h,pk,p,lv=m.groups(); g=G[(G.week==wk)&(G.a==a)&(G.h==h)].iloc[0]
        if pd.isna(g.home_score): continue
        pm=nvp(g.home_moneyline,g.away_moneyline); pmk=pm if pk==h else 1-pm
        ml=g.home_moneyline if pk==h else g.away_moneyline
        won=bool((g.home_score>g.away_score)==(pk==h)) if g.home_score!=g.away_score else None
        rows.append(dict(week=wk,game=f'{a}@{h}',pick=pk,p=float(p),lvl=int(lv),pmkt=round(pmk,4),ml=int(ml),won=won,pl=(dec(ml)-1) if won else (-1 if won is False else 0),spread=g.spread_line,res=g.home_score-g.away_score))
R=pd.DataFrame(rows); y=R.won.astype(float)
ll=lambda p:-np.mean(y*np.log(p)+(1-y)*np.log(1-p))
out=dict(n=len(R),wins=int(R.won.sum()),app_ll=round(ll(R.p),4),mkt_ll=round(ll(R.pmkt),4),app_brier=round(np.mean((R.p-y)**2),4),mkt_brier=round(np.mean((R.pmkt-y)**2),4),
  agree=int((R.pmkt>0.5).sum()),roi_all=round(R.pl.mean(),4),units_all=round(R.pl.sum(),2),
  n3=int((R.lvl>=2).sum()),units3=round(R[R.lvl>=2].pl.sum(),2),roi3=round(R[R.lvl>=2].pl.mean(),4),w3=int(R[R.lvl>=2].won.sum()),
  dis_n=int((R.pmkt<0.5).sum()),dis_w=int(R[R.pmkt<0.5].won.sum()),dis_units=round(R[R.pmkt<0.5].pl.sum(),2),
  rows=R.to_dict('records'))
json.dump(out,open('logged_out.json','w'),default=float)
print({k:v for k,v in out.items() if k!='rows'})
print(R.groupby('week').agg(n=('won','size'),w=('won','sum'),u=('pl','sum')))
