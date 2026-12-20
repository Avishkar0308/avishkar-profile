# Customer Churn & Retention Analytics — Power BI Project (.pbip)

Power BI version of the web dashboard: https://avishkar0308.github.io/avishkar-profile/churn-dashboard/

Built from 7,043 IBM Telco customers (cleaned in Python; churn risk scores from a logistic-regression model, ROC-AUC 0.842; CLV = monthly charges x expected remaining months from segment churn hazard, capped at 60 months).

## Open it (Windows, free Power BI Desktop)

1. Unzip the project and keep the folder structure as-is.
2. If Power BI Desktop does not offer PBIP: **File > Options and settings > Options > Preview features** and tick **Power BI Project (.pbip) save option** (newer Desktop versions have this on by default), then restart Desktop.
3. Double-click **ChurnRetention.pbip**.
4. Set the data path once: **Home > Transform data > Edit parameters** and set **DataFolder** to the full path of this project's `data` folder, ending with a backslash, e.g. `C:\Users\You\Downloads\churn-retention\data\`.
5. **Home > Refresh**. All visuals populate from `data/churn_customers.csv`.
6. **File > Save As** to save a `.pbix`, or **Home > Publish** to publish to the Power BI Service.

## Pages

- **Overview** — KPI cards (customers, retention, churn, avg CLV, revenue at risk), churn by contract / payment method / internet service, retention by tenure band, slicers.
- **Risk & CLV** — risk donut, average CLV by contract, high-risk save-list table.

## DAX measures

Total Customers, Churned Customers, Churn Rate %, Retention Rate %, Avg CLV, Total CLV, Revenue at Risk (monthly charges where predicted risk >= 50%), Avg Monthly Charges, High-Risk Customers, Avg Tenure (Months), Monthly Revenue. Calculated columns: Risk Category, Churn Label.

## Troubleshooting

- "DataFolder" / file-not-found on refresh: the parameter path is wrong or missing the trailing backslash.
- A visual shows an error after opening: click it and re-drop the measure from the Data pane — the semantic model and measures are the source of truth.
- This project was authored as text (PBIP/PBIR/TMDL) outside Power BI Desktop, so the first open may show a one-time prompt to apply/upgrade the project format. Accept it, refresh, and save.
