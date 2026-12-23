# Zomato Global Restaurant Analytics Dashboard

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Streamlit-E23744?style=for-the-badge&logo=streamlit&logoColor=white)](https://zomato-analysis-2.streamlit.app/)

An interactive analytics dashboard exploring **9,551 Zomato restaurants across 15 countries, 140 cities, and 145 unique cuisines**. Designed to provide clear, comparable insights across global markets through normalized USD pricing, accurate cuisine-level aggregation, and dynamic filtering.

**🔗 Explore the Dashboard:** [https://zomato-analysis-2.streamlit.app/](https://zomato-analysis-2.streamlit.app/)

---

## Dashboard Overview

### Top-Level KPIs
Every filter change dynamically updates five headline metrics:
- **Restaurants** — total matching records and share of the global dataset
- **Geography** — number of countries and cities represented
- **Average Rating** — mean customer rating (with option to exclude `"Not rated"` entries)
- **Median Cost for Two** — cross-country comparable pricing in approximate USD
- **Service Adoption** — percentage of restaurants offering online delivery and table booking

### Interactive Filters
The sidebar allows multi-dimensional slicing across the entire dashboard:
- **Market Scope:** Switch between `All Markets`, `India (90.6%)`, and `Rest of World (9.4%)` so international markets are not overshadowed by India's share
- **Geography:** Cascading `Continent` → `Country` → `City` selectors
- **Pricing & Quality:** Filter by `Price Tier` (`Budget` to `Fine Dining`) and `Rating Category` (`Excellent` to `Not rated`)
- **Services:** Filter by `Online Delivery` and `Table Booking` availability
- **Data Quality Controls:** Toggle exclusion of unrated (`0.0`) restaurants from rating averages and `$0`/missing cost records from cost comparisons

---

## Dashboard Views

| Tab | What It Shows |
| --- | --- |
| **Global Overview** | Interactive world map plotted by rating slab (excluding missing/`0,0` coordinates), top countries/cities by restaurant count, and top-rated locations (minimum 5 rated restaurants). |
| **Cuisines Analysis** | Accurate cuisine rankings built from split/exploded cuisine tags (19,719 tags across 145 cuisines), a Quality vs. Cost bubble chart for the top 25 cuisines, and a filterable table to inspect restaurants by cuisine. |
| **Cost & Ratings** | USD-normalized highest and lowest cost rankings (with original local currency shown on hover), rating category distribution, and cost-by-price-tier box plots. |
| **Key Insights** | Dynamic breakdown of how online delivery and table booking correlate with ratings, votes, and cost, alongside a price-tier summary table and top-rated cities (minimum 10 rated restaurants). |
| **Restaurant Explorer** | Searchable, sortable table across restaurant name, city, locality, and cuisine with one-click CSV export of filtered results. |

---

## Key Findings

- **Geographic Concentration:** India accounts for **90.6%** (`8,652` restaurants) of the dataset; the remaining `899` span 14 countries including the United States (`434`), United Kingdom (`80`), South Africa (`60`), UAE (`60`), and Brazil (`60`).
- **Pricing Gap (USD-Normalized):** The median cost for two is **$5.40 in India** compared to **$25.00 across the Rest of the World** (`$6.00` globally).
- **Most Common Cuisines:** North Indian (`3,960`), Chinese (`2,733`), Fast Food (`1,986`), Mughlai (`994`), and Italian (`764`).
- **Ratings Overview:** Across the **7,403 rated restaurants**, the average rating is **3.44 / 5** (`2,148` restaurants, or `22.5%`, are `"Not rated"`).
- **Service Correlation:** Restaurants offering **table booking** (`12.1%`) average **3.59** vs. **3.41** without. Restaurants offering **online delivery** (`25.7%`) average **3.38** vs. **3.47** without.

---

## Data Preparation & Quality Notes

To ensure reliable cross-country analysis, the underlying Zomato dataset was consolidated and cleaned before powering the dashboard:
- **Unified Schema:** Merged 6 regional files, the KPI fact table, and country code mappings into a single normalized dataset.
- **Currency Normalization:** Standardized 12 local currencies into approximate **USD** (`Cost_USD`) for apples-to-apples cost comparisons.
- **Text & Encoding Fixes:** Corrected corrupted characters and naming inconsistencies (e.g., `Brasília`, `São Paulo`, `İstanbul`, `Philippines`, `Pounds(£)`, `Emirati Dirham(AED)`).
- **Field Separation & Parsing:** Split combined `Restaurant Name,Address` fields and expanded comma-separated cuisines into individual tags for accurate counting.
- **Data Quality Flags:** Identified and flagged `499` missing/`0,0` coordinate rows, `2,148` unrated rows, `18` zero/missing cost rows, and `9` missing cuisine entries so they do not distort maps or summary metrics.

---

## Power BI Companion

The original 3-page Power BI report (*Global Data Analysis*, *Restaurant data Analysis*, and *Cuisines data Analysis*) is preserved in [`powerbi/FINAL PROJECT.pbix`](powerbi/FINAL%20PROJECT.pbix).
