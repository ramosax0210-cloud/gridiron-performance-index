import pandas as pd, numpy as np, json, re
TG=pd.read_parquet('teamgames.parquet')
path='../site/sumer.js'; s=open(path).read()
m=re.search(r'const OVR = (\{.*?\});\n',s,re.S); O=json.loads(re.sub(r'([{,])(\w+):',r'\1"\2":',m.group(1)))
def tab(y):
    a=TG[TG.season==y]
    o=a.groupby('posteam').apply(lambda x:pd.Series([np.average(x.raw_epa,weights=x.plays),np.average(x.raw_sr,weights=x.plays)*100,
        np.average(x.raw_pepa.fillna(0),weights=x.np),np.average(x.raw_repa.fillna(0),weights=x.nr),
        np.average(x.adot.fillna(0),weights=x.att),x.int.sum()/x.att.sum()*100]))
    d=a.groupby('defteam').apply(lambda x:pd.Series([np.average(x.raw_epa,weights=x.plays),np.average(x.raw_sr,weights=x.plays)*100,
        np.average(x.raw_pepa.fillna(0),weights=x.np),np.average(x.raw_repa.fillna(0),weights=x.nr)]))
    return o,d
o25,d25=tab(2025); o26,d26=tab(2026)
so=pd.DataFrame({t:O[t]['o25'] for t in O}).T; sd=pd.DataFrame({t:O[t]['d25'] for t in O}).T
offo=(o25-so.values).mean(); offd=(d25-sd.values).mean()
print('offsets',offo.round(3).tolist(),offd.round(3).tolist())
for t in O:
    O[t]['o26']=[round(float(v),3 if i in(0,2,3) else 2) for i,v in enumerate(o26.loc[t]-offo)]
    O[t]['d26']=[round(float(v),3 if i in(0,2,3) else 2) for i,v in enumerate(d26.loc[t]-offd)]
txt=json.dumps(O,separators=(',',':'))
txt=re.sub(r'"(\w+)":\{',r'"\1":{',txt); txt=re.sub(r'"([do]2[56])":',r'\1:',txt)
txt=txt.replace('},"','},\n"')
s=s[:m.start(1)]+txt+s[m.end(1):]
s=s.replace('/* GPI matchup data','/* OVR 2026 columns refreshed 2026-12-16 from nflverse play-by-play through Week 14 (level-matched to SumerSports via 2025 offsets).\n   GPI matchup data',1)
open(path,'w').write(s)
