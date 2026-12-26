import re, json, numpy as np, pandas as pd
from scipy.stats import norm
from evalm import nvp
MAP={'LA':'LAR','WAS':'WSH'}
s=open('../site/index.html').read()
blk=s[s.index('const PICKS_LOG = {'):s.index('const LINES_FROZEN')]
picks=[];wk=None
for line in blk.split('\n'):
    m=re.match(r'\s*(\d+): \{',line)
    if m: wk=int(m.group(1)); continue
    m=re.match(r'\s*"(\w+)@(\w+)":\s*\["(\w+)",\s*([\d.]+),\s*(\d)\]',line)
    if m: picks.append((wk,)+m.groups())
G=pd.read_csv('../data/raw/games.csv'); G=G[(G.season==2026)&(G.game_type=='REG')].copy()
G['a']=G.away_team.replace(M:=MAP); G['h']=G.home_team.replace(MAP)
P=pd.read_parquet('../data/raw/pbp_2026.parquet',columns=['game_id','week','posteam','defteam','play_type','epa','success','interception','fumble_lost','return_touchdown','td_team','home_wp','qtr','home_team','away_team','qb_dropback','passer_player_name','passer_player_id','special_teams_play','down','yardline_100'])
for c in ['posteam','defteam','td_team','home_team','away_team']: P[c]=P[c].replace(MAP)
TG=pd.read_parquet('./teamgames.parquet'); TG=TG[TG.season==2026]
out=[]
for (w,a,h,pk,p,lv) in picks:
    g=G[(G.week==w)&(G.a==a)&(G.h==h)]
    if not len(g) or pd.isna(g.iloc[0].home_score): continue
    g=g.iloc[0]; p=float(p); lv=int(lv); opp=h if pk==a else a
    hs,as_=int(g.home_score),int(g.away_score)
    pf=hs if pk==h else as_; pa=as_ if pk==h else hs
    res='tie' if hs==as_ else ('win' if pf>pa else 'loss')
    pmh=nvp(g.home_moneyline,g.away_moneyline); pm=pmh if pk==h else 1-pmh
    exp_margin=13.2*norm.ppf(min(max(p,0.01),0.99))
    d=P[P.game_id==g.game_id]; sc=d[d.play_type.isin(['pass','run'])&d.epa.notna()]
    def epa(t): x=sc[sc.posteam==t]; return x.epa.mean() if len(x) else np.nan
    def sr(t): x=sc[sc.posteam==t]; return x.success.mean() if len(x) else np.nan
    def give(t): x=d[d.posteam==t]; return int(x.interception.fillna(0).sum()+x.fumble_lost.fillna(0).sum())
    def rtd(t):  # non-offensive TDs scored by t
        x=d[(d.td_team==t)&(d.posteam!=t)]; return int(len(x))
    def qb(t):
        x=d[(d.posteam==t)&(d.qb_dropback==1)&d.passer_player_name.notna()]
        if not len(x): return None,0
        nm=x.passer_player_name.value_counts().index[0]; pid=x[x.passer_player_name==nm].passer_player_id.iloc[0]
        prior=P[(P.week<w)&(P.passer_player_id==pid)&(P.qb_dropback==1)]
        return nm,len(prior)
    def rz(t):
        x=sc[(sc.posteam==t)&(sc.yardline_100<=20)]; drives=x.groupby(x.index//1).size() if False else None
        tds=len(d[(d.td_team==t)&(d.posteam==t)]); return len(x),tds
    pre_off=lambda t: (lambda x: np.average(x.raw_epa,weights=x.plays) if len(x) else np.nan)(TG[(TG.posteam==t)&(TG.week<w)])
    pre_def=lambda t: (lambda x: np.average(x.raw_epa,weights=x.plays) if len(x) else np.nan)(TG[(TG.defteam==t)&(TG.week<w)])
    e_pk,e_op=epa(pk),epa(opp); to_pk,to_op=give(pk),give(opp); rt_pk,rt_op=rtd(pk),rtd(opp)
    qn_pk,qd_pk=qb(pk); qn_op,qd_op=qb(opp)
    # Q4 lead blown
    q4=d[d.qtr>=4]; wp=(q4.home_wp if pk==h else 1-q4.home_wp)
    maxwp=float(wp.max()) if len(wp) else np.nan
    off_drop=e_pk-pre_off(pk); def_drop=e_op-(-pre_def(pk)) if False else e_op-pre_def(pk)  # opponent's offense vs what pk's defence usually allows
    reasons=[]; tags=[]
    if res=='loss':
        if pm<0.5: tags.append('market'); reasons.append(f"The market disagreed: the closing moneyline made {opp} the favourite ({(1-pm)*100:.0f}%), the board took {pk} at {p*100:.0f}%. When the two disagree the market has usually known something the ratings didn't.")
        if qd_pk<150 and qn_pk: tags.append('qb'); reasons.append(f"{pk} started {qn_pk}, who had only {qd_pk} dropbacks this season before this game; {pk}'s rating was built mostly on someone else's passing.")
        if qd_op<150 and qn_op and qd_op>0 and e_op>0.05: tags.append('qb_opp'); reasons.append(f"{opp} started {qn_op} ({qd_op} prior dropbacks) and he played well above what that team's rating expected.")
        if to_pk-to_op>=2: tags.append('turnovers'); reasons.append(f"Turnovers: {pk} gave it away {to_pk} times to {opp}'s {to_op}. A two-turnover gap is worth roughly 8 points and is mostly not predictable.")
        if rt_op>=1: tags.append('return_td'); reasons.append(f"{opp} scored {rt_op} non-offensive touchdown{'s' if rt_op>1 else ''} (return or defence) — points the efficiency model never sees coming.")
        if not np.isnan(e_pk) and not np.isnan(e_op):
            if e_pk>e_op+0.05: tags.append('variance'); reasons.append(f"{pk} actually outplayed {opp} snap for snap ({e_pk:+.2f} vs {e_op:+.2f} EPA per play) and still lost — the read on the teams held up; the scoreboard didn't.")
            elif e_op>e_pk+0.10:
                tags.append('outplayed'); reasons.append(f"{opp} was simply better on the day: {e_op:+.2f} EPA per play to {pk}'s {e_pk:+.2f}. That is the model's view of the matchup being wrong, not bad luck.")
                if not np.isnan(off_drop) and off_drop<-0.12: reasons.append(f"{pk}'s offence ran {off_drop:+.2f} EPA per play below its season average coming in.")
        if maxwp>=0.75: tags.append('collapse'); reasons.append(f"{pk} had a {maxwp*100:.0f}% win probability in the fourth quarter and lost it.")
        if p<0.56: tags.append('coinflip'); reasons.append(f"It was close to a coin flip to begin with ({p*100:.0f}%); a loss here is not much evidence of anything.")
        if not reasons: reasons.append(f"No single cause stands out: {pk} lost {pf}-{pa}.")
    out.append(dict(week=w,game=f"{a}@{h}",pick=pk,opp=opp,p=round(p,4),level=lv,pmkt=round(pm,4),result=res,score=f"{as_}-{hs}",
        pf=pf,pa=pa,margin=pf-pa,exp_margin=round(exp_margin,1),epa_pk=None if np.isnan(e_pk) else round(e_pk,3),epa_op=None if np.isnan(e_op) else round(e_op,3),
        to_pk=to_pk,to_op=to_op,qb_pk=qn_pk,qb_pk_prior=qd_pk,qb_op=qn_op,maxwp_q4=None if np.isnan(maxwp) else round(maxwp,3),tags=tags,reasons=reasons))
R=pd.DataFrame(out)
L=R[R.result=='loss']
summ={'n':len(R),'wins':int((R.result=='win').sum()),'losses':len(L),'ties':int((R.result=='tie').sum())}
tagc={t:int(sum(t in x for x in L.tags)) for t in ['market','qb','qb_opp','turnovers','return_td','variance','outplayed','collapse','coinflip']}
def rate(mask):
    x=R[mask&(R.result!='tie')]; return dict(n=len(x),w=int((x.result=='win').sum()))
lessons=[
 dict(k='market', title='When the board disagrees with the market, the market wins', stat=rate(R.pmkt<0.5), detail='Frozen picks against the closing favourite. The walk-forward backtest says the same over 1,000 games: the further the model is from the closing spread, the less often its side covers.', action='Kept: the Bet Center never stakes a pick that fights the market by 4+ points, and the calibrated price gives the model only the weight it has earned.'),
 dict(k='conf', title='Picks of 60%+ are much more reliable than the rest', stat=rate(R.p>=0.6), detail='Compared with the coin flips under 56%: '+(lambda d: f"{d['w']}-{d['n']-d['w']}")(rate(R.p<0.56))+'.', action='Kept: the Most confident bankroll bets only 60%+ picks.'),
 dict(k='turnovers', title='Turnovers explain more misses than anything the ratings measure', stat=dict(n=len(L),w=tagc['turnovers']), detail='Misses where the picked team lost the turnover battle by two or more. Turnovers barely carry over week to week, so they are noise to a predictive model, not something to chase.', action='Not a model change. Interceptions and fumbles are already down-weighted inside EPA.'),
 dict(k='qb', title='New or backup quarterbacks break team ratings', stat=dict(n=len(L),w=tagc['qb']+tagc['qb_opp']), detail='Misses where either side started a quarterback with under 150 dropbacks that season.', action='Changed in v2.1 (20 Dec): untested quarterbacks are priced at replacement level, and reported starter changes are entered by hand. Holdout log loss improved 0.632 to 0.626.'),
]
json.dump(dict(summary=summ,tags=tagc,lessons=lessons,games=out),open('./miss_out.json','w'),default=lambda o: int(o) if isinstance(o,(np.integer,)) else float(o))
print(summ,tagc); [print(l['title'],l['stat']) for l in lessons]
for o in out[:200]:
    if o['result']=='loss': print(o['week'],o['game'],o['pick'],o['tags'])
