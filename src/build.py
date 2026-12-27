# Usage: python3 build.py <site_dir>   -> reads fundamentals.json, calendar.json, cot_raw.json, template.html (+ volitelně prices.json, seasonality.json) ; writes index.html, standalone.html + data.json
import json, sys, os
from datetime import datetime
from zoneinfo import ZoneInfo
D=sys.argv[1]; J=lambda f: json.load(open(os.path.join(D,f)))
F=J('fundamentals.json'); CAL=J('calendar.json'); raw=J('cot_raw.json')
PRG=ZoneInfo('Europe/Prague'); now=datetime.now(PRG)
M={'EURO FX':'EUR','BRITISH POUND':'GBP','JAPANESE YEN':'JPY','SWISS FRANC':'CHF','CANADIAN DOLLAR':'CAD','AUSTRALIAN DOLLAR':'AUD','NZ DOLLAR':'NZD','USD INDEX':'USD'}
cot={}
for k,c in M.items():
    rows=sorted([x for x in raw if x['market_and_exchange_names'].startswith(k)],key=lambda x:x['report_date_as_yyyy_mm_dd'])
    nets=[int(x['noncomm_positions_long_all'])-int(x['noncomm_positions_short_all']) for x in rows]
    L=rows[-1];l=int(L['noncomm_positions_long_all']);s=int(L['noncomm_positions_short_all'])
    def idx(n):
        w=nets[-n:];return round(100*(nets[-1]-min(w))/(max(w)-min(w))) if max(w)>min(w) else 50
    t=dict(date=L['report_date_as_yyyy_mm_dd'][:10],long=l,short=s,net=nets[-1],pct_long=round(100*l/(l+s),1),
      chg1=nets[-1]-nets[-2],chg4=nets[-1]-nets[-5],chg13=nets[-1]-nets[-14],idx26=idx(26),idx156=idx(156),hist=nets[-26:])
    pos=1 if t['pct_long']>=60 else -1 if t['pct_long']<=40 else 0
    mom=1 if t['idx26']>=80 else -1 if t['idx26']<=20 else 0
    t['score']=max(-2,min(2,pos+mom))
    side='net long' if t['net']>0 else 'net short'
    ext=' Extrém 3R → riziko obratu.' if t['idx156']<=10 or t['idx156']>=90 else ''
    momt='spekulanti přidávají long / kryjí shorty' if mom>0 else 'spekulanti přidávají shorty / zavírají longy' if mom<0 else 'bez výrazného momenta'
    t['interp']=f"{side} {t['net']:+,} ({t['pct_long']} % long); 26T: {momt}.{ext}".replace(',',' ')
    cot[c]=t
def lab(x,t): return 'Bullish' if x>=t else ('Bearish' if x<=-t else 'Neutral')
C={}
for k,v in F['currencies'].items():
    v=dict(v); v['cot']=cot[k]; v['cotscore']=cot[k]['score']
    v['fs']=sum(v['s'].values()); v['real']=round(v['rate']-v['cpi'],2)
    v['fbias']=lab(v['fs'],3); v['cbias']=lab(v['cotscore'],1); C[k]=v
pairs="EURUSD GBPUSD AUDUSD NZDUSD USDJPY USDCHF USDCAD EURGBP EURJPY EURCHF EURAUD EURNZD EURCAD GBPJPY GBPCHF GBPAUD GBPNZD GBPCAD AUDJPY AUDNZD AUDCHF AUDCAD NZDJPY NZDCHF NZDCAD CADJPY CADCHF CHFJPY".split()
P=[]
for p in pairs:
    b,q=p[:3],p[3:]; fd=C[b]['fs']-C[q]['fs']; cd=C[b]['cotscore']-C[q]['cotscore']
    fb=lab(fd,3); cb=lab(cd,2)
    if fb==cb and fb!='Neutral': sig='STRONG '+fb.upper()
    elif fb!='Neutral' and cb=='Neutral': sig='Fundament '+fb.lower()
    elif cb!='Neutral' and fb=='Neutral': sig='Jen COT '+cb.lower()
    elif fb!='Neutral' and cb!='Neutral': sig='Konflikt'
    else: sig='Bez biasu'
    P.append(dict(pair=p,b=b,q=q,fd=fd,cd=cd,rd=round(C[b]['rate']-C[q]['rate'],3),rrd=round(C[b]['real']-C[q]['real'],2),fb=fb,cb=cb,sig=sig,total=fd+2*cd))
