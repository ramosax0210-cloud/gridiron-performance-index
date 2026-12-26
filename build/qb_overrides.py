# Replace the schedule's listed starter when the official report has him Out/Doubtful;
# the next healthy QB on the depth chart starts instead. Writes qb_overrides.json.
import json, re, pandas as pd
MAP={'LA':'LAR','WAS':'WSH'}
def norm(n): n=re.sub(r"[.'’]","",str(n).lower()); n=re.sub(r"\s+(jr|sr|ii|iii|iv|v)$","",n.strip()); return n
G=pd.read_csv('../data/raw/games.csv'); G=G[(G.season==2026)&(G.game_type=='REG')]
I=pd.read_parquet('../data/raw/inj.parquet'); _lw=I[I.report_status.notna()].groupby('team').week.max(); wk=int(_lw.max()); I=I[I.apply(lambda r: r.team in _lw.index and r.week==_lw[r.team], axis=1)&(I.position=='QB')]
out={(MAP.get(r.team,r.team),norm(r.full_name)) for _,r in I.iterrows() if r.report_status in ('Out','Doubtful')}
s=open('../site/data.js').read(); i=s.index('const DEPTH = ')+14; j=s.index(';\n',i); D=json.loads(s[i:j])
Q=pd.read_parquet('qbgames.parquet')
def qid(tm,name):
    last=norm(name).split()[-1]; first=norm(name)[0]
    c=Q[Q.name.str.lower().str.replace('.','',regex=False).str.endswith(last)&Q.name.str.lower().str.startswith(first)]
    return c.id.iloc[-1] if len(c) else None
REPORTED_START={'JAX'}   # starter reported back (see qb_news.py); his last report is stale
ov={}
for _,g in G[(G.week==wk)&G.home_score.isna()].iterrows():
    for side,tm,qb in [('away',MAP.get(g.away_team,g.away_team),g.away_qb_name),('home',MAP.get(g.home_team,g.home_team),g.home_qb_name)]:
        if (tm,norm(qb)) in out and tm not in REPORTED_START:
            qbs=[p for u in D[tm] for pos in u[1] if pos[0]=='QB' for p in pos[1]]
            nxt=[p for p in qbs if norm(p[0])!=norm(qb) and p[1] not in ('Out','Injured Reserve','Doubtful','Suspension')]
            if nxt:
                ov.setdefault(g.game_id,{})[side]={'id':qid(tm,nxt[0][0]),'name':nxt[0][0],'replacing':qb}
json.dump(ov,open('qb_overrides.json','w'),indent=1); print(ov)

# Reported starters for upcoming games where the schedule's projection is wrong.
# (A generic "latest starter" rule was tried and was wrong for ATL and PIT,
#  whose coaches named new starters, so changes are now entered from news.)
NEWS={("ARI",16):"Carson Beck",("MIA",16):"Malik Willis"}
for _,g in G[G.home_score.isna()].iterrows():
    for side,tm in [('away',MAP.get(g.away_team,g.away_team)),('home',MAP.get(g.home_team,g.home_team))]:
        nm=NEWS.get((tm,int(g.week)))
        if nm: ov.setdefault(g.game_id,{})[side]={'id':qid(tm,nm),'name':nm,'replacing':g[side+'_qb_name'],'why':'reported starter'}
json.dump(ov,open('qb_overrides.json','w'),indent=1); print(ov)
