# Power BI Report

This folder contains the original Power BI dashboard: **`FINAL PROJECT.pbix`** (2.67 MB).

## Included Report Pages (1280×720)
1. **Global Data Analysis** — 5 KPI cards, 7 slicers (`Continent`, `City`, `Price Range`, `Rating Color`, `Has Online Delivery`, `Has Table Booking`), and a world map.
2. **Restaurant data Analysis** — 4 KPI cards, 5 slicers, and a detailed restaurant table filtered by country and city.
3. **Cuisines data Analysis** — 4 KPI cards, 5 slicers, a cuisines table, and Highest/Lowest Average Cost bar charts.

## Recommended Refresh (Optional)
The original `.pbix` loads from the 8 separate Excel workbooks now archived in [`../data/raw/`](../data/raw/).  
To benefit from the cleaned data (encoding fixes, split `Restaurant Name` / `Address`, `Cost_USD`, valid-coordinate flags, and `Is_Rated` flags), you can open `FINAL PROJECT.pbix` in Power BI Desktop and point **Data source settings** to:
- `../data/processed/zomato_clean.csv`
- `../data/processed/zomato_cuisines.csv` (for accurate exploded cuisine visuals)
