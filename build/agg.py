import pandas as pd, numpy as np
MAP={'LA':'LAR','WAS':'WSH','OAK':'LV','SD':'LAC','STL':'LAR'}
cols=['game_id','season','week','season_type','posteam','defteam','home_team','away_team','play_type','epa','success','wp','qtr','half_seconds_remaining','down','qb_dropback','pass','rush','qb_scramble','passer_player_id','passer_player_name','id','name','air_yards','cpoe','xpass','pass_oe','drive','fixed_drive','fixed_drive_result','qb_kneel','qb_spike','interception','sack','yardline_100','ydstogo']
rows=[];qbs=[]
for y in range(2021,2027):
    d=pd.read_parquet(f'../data/raw/pbp_{y}.parquet',columns=cols)
    d=d[d.season_type=='REG']
    for c in ['posteam','defteam','home_team','away_team']: d[c]=d[c].replace(MAP)
    p=d[d.play_type.isin(['pass','run'])&d.epa.notna()&(d.qb_kneel!=1)&(d.qb_spike!=1)].copy()
    # garbage-time weight
    p['gw']=np.where((p.wp<0.1)|(p.wp>0.9),0.35,1.0)
    p['isp']=(p.qb_dropback==1).astype(int)
    p['early']=(p.down<=2).astype(int)
    p['rz']=(p.yardline_100<=20).astype(int)
    g=p.groupby(['game_id','season','week','posteam','defteam','home_team'])
    def agg(x):
        w=x.gw; pa=x[x.isp==1]; ru=x[x.isp==0]; ea=x[x.early==1]
        return pd.Series({
          'plays':len(x),'w':w.sum(),
          'epa':np.average(x.epa,weights=w),
          'sr':np.average(x.success,weights=w),
          'np':len(pa),'pepa':np.average(pa.epa,weights=pa.gw) if len(pa) else np.nan,
          'nr':len(ru),'repa':np.average(ru.epa,weights=ru.gw) if len(ru) else np.nan,
          'eepa':np.average(ea.epa,weights=ea.gw) if len(ea) else np.nan,
          'raw_epa':x.epa.mean(),'raw_pepa':pa.epa.mean() if len(pa) else np.nan,'raw_repa':ru.epa.mean() if len(ru) else np.nan,
          'raw_sr':x.success.mean(),'adot':pa.air_yards.mean() if len(pa) else np.nan,
          'int':pa.interception.sum(),'att':(pa.sack!=1).sum(),
          'rz_epa':x[x.rz==1].epa.mean() if x.rz.sum() else np.nan,
          'xpass_oe':x.pass_oe.mean(),
        })
    a=g.apply(agg).reset_index(); a['home']=(a.posteam==a.home_team).astype(int)
    # drives & points
    rows.append(a)
    # QB dropbacks
    q=p[(p.isp==1)&p.id.notna()].groupby(['game_id','season','week','posteam','id','name']).agg(db=('epa','size'),qepa=('epa','sum'),cp=('cpoe','mean')).reset_index()
    qbs.append(q)
    print(y,len(a))
A=pd.concat(rows); Q=pd.concat(qbs)
A.to_parquet('./teamgames.parquet'); Q.to_parquet('./qbgames.parquet')