# --- ceny z Tiingo (volitelné; prices.json plní prices.py) ---
def ind(bars):
    c=[b[4] for b in bars];h=[b[2] for b in bars];l=[b[3] for b in bars];n=len(c)
    if n<60: return None
    sma=lambda k,e=n:(sum(c[e-k:e])/k) if e>=k else None
    tr=[h[0]-l[0]]+[max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1])) for i in range(1,n)]
    atr=sum(tr[:14])/14
    for x in tr[14:]: atr=(atr*13+x)/14  # Wilder
    s50,s200,s50p=sma(50),sma(200),sma(50,n-10)
    slope=(s50-s50p)/atr if atr else 0  # posun SMA50 za 10 dní v násobcích ATR
    cl=c[-1]
    if cl>s50 and (s200 is None or s50>s200) and slope>0: tr_='Up'
    elif cl<s50 and (s200 is None or s50<s200) and slope<0: tr_='Down'
    else: tr_='Range'
    return dict(date=bars[-1][0],close=cl,sma50=s50,sma200=s200,slope=round(slope,2),trend=tr_,atr=atr,
      atr_pct=round(100*atr/cl,2),chg20=round(100*(cl/c[-21]-1),2) if n>21 else None)
PX={}
pp=os.path.join(D,'prices.json')
if os.path.exists(pp):
    for k,v in json.load(open(pp)).items():
        r=ind(v)
        if r: PX[k]=r
for x in P:
    r=PX.get(x['pair'])
    if r:
        pip=0.01 if x['q']=='JPY' else 0.0001; dg=3 if x['q']=='JPY' else 5
        x['px']=dict(date=r['date'],close=round(r['close'],dg),sma50=round(r['sma50'],dg),sma200=round(r['sma200'],dg) if r['sma200'] else None,
          slope=r['slope'],trend=r['trend'],atr_pips=round(r['atr']/pip),atr_pct=r['atr_pct'],chg20=r['chg20'])
# --- sezónnost z ECB (volitelná; seasonality.json plní seasonality.py) ---
sp=os.path.join(D,'seasonality.json')
SEAS=json.load(open(sp)) if os.path.exists(sp) else None
px_asof=max((r['date'] for r in PX.values()),default=None)
DN=['po','út','st','čt','pá','so','ne']
def prg(d,tm,tz):
    dt=datetime.fromisoformat(f"{d}T{tm}").replace(tzinfo=ZoneInfo(tz)).astimezone(PRG)
    return dt
meet=[]
for cb,cur,d,tm,tz,ver,note in CAL['meetings']:
    dt=prg(d,tm,tz)
    if dt.date()<now.date(): continue
    meet.append(dict(cb=cb,cur=cur,iso=dt.isoformat(),date=f"{DN[dt.weekday()]} {dt.day}. {dt.month}. {dt.year}",time=dt.strftime('%H:%M')+(' SELČ' if dt.dst() else ' SEČ'),
      approx=(cb=='BoJ'),ver=ver,note=note,days=(dt.date()-now.date()).days))
meet.sort(key=lambda x:x['iso'])
ct,ctz=CAL['cot_release_time']; cotrel=[]
for d in CAL['cot_releases']:
    dt=prg(d,ct,ctz)
    if dt>=now: cotrel.append(dict(date=f"{DN[dt.weekday()]} {dt.day}. {dt.month}.",time=dt.strftime('%H:%M'),days=(dt.date()-now.date()).days,iso=dt.isoformat()))
out=dict(C=C,P=P,meet=meet,cotrel=cotrel,asof=F['asof'],px_asof=px_asof,seas=SEAS,built_iso=now.isoformat(),built=now.strftime('%-d. %-m. %Y %H:%M')+(' SELČ' if now.dst() else ' SEČ'),changelog=F.get('changelog',[]),summary=F.get('summary',''),risks=F.get('risks',[]))
json.dump(out,open(os.path.join(D,'data.json'),'w'),ensure_ascii=False)
t=open(os.path.join(D,'template.html')).read().replace('__DATA__',json.dumps(out,ensure_ascii=False))
open(os.path.join(D,'index.html'),'w').write(t)
open(os.path.join(D,'standalone.html'),'w').write('<!doctype html>\n<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'+t.replace('<div class="wrap">','</head><body><div class="wrap">',1)+'\n</body></html>')
for x in sorted(P,key=lambda x:-abs(x['total'])):
    if x['sig'].startswith('STRONG'): print(x['pair'],x['sig'],x['fd'],x['cd'],x.get('px',{}).get('trend','–'))
print('COT',{k:v['score'] for k,v in cot.items()},cot['USD']['date'])
