# Zomato Global Restaurant Analytics

An interactive **Streamlit** analytics dashboard and reproducible data-cleaning pipeline exploring **9,551 Zomato restaurants across 15 countries, 140 cities, and 145 unique cuisines** — alongside the original **Power BI** report.

> **Live App:** Deploy in ~60 seconds on [Streamlit Community Cloud](https://share.streamlit.io) by selecting `Adarsh-Talla/Zomato-Analysis`, branch `main`, and main file `app.py`. *(Replace this line with your live URL after deploying!)*

---

## Key Insights

- **Heavy geographic skew:** **India accounts for 90.6%** of the dataset (`8,652` restaurants). The remaining `899` restaurants span 14 countries, making an **India vs. Rest of World** toggle essential for unbiased exploration.
- **Cost gap (USD-normalized):** Median cost for two is **$5.40 in India** vs. **$25.00 in the Rest of World** (`$6.00` overall), using approximate USD exchange rates for fair cross-country comparison.
- **Top 5 cuisines (exploded tags):** North Indian (`3,960`), Chinese (`2,733`), Fast Food (`1,986`), Mughlai (`994`), and Italian (`764`).
- **Ratings & services (rated restaurants only):**
  - Average rating across the `7,403` rated restaurants is **3.44 / 5** (`2,148` or `22.5%` are `"Not rated"`).
  - Restaurants with **table booking** (`12.1%`) average **3.59** vs. **3.41** without.
  - **25.7%** of restaurants offer **online delivery** (avg rating **3.38** vs. **3.47** without).

---

## Dashboard Features (`app.py`)

- **Sidebar Filters:** Market Scope (`All Markets` / `India` / `Rest of World`), Continent, Country, City, Price Tier, Rating Category, Online Delivery, Table Booking, plus data-quality toggles (exclude `"Not rated"` from averages, exclude `$0` cost rows from cost charts).
- **🌍 Global Overview:** Interactive Plotly world map (filtering out `499` missing/`0,0` coordinate rows), top countries/cities by restaurant count, and top-rated locations (min 5 rated).
- **🍽️ Cuisines Analysis:** Accurate **exploded** cuisine counts (19,719 tags across 145 cuisines), Quality vs. Cost bubble chart (top 25 cuisines), and per-cuisine restaurant explorer.
- **💰 Cost & Ratings:** USD-normalized Highest & Lowest cost charts (with original local currency in hover), rating category distribution, and cost box plots by price tier.
- **💡 Key Insights:** Dynamically computed impact of Online Delivery and Table Booking, Price Tier summary table, and top-rated cities (min 10 rated).
- **🔎 Restaurant Explorer:** Live search across name/city/locality/cuisine, multi-column sorting, and one-click CSV export.

---

## Data Cleaning Pipeline (`scripts/clean_data.py`)

The raw Excel workbooks are merged and cleaned into `data/processed/` using only Python's standard library + `pandas` (no `openpyxl` required):

| Issue in Raw Data | Fix Applied |
| --- | --- |
| 6 separate continent `.xlsx` files + `Fact Table.xlsx` + `Country-Code.xlsx` | Merged into a single normalized `zomato_clean.csv` (`9,551` rows) + `Continent` column |
| 12 mixed currencies compared raw | Converted to `Cost_USD` using approximate USD exchange rates |
| Mojibake / typos (`Brasí_lia`, `Sí£o Paulo`, `ÛÁstanbul`, `Pounds(Œ£)`, `Phillipines`) | Corrected to `Brasília`, `São Paulo`, `İstanbul`, `Pounds(£)`, `Philippines`, `Emirati Dirham(AED)` |
| Combined `Restaurant Name,Address` column | Split into separate `Restaurant Name` and `Address` columns |
| `499` rows with `0`/missing Lat/Lon | Flagged via `Has_Valid_Coords` and excluded from map visuals |
| `2,148` unrated rows (`0.0` / `"Not rated"`) | Flagged via `Is_Rated` so averages aren't artificially pulled down |
| `18` rows with `0`/missing cost | Flagged via `Has_Valid_Cost` |
| `9` rows with missing `Cuisines` & comma-separated strings | Filled with `"Unknown"`, added `Cuisine_Count`, and generated `zomato_cuisines.csv` (`19,719` exploded rows) |

> **Note on currency conversion:** `Cost_USD` uses static approximate exchange rates defined in `CURRENCY_TO_USD` inside [`scripts/clean_data.py`](scripts/clean_data.py) for fair cross-country comparisons.

---

## Repository Structure

```text
Zomato-Analysis/
├── app.py                        # Interactive Streamlit dashboard
├── requirements.txt              # Python dependencies for local & Streamlit Cloud
├── .streamlit/
│   └── config.toml               # Zomato theme (red/white/charcoal) & server config
├── scripts/
│   └── clean_data.py             # Reproducible data-cleaning pipeline
├── data/
│   ├── raw/                      # Original 8 Excel workbooks
│   └── processed/
│       ├── zomato_clean.csv      # Unified clean dataset (9,551 rows)
│       ├── zomato_cuisines.csv   # Exploded cuisines table (19,719 rows)
│       └── data_summary.json     # Dataset & quality audit summary
├── powerbi/
│   ├── FINAL PROJECT.pbix        # Original 3-page Power BI report
│   └── README.md                 # Power BI overview & refresh instructions
├── assets/                       # Screenshots / visual assets (add after deploy)
└── README.md
```

---

## Run Locally

```bash
git clone https://github.com/Adarsh-Talla/Zomato-Analysis.git
cd Zomato-Analysis
pip install -r requirements.txt

# Optional: regenerate processed CSVs from data/raw/
python scripts/clean_data.py

# Launch the interactive dashboard
streamlit run app.py
```

---

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, choose:
   - **Repository:** `Adarsh-Talla/Zomato-Analysis`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Deploy** — Streamlit automatically installs `requirements.txt` and applies `.streamlit/config.toml`.

---

## Original Power BI Report

The original Power BI report is preserved in [`powerbi/FINAL PROJECT.pbix`](powerbi/FINAL%20PROJECT.pbix) with 3 report pages (*Global Data Analysis*, *Restaurant data Analysis*, *Cuisines data Analysis*). See [`powerbi/README.md`](powerbi/README.md) for details on refreshing it with the cleaned CSVs.
