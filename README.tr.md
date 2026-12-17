# Sepetİzi · Müşterinin tekrar alışveriş yapma olasılığı

**[▶ Canlı demoyu aç](https://sepetizi-4-analytics.cleanarmadillo32.chatgpt.site/)** · Örnek mağaza verileriyle paneli tarayıcında dene. İndirme gerekmez.

[English README](README.md) · [Tüm deneyler](benchmark.csv) · [Risk testi](risk_validation.csv)

Mağaza yöneticisi hangi müşterilere ulaşmalı ve indirim maliyetini karşılayabilir mi? Sepetİzi geçmiş alışverişlerden 60 günlük dönüş olasılığı üretir. Kampanya kararında zaten satın alacak kişilere verilen indirimin maliyetini de hesaba katar.

![Örnek mağaza](dashboard.png)

## Başlarken

Depoyu ZIP olarak indirip çıkartın. Güncel Türkçe panel için SepetIzi.html dosyasını açın. SepetIzi-EN.html önceki sürümün İngilizce temel demosudur. Türkçe panelde **Gerçek UCI verisini incele** seçeneğiyle örnek mağazadan gerçek satışlara geçin. Kendi dosyanızda kimlik yerine müşteri kodu kullanın. Yerel kayıtlar sayfa yenilenince silinir.

## Veri ve test düzeni

[UCI Online Retail](https://doi.org/10.24432/C5BW33) verisinde müşteri kodu bulunan pozitif satışlar günlük toplamlara çevrilir. İadeler düşülmediği için tutarlar net gelir değildir. Python ve SQLite ile her dönemde önceki 60 günün aktif müşterileri seçilir. Hedef sonraki 60 günde en az bir kez alışveriş yapılmasıdır. Eğitim grubunda 1.519, son testte 1.846 müşteri vardır. Son test 10 Ekim – 8 Aralık 2011 dönemini kapsar.

| Model | ROC-AUC ↑ | Brier ↓ | Doğruluk | Kesinlik | Duyarlılık |
|---|---:|---:|---:|---:|---:|
| Logistic-3 | 0.6682 | 0.2173 | 59.97% | 72.53% | 55.79% |
| Logistic-10 | 0.6735 | 0.2173 | 61.11% | 72.47% | 58.89% |
| Random Forest | 0.6675 | 0.2211 | 61.81% | 71.05% | 63.57% |
| XGBoost | 0.6746 | 0.2181 | 63.38% | 71.94% | 65.96% |

Herkesin döneceğini varsaymak %61,27 doğruluk sağlar. 0,50 eşiğinde XGBoost %63,38 doğrulukla 2,11 puan fark yaratır. Dönecek dediği kişilerin %71,94’ü dönmüştür. Gerçekte dönenlerin %65,96’sını yakalamıştır. ROC-AUC müşterileri sıralama becerisini, Brier olasılık hatasını ölçer. Sonuçlar tek mağazayla sınırlıdır.

## Algoritmalar ve kararlar

- Lojistik regresyon son alışverişten geçen süreyi, alışveriş günü sayısını ve harcamayı kullanır. Genişletilmiş sürüm, Random Forest ve XGBoost yakın dönem hareketleri ve ziyaret aralıklarıyla birlikte on değişken kullanır. Basit model düşük Brier hatası nedeniyle ana model olarak kaldı.
- Tarayıcıda ayrıca 40 tek bölmeli ağaçla gradyan artırma eğitilir. ROC-AUC 0,674 ve Brier 0,218 çıktı. Python XGBoost deneyi ayrı çalışır.
- RFM müşterileri son alışveriş, sıklık ve harcamaya göre gruplar. Risk puanı 100 × geçen gün / (geçen gün + kişisel bekleme eşiği) şeklinde yuvarlanır. 9 Ekim’de 75–100 puan grubunun %26,4’ü, 0–24 grubunun %59,5’i dönmüştür. İlk iki bant her dönemde ayrışmaz.
- Kaplan–Meier ikinci alışverişe kadar geçen süreyi inceler. Basitleştirilmiş CLV, dönemsel harcama ve devam oranının sabit kaldığını varsayarak gelecekteki katkıyı bugüne indirger.
- Çalışma takviminde açık günler ve istisnai kapanışlar seçilebilir. Eksiksiz kayıtlarda satışsız açık günler sıfır sayılır.
- Monte Carlo hesabında 0, 5 ve 12 puanlık alt, en olası ve üst artış varsayımları üçgen dağılımı belirler. 5.000 tekrar sayısal dalgalanmayı azaltır. Negatif dönüş etkisi kapsam dışıdır.
- Geçmiş kampanyalarda en az beş A/B testi, iki indirim seviyesi ve kol başına en az on kişi gerekir. Ağırlıklı doğrusal regresyon indirim ile dönüş farkı arasındaki ilişkiyi tahmin eder. İşlev örnek kayıtlarla sınandı. Gerçek kampanya etkisi doğrulanmadı.

## Benzer ürünler

[Shopify](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/customers-reports) RFM grupları ve segmentler sunar. [Klaviyo](https://help.klaviyo.com/hc/en-us/articles/360020919731) müşteri değeri ve kayıp riski tahminleri sunar. Sepetİzi yerel dosyayla geçmişe dönük test, risk puanı ve kampanya başabaş hesabını birleştirir. Ticari ürünlerle aynı veri üzerinde performans testi yapılmadı. Bu sürümde otomatik mesaj gönderimi ve canlı mağaza entegrasyonu yoktur.

## Tekrar çalıştırma

Python ortamında data klasörü oluşturup UCI dosyasını data/Online Retail.xlsx olarak yerleştirin. Grafik açıldığında kapatın.

~~~sh
python -m pip install -r requirements.txt
python analiz.py
python benchmark.py
python spend_check.py
python validate.py
~~~

Veri kaynağı Daqing Chen, Online Retail, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Müşteri kodları değiştirilip günlük satışlar toplandı.
