"""Reproduce the store dashboard comparison. Run after analiz.py."""
from pathlib import Path
import sqlite3, math
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss, precision_score, recall_score
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
root=Path(__file__).resolve().parent

def demo():
    seed=31
    def rand():
        nonlocal seed
        seed=seed*16807%2147483647
        return seed/2147483647
    data=[]
    for day in range(224):
        for _ in range([8,5,10,13,14,21,17][day%7]+int(rand()*4)):
            data.append((1000+int(rand()**1.8*720),day,150+int(rand()*1100)))
    return data

def cohort(rows,end):
    people={}
    for customer,t,value in rows:
        if end-60<t<=end+60:
            days,future=people.setdefault(customer,({},False))
            if t<=end:
                days[t]=days.get(t,0)+value
            else:
                people[customer]=(days,True)
    features=[];target=[]
    for days,future in people.values():
        if not days:continue
        dates=sorted(days)
        gaps=np.diff(dates)
        total=sum(days.values())
        recent=[v for t,v in days.items() if t>end-30]
        features.append([end-dates[-1],math.log1p(len(days)),math.log1p(total),
            math.log1p(len(recent)),sum(recent)/total,math.log1p(total/len(days)),
            end-dates[0],np.mean(gaps) if gaps.size else 0,
            max(gaps,default=0),np.std(gaps) if gaps.size else 0])
        target.append(int(future))
    return np.array(features),np.array(target)

def logistic(x,y,test):
    # Same scaling, penalty and 140 gradient steps as the offline dashboard.
    mean=x.mean(0);sd=x.std(0);sd[sd==0]=1
    z=(x-mean)/sd;w=np.zeros(x.shape[1]);b=0.
    for _ in range(140):
        e=1/(1+np.exp(-(z@w+b)))-y
        b-=.45*e.mean()
        w-=.45*(z.T@e/len(y)+.01*w)
    return 1/(1+np.exp(-((test-mean)/sd@w+b)))

def evaluate(rows,ref,label):
    x,y=cohort(rows,ref-120)
    xt,yt=cohort(rows,ref-60)
    results={'Logistic-3':logistic(x[:,:3],y,xt[:,:3]),'Logistic-10':logistic(x,y,xt)}
    for name,clf in [('Random Forest',RandomForestClassifier(n_estimators=250,min_samples_leaf=12,random_state=42,n_jobs=2)),
        ('XGBoost',XGBClassifier(n_estimators=80,max_depth=3,learning_rate=.05,subsample=.9,colsample_bytree=.9,random_state=42,n_jobs=2))]:
        results[name]=clf.fit(x,y).predict_proba(xt)[:,1]
    for name,p in results.items():
        yield [label,name,len(y),len(yt),roc_auc_score(yt,p),brier_score_loss(yt,p),precision_score(yt,p>=.5,zero_division=0),recall_score(yt,p>=.5),np.mean((p>=.5)==yt),np.mean(yt)]

if __name__=='__main__':
    with sqlite3.connect(root/'data/retail.db') as db:
        uci=db.execute("""SELECT CustomerID,CAST(julianday(date(InvoiceDate))-julianday('2011-12-08') AS INT),SUM(Amount)
        FROM sales WHERE InvoiceDate<'2011-12-09' GROUP BY CustomerID,date(InvoiceDate)""").fetchall()
    scores=[]
    for name,rows,end in [('UCI dev 1',uci,-120),('UCI dev 2',uci,-60),('UCI test',uci,0),('Synthetic',demo(),223)]:
        scores.extend(evaluate(rows,end,name))
    df=pd.DataFrame(scores,columns=['window','model','train','test','AUC','Brier','precision','recall','accuracy','prevalence'])
    print(df.round(4).to_string(index=False))
    df.to_csv(root/'benchmark.csv',index=False,float_format='%.6f')
