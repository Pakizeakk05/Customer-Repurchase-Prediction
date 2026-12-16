from benchmark import *
def spend(rows,end):
    past={};future={}
    for i,t,v in rows:
        if end-60<t<=end:past[i]=past.get(i,0)+v
        if end<t<=end+60:future[i]=future.get(i,0)+v
    return np.array(list(past.values())),np.array([future.get(i,0) for i in past])
def score(rows,ref):
    x,y=cohort(rows,ref-120)
    xt,yt=cohort(rows,ref-60)
    _,train=spend(rows,ref-120)
    past,actual=spend(rows,ref-60)
    prob=logistic(x,y,xt)
    base=train[train>0].mean()
    days=np.expm1(xt[:,1])
    blended=(days*past+3*base)/(days+3)
    return [round(np.abs(prob*v-actual).mean(),2) for v in (base,blended)]
if __name__=='__main__':
    with sqlite3.connect(root/'data/retail.db') as db:
        uci=db.execute("""SELECT CustomerID,CAST(julianday(date(InvoiceDate))-julianday('2011-12-08') AS INT),SUM(Amount)
        FROM sales WHERE InvoiceDate<'2011-12-09' GROUP BY CustomerID,date(InvoiceDate)""").fetchall()
    for label,rows,end in [('UCI Aug',uci,-120),('UCI Oct',uci,-60),('UCI Dec',uci,0),('Demo',demo(),223)]:
        print(label,score(rows,end))
