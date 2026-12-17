# Sepetİzi · Customer Repurchase Prediction

**[▶ Open live demo](https://sepetizi-4-analytics.cleanarmadillo32.chatgpt.site/)** · Try the Turkish dashboard with sample data in your browser. No download required.

[🇹🇷 Türkçe](README.tr.md) · [All 16 benchmark runs](benchmark.csv) · [Risk validation](risk_validation.csv) · [Survival estimates](survival.csv)

**Which customers might return in 60 days, and would a discount pay for itself?** Sepetİzi is a retail decision-support project combining Python, SQLite and an offline browser dashboard. It connects customer segmentation, probability forecasts and the cost of discounting purchases that would have happened anyway.

![Sepetİzi dashboard with demo data](dashboard.png)

## Try the dashboard

Download the repository as a ZIP and extract it. Open **SepetIzi.html** for the current Turkish dashboard or **SepetIzi-EN.html** for the earlier English core demo. The new calendar, campaign learning and two-model browser comparison are in the Turkish version. The browser starts with synthetic data. Select **Gerçek UCI verisini incele** to switch to historical sales. Use pseudonymous customer IDs. Local preview records disappear on reload.

## What the test showed

Train on 1,519 customers and evaluate 1,846 active customers against purchases from 10 October to 8 December 2011. The same customer can appear at different dates. Each prediction uses earlier behaviour only.

| Python model | ROC-AUC ↑ | Brier ↓ | Accuracy | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| Logistic-3 | 0.6682 | 0.2173 | 59.97% | 72.53% | 55.79% |
| Logistic-10 | 0.6735 | 0.2173 | 61.11% | 72.47% | 58.89% |
| Random Forest | 0.6675 | 0.2211 | 61.81% | 71.05% | 63.57% |
| XGBoost | 0.6746 | 0.2181 | 63.38% | 71.94% | 65.96% |

At a 0.50 threshold, always predicting a return yields 61.27% accuracy. XGBoost reaches 63.38%, a gain of 2.11 percentage points. It catches 65.96% of returning shoppers (recall). Of shoppers it flags, 71.94% return (precision). Accuracy counts all correct classifications. ROC-AUC measures ranking across thresholds. Brier measures mean squared probability error. The small AUC differences do not establish a reliable winner.

The Turkish browser also trains 40 boosted decision stumps on eight inputs (AUC 0.674, Brier 0.218). This JavaScript model is separate from Python XGBoost. Logistic regression remains the default for its simplicity and low probability error.

## Product comparison

| Product | Documented workflow | Where Sepetİzi fits |
|---|---|---|
| [Shopify customer reports](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/customers-reports) | RFM groups and customer segments | Explore six rule-based groups from a local file and check later returns by score band. |
| [Klaviyo predictive analytics](https://help.klaviyo.com/hc/en-us/articles/360020919731) | Predicted lifetime value and churn risk | Inspect a 60-day return forecast, edit financial assumptions and calculate break-even. |

This is a workflow comparison. No commercial platform was tested on the same dataset. Sepetİzi has no live store integration or automated outreach in this release.

## From transactions to a pilot

Mark open weekdays and exceptional closures only for complete records. A trading day without sales counts as zero. The measure counts buyers, so it cannot measure foot traffic. In the profit simulator, upload completed A/B trials for the selected segment and currency. A weighted linear regression relates discounts to the difference in conversion rates. It requires five trials, two discount levels and ten people per arm. Larger balanced groups receive more weight. The estimate is restricted to observed discounts and does not overwrite scenario inputs. This feature was checked with synthetic trials only. UCI contains no campaign assignments.

## Evidence at a glance

- **60-day return prediction** — On the final historical window, logistic regression scored 0.6682 ROC-AUC, 72.5% precision and 55.8% recall on 1,846 customers. The synthetic demo has a separate AUC of 0.5935.
- **Time to second visit** — Across 4,337 customers, Kaplan–Meier estimates 35.6% returned by day 60. Median time was 104 days. A visit is a distinct purchase day. Time starts at the first observed purchase, which may be later than true acquisition. Right censoring occurs on 8 December 2011. The estimator assumes independent censoring. Seasonality and cohort differences may affect it.
- **Campaign decisions** — Simulated uplift is hypothetical. The follow-up tool exports a randomized split. Compare equal observation periods using contribution after campaign costs. Incremental profit for A = profit A − profit B × size A / size B. Keep the original assignment and count all assigned customers. Small differences may be sampling noise.

## How the analysis fits together

```mermaid
flowchart LR
  A[Positive sales with customer ID] --> B[Distinct purchase days]
  B --> C[Historical behaviour and RFM]
  B --> D[Time to second visit]
  B --> E[60-day features]
  C --> F[Risk follow-up list]
  D --> G[Kaplan-Meier]
  E --> H[Return probability]
  H --> I[Expected spend and simplified CLV]
  F --> J[Campaign scenario]
  J --> K[Monte Carlo and break-even]
  K --> L[Randomised holdout pilot]
```

## Does the behavioural score separate customers?

All customers with observed history at each cutoff are scored using only history available then. Values below show actual purchases within the next 60 days. Score boundaries are fixed. See risk_validation.csv for denominators and Wilson 95% intervals.

| Cutoff | 0–24 | 25–49 | 50–74 | 75–100 |
|---|---:|---:|---:|---:|
| 11 Jun 2011 | 48.8% | 49.3% | 29.5% | 20.8% |
| 10 Aug 2011 | 55.7% | 51.5% | 32.0% | 16.9% |
| 9 Oct 2011 | 59.5% | 59.8% | 36.9% | 26.4% |

Scores of 50+ identify groups with fewer returns in each window. The first two bands overlap. Customers can appear across windows. This is descriptive evidence from one retailer and does not establish campaign responsiveness.

## Reproduce the current analysis

Use a virtual environment, install the dependencies, and create the data directory and place the extracted UCI workbook at data/Online Retail.xlsx. From the project directory run the following commands. Close the plot after cleaning.

```sh
python -m pip install -r requirements.txt
python analiz.py
python benchmark.py
python spend_check.py
python validate.py
```

The original workbook and SQLite file are omitted. validate.py also produces data/daily.json with recoded IDs for the demo. The distributed HTML includes a snapshot. Rebuilding the CSV files does not rewrite it. Refunds and zero-price lines are excluded, so spend measures positive sales before refunds. Recoding identifiers does not guarantee anonymity. For your own uploads, review flagged repetitions before interpreting totals.

## Customer segments and campaign design

- RFM scores use within-store quintiles with midranks for ties. Recent purchases receive higher R scores. Frequency counts distinct shopping days and monetary value sums positive line amounts.
- The waiting threshold is 1.5 times the median of customer-level median gaps, rounded up. Fewer than five repeat shoppers triggers a 30-day fallback. Time away defines the risk bands, not a trained probability of churn.
- The six segments are mutually exclusive. Customers at or beyond the threshold are overdue, and those at twice the threshold enter the long-absent group. Among active customers, single visitors are separated first. Repeat customers with F and M scores of 4 or 5 are VIP, those with F of 4 or 5 alone are loyal, and the rest are growing regulars.
- Suggested discounts are experimental starting points. Compare incremental gross profit against a randomly selected holdout group before rolling out a campaign.

## Forecasts and scenario analysis

The Forecasts tab trains regularised logistic regression locally using days since last visit, log shopping days and log spend. For review date T, inclusive time windows are:

| Stage | Feature dates | Return label dates |
| --- | --- | --- |
| Training | T−179 to T−120 | T−119 to T−60 |
| Holdout | T−119 to T−60 | T−59 to T |
| Current estimate | T−59 to T | T+1 to T+60 (unknown) |

Each stage covers only shoppers active in its feature window. Evaluation uses the first fit. A second fit uses the latest completed cohort for current forecasts. Minimum requirements are a 180-day span, 50 shoppers and 10 examples of each class per completed cohort, plus current activity. Complete reporting is assumed. Review AUC, Brier score and the constant-rate baseline before use.

### Model comparison

Run `python benchmark.py` after `analiz.py` to reproduce [all 16 results](benchmark.csv). The comparison uses the same 60-day observation and 60-day outcome windows as the browser. UCI evaluation periods end on 10 August, 9 October and 8 December 2011. Synthetic data is generated separately with seed 31. All models see the same customers within each window. The evaluation concerns the current 60-day model.

| Model | UCI Aug AUC | UCI Oct AUC | UCI Dec AUC | Dec Brier | Demo AUC |
|---|---:|---:|---:|---:|---:|
| Logistic regression, 3 inputs | 0.7032 | 0.6794 | 0.6682 | 0.2173 | 0.5935 |
| Logistic regression, 10 inputs | 0.7003 | 0.6816 | 0.6735 | 0.2173 | 0.5724 |
| Random Forest | 0.6933 | 0.6741 | 0.6675 | 0.2211 | 0.5583 |
| XGBoost | 0.6917 | 0.6777 | 0.6746 | 0.2181 | 0.5164 |

The extended feature set adds 30-day frequency, recent spend share, average daily basket, days since first purchase and mean, maximum and standard deviation of purchase gaps. Tree models use all ten inputs. The three-input model had the highest mean AUC across the first two periods. XGBoost ranked first in December, but its Brier error was slightly higher. No consistent gain justified replacing the browser model. The December period has been examined in earlier work and should not be treated as an independent external validation. Python Random Forest and XGBoost are offline experiments.

### Risk score and campaign rules

For a customer with n distinct shopping days, define w = min(1, max(0, (n − 2) / 5)). The individual waiting threshold is the larger of one day and (1 − w) × store threshold + w × 1.5 × personal median purchase gap. With a single visit, w is zero. Given days away D and the individual threshold T, the score is round(100 × D / (D + T)). For example, 90 days away at a 30-day threshold scores 75. Scores of 50 and above are flagged on the overview. This heuristic prioritises follow-up. It is not a probability.

The overview uses the individual score. The customer segments use store-wide timing bands, so counts may differ. Suggested actions and initial discount levels are rule-based. Their effects require a controlled experiment.

### Simplified customer lifetime value (CLV)

The 6, 12 and 24 month options represent 3, 6 or 12 periods of 60 days. Let p be predicted 60-day return probability, S estimated spend conditional on returning, m gross margin, r assumed retention per period, i annual discount rate and CAC customer acquisition cost. All rates are fractions.

The app estimates S as (d × H + 3 × B) / (d + 3). H is the customer's total spend over the last 60 days, d counts distinct shopping days in that window and B is historical mean 60-day spend among returners. The weight of 3 is a heuristic to reduce sensitivity to sparse history. Expected spend equals p × S. Return labels reflect store-relative thirds using midranks, with ties grouped at four decimal places. Mixed order rotates groups in descending value order within each group. The 70% KPI is an absolute threshold. CSV probabilities remain model estimates.

Run python spend_check.py after preparing the retail database. In three historical UCI windows ending in August, October and December 2011, mean absolute errors for 60-day spend changed from £646 to £514, £767 to £623 and £843 to £655 respectively compared with p × B. This comparison does not validate long-term CLV or imply a change in return classification performance. Results may differ across stores.

    value = p × S × m × sum(r^(k−1) / (1+i)^(60k/365), k=1..periods) − CAC

This finite-horizon approximation assumes constant spending and retention. Attrition is implicit in r. Set CAC to zero for forward-looking estimates on existing customers. Acquisition cost is deducted once. The output is a scenario estimate, not realised profit.

### Monte Carlo simulation and campaign profitability analysis

The simulator runs 5,000 seeded trials. Default lift assumptions of 0, 5 and 12 percentage points are illustrative minimum, most likely and maximum values. The middle value follows the overview input. Observed transactions do not identify causal campaign lift. Each trial draws a triangular lift and separates baseline buyers from incremental buyers. Large counts use a normal approximation.

    extra contribution = extra buyers × basket × (margin − discount)
                         − baseline buyers × basket × discount
                         − audience size × message cost − fixed cost

Loss probability is the fraction of negative trials. The overview assumes a single lift and omits campaign costs, so the two screens can differ. Test with a randomised holdout before scaling.


## Data attribution

[Daqing Chen, Online Retail, UCI Machine Learning Repository](https://doi.org/10.24432/C5BW33) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cleaned, recoded and aggregated by customer and day. The browser includes the SheetJS spreadsheet reader.
