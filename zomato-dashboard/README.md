# Zomato Bangalore Analytics Dashboard

Power BI-style interactive dashboard over real Zomato restaurant listing data for Bengaluru.
Live: https://avishkar0308.github.io/avishkar-profile/zomato-dashboard/

## Data source
- Kaggle: [Zomato Bangalore Restaurants](https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants) by Himanshu Poddar
- Downloaded via Kaggle's public API (no login): `https://www.kaggle.com/api/v1/datasets/download/himanshupoddar/zomato-bangalore-restaurants`
- Raw: 51,717 listing rows × 17 columns (name, area, cuisines, rating, votes, cost for two, online ordering, table booking, restaurant type…)
- Licence: not stated on the dataset page at download time; used here for portfolio analytics with attribution. Raw CSV (574 MB with reviews) is not committed — `analysis.py` reproduces everything from the source.

## Cleaning (Python / pandas — `analysis.py`)
1. Parsed rating `"4.1/5" → 4.1`; `"NEW"`/`"-"` → missing (never zero).
2. Parsed cost for two (`"1,200" → 1200`); implausible costs (<₹50 or >₹20,000) → missing.
3. Trimmed text fields; split multi-cuisine cells into lists; primary restaurant type extracted.
4. **De-duplicated**: the same restaurant appears under several listing categories — kept one row per name + area (highest-vote listing): 51,717 → **12,140 unique restaurants, 93 areas**.
5. Exported compact `data.json` (1.2 MB) for fast cross-filtering in the browser.

## Measures (DAX-style definitions)
| Measure | Definition |
|---|---|
| Restaurants | `COUNTROWS` after slicers |
| Avg Rating | `AVERAGE(rating)` over rated restaurants only |
| Median Cost for Two | `MEDIAN(cost)` |
| Total Votes | `SUM(votes)` — popularity proxy, **not** order count |
| % Online Ordering | `DIVIDE(online restaurants, all restaurants)` |

Slicers (area, cuisine, type, price band, minimum rating, online/booking) cross-filter every KPI, chart and table — the Power BI interaction model, rebuilt on the web (Chart.js).

## Key findings
- **Whitefield leads supply** with 824 restaurants, ahead of BTM (699) and Electronic City (696) — tech corridors hold the densest food market.
- **North Indian dominates** menus (4,931 restaurants, 41%), then Chinese (3,525), South Indian (2,331); Biryani alone appears 1,685 times.
- **Premium correlates with ratings**: ₹1,500+ for two averages 4.16★ vs 3.55★ at ≤₹300 (cost–rating correlation r = 0.33). Median cost for two is ₹400.
- **Table booking is a quality signal**: only 7.8% offer it, but they average 4.12★ vs 3.58★. Online ordering sits at 52.5% of restaurants.
- Most-voted: Byg Brewski Brewing Company (Sarjapur Road) — 4.9★, 16,832 votes.

## Caveats
Restaurant/market-level snapshot (2019-era listings), not order-level delivery data; votes measure popularity, not orders or delivery time. 24% of restaurants are unrated and excluded from rating averages.
