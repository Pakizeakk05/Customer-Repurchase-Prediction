# %%
import pandas as pd
import sqlite3
from pathlib import Path

# Excel dosyası büyük olduğu için okuma biraz sürebilir.
df = pd.read_excel(Path('data') / 'Online Retail.xlsx', dtype={'InvoiceNo':str, 'StockCode':str})
print(f'{len(df):,} satır, {len(df.columns)} sütun')
df.head()

# %%
df.isna().sum()

# %%
satis = df.loc[df.CustomerID.notna() & (df.Quantity > 0) &
               (df.UnitPrice > 0) & ~df.InvoiceNo.str.startswith('C', na=False)].copy()
satis['CustomerID'] = satis.CustomerID.astype(int)
satis['Amount'] = (satis.Quantity * satis.UnitPrice).round(2)
print('Müşteri sayısı', satis.CustomerID.nunique())
print('Fatura sayısı', satis.InvoiceNo.nunique())
satis.Amount.describe()

# %%
with sqlite3.connect('data/retail.db') as db:
    satis.to_sql('sales', db, if_exists='replace', index=False)
    ozet = pd.read_sql_query(Path('customers.sql').read_text(), db)
ozet.to_csv('data/customers.csv', index=False, sep=';', decimal=',', encoding='utf-8-sig')
ozet.head()

# %%
import matplotlib.pyplot as plt
ozet.Orders.clip(upper=10).value_counts().sort_index().plot.bar(color='#16776e', rot=0)
plt.xlabel('Fatura sayısı (10 = 10 ve üzeri)')
plt.ylabel('Müşteri sayısı')
plt.title('Müşteriler kaç kez alışveriş yaptı?')
plt.show()