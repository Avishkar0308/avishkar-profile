# Customer Churn & Retention Analytics

Power BI-style interactive dashboard: **retention rate, churn prediction and
customer lifetime value** for 7,043 telecom customers.
Live: https://avishkar0308.github.io/avishkar-profile/churn-dashboard/

## Data source
IBM Telco Customer Churn sample dataset (7,043 customers × 21 fields;
also on Kaggle as "Telco Customer Churn" by blastchar).
CSV: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
Raw data is not committed; `analysis.py` downloads and reproduces everything.

## Cleaning (Python / pandas)
- `TotalCharges` blank strings (11 customers, tenure = 0, not yet billed)
  coerced to numeric and set to 0.
- No duplicate customer IDs. Churn label mapped Yes → 1.
- Derived bands: tenure (0-6, 7-12, 13-24, 25-48, 49+ months) and
  monthly-charge bands.

## Measure definitions (DAX-style)
- **Retention rate** = customers who did not churn ÷ all customers.
  Overall **73.5%** (churn 26.5%, 1,869 of 7,043).
- **Revenue at risk** = sum of monthly charges for customers with predicted
  churn risk ≥ 50% (**$126,008/month**, 1,562 customers).
- **CLV (predicted)** = monthly charges × expected remaining months.
  Expected months derive from the contract × tenure-band segment's monthly
  churn hazard `h = 1 − survival^(1/avg tenure)`, capped at 60 months.
  Average CLV **$2,871**; by contract: month-to-month $2,148, one-year
  $3,882, two-year $3,646. This is a transparent estimate, not observed
  revenue; historical value is TotalCharges.

## Churn prediction model
Logistic regression vs gradient boosting (HistGradientBoosting), 80/20
stratified split, one-hot encoding + standard scaling pipeline,
scikit-learn. Held-out test results:

| Model | Accuracy | Precision | Recall | ROC-AUC |
|---|---|---|---|---|
| Logistic regression | 80.6% | 65.7% | 55.9% | **0.842** |
| Gradient boosting | 79.1% | 62.5% | 52.9% | 0.833 |

Dashboard risk scores are the logistic model's predicted churn probability.
Top drivers: tenure (−), two-year contract (−), fiber optic (+),
month-to-month contract (+), electronic-check payment (+).

## Key findings
- Month-to-month churn 42.7% vs two-year 2.8% — contract is the #1 lever.
- 52.9% churn in the first 6 months; 9.5% after 4 years.
- Electronic check 45.3% churn vs ~15–17% for automatic payments.
- Fiber optic 41.9% churn, but tech support (15.2% vs 41.6%) and online
  security (14.6% vs 41.8%) roughly halve churn.
- Monthly revenue $456,117; churned customers took $139,131/month with them.

## Files
- `index.html` — dashboard (Chart.js, cross-filtering slicers)
- `data.json` — compact per-customer records + summary (generated)
- `analysis.py` — download → clean → CLV → model → export

Run: `pip install pandas scikit-learn && python analysis.py`

## Interactive redesign
Story-led layout (who leaves → why → worth → Monday morning) with Unsplash
imagery, four data-backed personas (tap to filter), chip slicers with counts,
clickable cross-filtering charts, animated KPIs with plain-language explainers,
a what-if retention simulator (contract conversion / auto-pay / support bundle,
using observed segment churn gaps — overlapping segments, so totals are
upper-bound estimates), a CLV calculator with percentile vs all customers,
a risk gauge, and an expandable save list with per-customer risk reasons and
suggested save actions. Persona names and Jio/Airtel framing are illustrative;
all statistics are computed from the IBM Telco data.
