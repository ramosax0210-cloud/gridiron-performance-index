import pandas as pd, re, json, datetime as dt
from zoneinfo import ZoneInfo
MAP={'LA':'LAR','WAS':'WSH'}
g=pd.read_csv('../data/raw/games.csv'); g=g[(g.season==2026)&(g.game_type=='REG')]
src=open('../site/schedule.js').read()
lines=src.split('\n'); out=[]; changed=0
idx={}
for _,r in g.iterrows():
    a=MAP.get(r.away_team,r.away_team); h=MAP.get(r.home_team,r.home_team)
    idx[(int(r.week),a,h)]=r
for ln in lines:
    m=re.match(r'^(\[?)\[(\d+),"([^"]+)","(\w+)","(\w+)",([^,]+),([^,]+),"(\w+)","([^"]*)"\](.*)$',ln)
    if not m: out.append(ln); continue
    pre,wk,iso,a,h,asc,hsc,st,net,tail=m.groups()
    r=idx.get((int(wk),a,h))
    if r is not None:
        if not pd.isna(r.gametime):
            t=dt.datetime.strptime(r.gameday+' '+r.gametime,'%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo('America/New_York')).astimezone(ZoneInfo('UTC'))
            iso2=t.strftime('%Y-%m-%dT%H:%M')
            if iso2!=iso: print('time',wk,a,h,iso,'->',iso2); iso=iso2
        if not pd.isna(r.home_score):
            nasc,nhsc=str(int(r.away_score)),str(int(r.home_score))
            if (nasc,nhsc,'post')!=(asc,hsc,st): changed+=1
            asc,hsc,st=nasc,nhsc,'post'
    else: print('nomatch',wk,a,h)
    out.append(f'{pre}[{wk},"{iso}","{a}","{h}",{asc},{hsc},"{st}","{net}"]{tail}')
s='\n'.join(out)
stamp='2026-12-25 23:40 UTC'
s=re.sub(r'nflverse schedules, [0-9: -]+UTC','ESPN scoreboard feed + nflverse schedules, '+stamp,s,1)
s=re.sub(r'const SCHED_STAMP = "[^"]+"','const SCHED_STAMP = "'+stamp+'"',s)
open('../site/schedule.js','w').write(s); print('changed',changed)
