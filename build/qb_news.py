# Reported starter changes the feeds have not caught up with. Dated and sourced;
# applied to the board's depth chart and injury list, and used by the v2 engine.
import json
NEWS = {
 "JAX": {"start":"Trevor Lawrence", "note":"Practising in full, expected back from concussion for Week 16 (NBC Sports, 23 Dec)"},
 "PIT": {"start":"Will Howard", "out":"Mason Rudolph", "note":"Named Week 16 starter; Rudolph hamstring, out multiple weeks (Steelers / ESPN, 21-22 Dec)"},
 "ATL": {"start":"Daniel Jones", "espn":"3917792", "note":"Named Week 16 starter over Andy Dalton (Falcons / AP, 22 Dec)"},
 "ARI": {"start":"Carson Beck", "out":"Kedon Slovis", "note":"Named Week 16 starter; Slovis abdominal injury (NBC Sports injury report)"},
}
P='../site/data.js'; s=open(P).read()
def grab(name):
    i=s.index('const '+name+' = ')+len('const '+name+' = '); j=s.index(';\n',i); return i,j,json.loads(s[i:j])
a,b,dep=grab('DEPTH')
for tm,n in NEWS.items():
    for u in dep[tm]:
        for pos in u[1]:
            if pos[0]!='QB': continue
            men=pos[1]
            idx=[k for k,p in enumerate(men) if p[0]==n['start']]
            if idx: p=men.pop(idx[0]); p[1]=''
            else: p=[n['start'],'',n.get('espn',''),'',0,0,0,0]
            men.insert(0,p)
            for q in men:
                if q[0]==n.get('out'): q[1]='Out'
s=s[:a]+json.dumps(dep,separators=(',',':'),ensure_ascii=False)+s[b:]
a,b,inj=grab('INJURIES')
for tm,n in NEWS.items():
    for e in inj[tm]:
        if e[0]==n['start'] and e[2]!='Active': e[2]='Active'; e[6]=n['note']
        if e[0]==n.get('out'): e[2]='Out'; e[6]=n['note']
    if n.get('out') and not any(e[0]==n['out'] for e in inj[tm]):
        inj[tm].append([n['out'],'QB','Out','2026-12-21','','',n['note']])
s=s[:a]+json.dumps(inj,separators=(',',':'),ensure_ascii=False)+s[b:]
open(P,'w').write(s); print('applied',list(NEWS))
