"""Build de-identified daily totals and validate behavioural risk on three forward windows."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
from datetime import date,timedelta
from math import ceil,floor
import sqlite3,csv,json
from statsmodels.stats.proportion import proportion_confint
root=Path(__file__).resolve().parent
end=date(2011,12,8)
with sqlite3.connect(root/'data/retail.db') as db:
    rows=db.execute("""SELECT CustomerID,date(InvoiceDate),SUM(Amount) FROM sales
        WHERE InvoiceDate<'2011-12-09' GROUP BY CustomerID,date(InvoiceDate) ORDER BY 2,1""").fetchall()
people=defaultdict(list)
ids={}
daily=[]
for k,t,v in rows:
    key=ids.setdefault(k,'U'+str(10001+len(ids)))
    d=(date.fromisoformat(t)-end).days
    people[key].append(d)
    daily.append([key,d,round(v,5)])
(root/'data/daily.json').write_text(json.dumps(daily,separators=(',',':')))
with (root/'risk_validation.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['cutoff','score','n','returns','rate','wilson_lower','wilson_upper'])
    for cut in [-180,-120,-60]:
        past={k:[d for d in days if d<=cut] for k,days in people.items() if days[0]<=cut}
        gaps={k:median([b-a for a,b in zip(ds,ds[1:])]) for k,ds in past.items() if len(ds)>1}
        base=ceil(1.5*median(gaps.values())) if len(gaps)>=5 else 30
        bands=[[] for _ in range(4)]
        for k,ds in past.items():
            w=max(0,min(1,(len(ds)-2)/5))
            wait=max(1,(1-w)*base+w*1.5*gaps.get(k,0))
            age=cut-ds[-1]
            score=floor(100*age/(age+wait)+.5)
            bands[min(3,score//25)].append(any(cut<d<=cut+60 for d in people[k]))
        for label,ys in zip(['0-24','25-49','50-74','75-100'],bands):
            n=len(ys)
            hits=sum(ys)
            out.writerow([end+timedelta(days=cut),label,n,hits,round(hits/n,5),*map(lambda x:round(x,5),proportion_confint(hits,n,method='wilson'))])
        print(cut,[(len(y),round(sum(y)/len(y)*100,1)) for y in bands])
# First observed to second distinct visit. Customers with no repeat are censored.
events=Counter()
censored=Counter()
for ds in people.values():
    if len(ds)>1:events[ds[1]-ds[0]]+=1
    else:censored[-ds[0]]+=1
n=len(people)
surv=1
with (root/'survival.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['day','at_risk','events','censored','survival'])
    for d in range(1+max(events.keys()|censored.keys())):
        surv*=1-events[d]/n
        out.writerow([d,n,events[d],censored[d],round(surv,7)])
        if d==60:print(len(people),len(daily),1-surv,n)
        n-=events[d]+censored[d]
assert n==0
