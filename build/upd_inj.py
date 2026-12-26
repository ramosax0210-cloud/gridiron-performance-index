import re,json,collections,pandas as pd
P='../site/data.js'; s=open(P).read()
def grab(name):
    i=s.index('const '+name+' = ')+len('const '+name+' = '); j=s.index(';\n',i); return i,j,json.loads(s[i:j])
MAP={'LA':'LAR','WAS':'WSH'}
def norm(n): n=re.sub(r"[.'’]","",n.lower()); n=re.sub(r"\s+(jr|sr|ii|iii|iv|v)$","",n.strip()); return re.sub(r"\s+"," ",n)
I=pd.read_parquet('../data/raw/inj.parquet')
# Each team's latest FINAL report: the latest week in which it has game statuses.
# A Wednesday practice report has no statuses yet and must not clear last week's.
_lw=I[I.report_status.notna()].groupby('team').week.max()
I=I[I.apply(lambda r: r.team in _lw.index and r.week==_lw[r.team], axis=1)].copy(); WK=int(I.week.max()); I['team']=I.team.replace(MAP)
print('report weeks by team', _lw.value_counts().to_dict())
rep={}
for _,r in I.iterrows():
    st=r.report_status if isinstance(r.report_status,str) else 'Active'
    rep[(r.team,norm(r.full_name))]=(st,r.position,r.report_primary_injury if isinstance(r.report_primary_injury,str) else (r.practice_primary_injury if isinstance(r.practice_primary_injury,str) else ''),r.practice_status if isinstance(r.practice_status,str) else '', r.full_name)
teams_rep=set(I.team)
print('report rows',len(rep),'teams',len(teams_rep), collections.Counter(v[0] for v in rep.values()))
a,b,inj=grab('INJURIES'); changes=collections.Counter()
for tm in inj:
    if tm not in teams_rep: continue
    seen=set()
    for e in inj[tm]:
        k=(tm,norm(e[0])); seen.add(k)
        if k in rep:
            st=rep[k][0]
            if st!=e[2] and e[2]!='Injured Reserve':
                changes[(e[2],st)]+=1; e[2]=st; e[6]=f"Week {WK} official report: {st.lower()}; practice: {rep[k][3].lower() or 'n/a'} (nflverse)"
        elif e[2] in ('Questionable','Doubtful'):
            changes[(e[2],'Active (off report)')]+=1; e[2]='Active'; e[6]=f'Not on the Week {WK} official injury report (nflverse)'
    for k,v in rep.items():
        if k[0]==tm and k not in seen and v[0] in ('Out','Doubtful','Questionable'):
            inj[tm].append([v[4],v[1],v[0],'2026-12-23',v[2],'',f"Week {WK} official report: {v[0].lower()}; practice: {v[3].lower() or 'n/a'} (nflverse)"]); changes[('new',v[0])]+=1
s2=s[:a]+json.dumps(inj,separators=(',',':'),ensure_ascii=False)+s[b:]
s=s2
a,b,dep=grab('DEPTH'); dc=collections.Counter()
for tm,units in dep.items():
    if tm not in teams_rep: continue
    for u in units:
        for pos in u[1]:
            for p in pos[1]:
                k=(tm,norm(p[0]))
                if k in rep:
                    st=rep[k][0]; new='' if st=='Active' else st
                    if p[1]!='Injured Reserve' and p[1]!=new: dc[(p[1],new)]+=1; p[1]=new
                elif p[1] in ('Questionable','Doubtful'): dc[(p[1],'')]+=1; p[1]=''
s=s[:a]+json.dumps(dep,separators=(',',':'),ensure_ascii=False)+s[b:]
s=re.sub(r'const DATA_STAMP = "[^"]+"','const DATA_STAMP = "2026-12-25 23:40 UTC"',s)
s=s.replace('/* GPI supporting data - pulled from ESPN public endpoints, 2026-12-08 00:57 UTC','/* GPI supporting data - pulled from ESPN public endpoints, 2026-12-08 00:57 UTC;\n   injury statuses in INJURIES and DEPTH refreshed 2026-12-25 23:40 UTC from the latest weekly official\n   NFL injury report (nflverse). IR, suspensions and long-term Out entries are kept from ESPN.',1)
open(P,'w').write(s)
print('INJ',dict(changes)); print('DEPTH',dict(dc))

# A quarterback who started his team's latest game is playing, whatever the
# 8 Dec ESPN depth chart says: clear his status and put him first.
s=open(P).read()
a,b,dep=grab('DEPTH'); a2,b2,inj=grab('INJURIES')
Q=pd.read_parquet('./qbgames.parquet'); Q=Q[Q.season==2026]
Q=Q.sort_values('db',ascending=False).drop_duplicates(['game_id','posteam'])
last=Q.sort_values('week').groupby('posteam').tail(1)
outnow={(t,n) for (t,n),v in rep.items() if v[0] in ('Out','Doubtful')}
for _,r in last.iterrows():
    tm=r.posteam; ini,ln=r['name'].split('.',1)
    for u in dep.get(tm,[]):
        for pos in u[1]:
            if pos[0]!='QB': continue
            for idx,p in enumerate(pos[1]):
                nm=norm(p[0])
                if nm.split()[-1]==norm(ln).split()[-1] and nm[0]==ini.lower()[0]:
                    if (tm,nm) in outnow: continue
                    if p[1] or idx>0:
                        print('QB fix',tm,p[0],'status',repr(p[1]),'pos',idx,'-> starter')
                        p[1]=''; pos[1].insert(0,pos[1].pop(idx))
                        for e in inj.get(tm,[]):
                            if norm(e[0])==nm: e[2]='Active'; e[6]='Started the most recent game (nflverse play-by-play)'
s=s[:a]+json.dumps(dep,separators=(',',':'),ensure_ascii=False)+s[b:]
a2,b2,_=grab('INJURIES') if False else (None,None,None)
i=s.index('const INJURIES = ')+len('const INJURIES = '); j=s.index(';\n',i)
s=s[:i]+json.dumps(inj,separators=(',',':'),ensure_ascii=False)+s[j:]
open(P,'w').write(s)
