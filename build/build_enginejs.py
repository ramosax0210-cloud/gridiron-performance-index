import json, pandas as pd, datetime as dt
E=json.load(open('engine_out.json')); L=json.load(open('logged_out.json')); PM=json.load(open('pm_data.json'))
now=dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
g=pd.read_csv('../data/raw/games.csv'); g=g[(g.season==2026)&(g.game_type=='REG')]
M={'LA':'LAR','WAS':'WSH'}; LL={}
for _,r in g.iterrows():
    if pd.isna(r.spread_line): continue
    LL.setdefault(int(r.week),{})[f"{M.get(r.away_team,r.away_team)}@{M.get(r.home_team,r.home_team)}"]=[float(r.spread_line),float(r.total_line),None if pd.isna(r.home_moneyline) else int(r.home_moneyline),None if pd.isna(r.away_moneyline) else int(r.away_moneyline)]
hdr=f'''/* GPI Engine v2 output - built {now} by build/engine.py + evalm.py + export.py
   Source: nflverse play-by-play 2021-2026 (through Week 14, Mon 14 Dec) and nflverse schedules
   (consensus moneyline / spread / total with prices), read {now} - midweek numbers, NOT closing.
   Prediction-market prices (PM) are last-traded prices from Kalshi and Polymarket US via the Surf
   data API, read {PM["stamp"]}; they are not order-book asks. Everything below the scores block is
   walk-forward: each week is predicted from a model fitted only on games before it. */
'''
s=hdr+f'const ENGINE_STAMP = "{now}";\nconst MARKET_STAMP = "{now}";\nconst PBP_THROUGH = "2026 Week 14 (MNF 14 Dec)";\n'
s+='const ENGINE = '+json.dumps(E,separators=(',',':'))+';\n'
s+='const LOGGED_VS_MKT = '+json.dumps(L,separators=(',',':'),default=float)+';\n'
s+='/* Latest consensus line per 2026 game [homeSpread (home expected margin), total, homeML, awayML]. */\nconst LINES_LATEST = '+json.dumps(LL,separators=(',',':'))+';\n'
s+='/* Prediction markets: game -> [awayYesPrice, homeYesPrice(, polymarket unix time)], dollars per $1 contract. */\nconst PM = '+json.dumps(PM,separators=(',',':'))+';\n'
Q=pd.read_parquet('./qbgames.parquet'); Q=Q[Q.season==2026]
Q=Q.sort_values('db',ascending=False).drop_duplicates(['game_id','posteam']).sort_values('week')
QS={}
for _,r in Q.iterrows(): QS.setdefault(r.posteam,[]).append([int(r.week),r['name']])
s+='/* 2026 starting QB per team-game (most dropbacks), nflverse pbp: team -> [[week, "F.Last"], ...] */\nconst QBSTARTS = '+json.dumps(QS,separators=(',',':'))+';\n'
s+='/* Post-game review of every frozen pick (build/miss_review.py) */\nconst MISSES = '+open('./miss_out.json').read()+';\n'
open('../site/engine.js','w').write(s); print(len(s))
