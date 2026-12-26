import sys; sys.path.insert(0,'.')
from evalm import *
f=sys.argv[1]
D=pd.read_parquet(f); D['v1']=v1_margin(D) if 'v1' not in D else D.v1
D=walk(D)
D.to_parquet(f.replace('feat_','eval_'))
for ss in [[2022,2023],[2024,2025,2026]]:
    s=summarize(D,ss); print(ss); 
    for k,v in s.items(): print('  ',k,{a:round(b,4) if isinstance(b,float) else b for a,b in v.items()})
