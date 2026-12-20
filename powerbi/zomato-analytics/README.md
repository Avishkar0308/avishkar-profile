# Zomato Bangalore Analytics — Power BI Project (.pbip)

Power BI version of the web dashboard: https://avishkar0308.github.io/avishkar-profile/zomato-dashboard/

Built from 12,140 unique Bengaluru restaurants (51,717 raw Zomato listings cleaned and de-duplicated in Python). Votes are a popularity proxy, not orders.

## Open it (Windows, free Power BI Desktop)

1. Unzip the project and keep the folder structure as-is.
2. If Power BI Desktop does not offer PBIP: **File > Options and settings > Options > Preview features** and tick **Power BI Project (.pbip) save option** (newer Desktop versions have this on by default), then restart Desktop.
3. Double-click **ZomatoAnalytics.pbip**.
4. Set the data path once: **Home > Transform data > Edit parameters** and set **DataFolder** to the full path of this project's `data` folder, ending with a backslash, e.g. `C:\Users\You\Downloads\zomato-analytics\data\`.
5. **Home > Refresh**. All visuals populate from `data/zomato_restaurants.csv`.
6. **File > Save As** to save a `.pbix`, or **Home > Publish** to publish to the Power BI Service.

## Pages

- **Overview** — KPI cards (restaurants, avg rating, median cost for two, votes, online ordering %), restaurants by area and primary cuisine, rating by listing type, slicers.
- **Ratings & Price** — premium vs budget rating cards, rating distribution, price-band share, table-booking comparison, top restaurants table.

## DAX measures

Total Restaurants, Avg Rating, Median Cost for Two, Total Votes, Online Ordering %, Table Booking %, Premium Avg Rating (cost >= Rs 1,500), Budget Avg Rating (cost <= Rs 300), Avg Cost for Two. Calculated columns: Price Band, Rating Band, Online Ordering Label, Table Booking Label.

Note: the cuisine chart uses each restaurant's primary (first-listed) cuisine, so counts sum to the restaurant total.

## Troubleshooting

- "DataFolder" / file-not-found on refresh: the parameter path is wrong or missing the trailing backslash.
- A visual shows an error after opening: click it and re-drop the measure from the Data pane — the semantic model and measures are the source of truth.
- This project was authored as text (PBIP/PBIR/TMDL) outside Power BI Desktop, so the first open may show a one-time prompt to apply/upgrade the project format. Accept it, refresh, and save.
