"""Zomato Global Restaurant Analytics — Interactive Streamlit Dashboard."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent
DATA_PATH = REPO_ROOT / "data" / "processed" / "zomato_clean.csv"
CUISINES_PATH = REPO_ROOT / "data" / "processed" / "zomato_cuisines.csv"
SUMMARY_PATH = REPO_ROOT / "data" / "processed" / "data_summary.json"

ZOMATO_RED = "#E23744"
RATING_ORDER = ["Excellent", "Very Good", "Good", "Average", "Poor", "Not rated"]
RATING_COLOR_MAP = {
    "Excellent": "#1B7A43",
    "Very Good": "#4CAF50",
    "Good": "#8BC34A",
    "Average": "#F59E0B",
    "Poor": "#EF4444",
    "Not rated": "#9CA3AF",
}
PRICE_ORDER = [
    "Budget ($)",
    "Moderate ($$)",
    "Upscale ($$$)",
    "Fine Dining ($$$$)",
]

st.set_page_config(
    page_title="Zomato Global Analytics",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle custom styling for Zomato aesthetic
st.markdown(
    f"""
    <style>
      .hero-bar {{
        background: linear-gradient(90deg, {ZOMATO_RED} 0%, #B71C1C 100%);
        color: #FFFFFF;
        padding: 1.25rem 1.6rem;
        border-radius: 12px;
        margin-bottom: 1.1rem;
      }}
      .hero-bar h1 {{
        margin: 0;
        font-size: 1.9rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #FFFFFF;
      }}
      .hero-bar p {{
        margin: 0.3rem 0 0 0;
        font-size: 0.98rem;
        color: rgba(255, 255, 255, 0.92);
      }}
      div[data-testid="stMetric"] {{
        background: #F7F7F8;
        border: 1px solid #ECECEF;
        border-left: 4px solid {ZOMATO_RED};
        border-radius: 10px;
        padding: 0.75rem 0.95rem;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data Loading (Cached)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading processed Zomato dataset...")
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if not DATA_PATH.exists():
        st.error(
            "Processed dataset not found at `data/processed/zomato_clean.csv`. "
            "Run `python scripts/clean_data.py` first."
        )
        st.stop()
    df = pd.read_csv(DATA_PATH)
    cuisines = pd.read_csv(CUISINES_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    return df, cuisines, summary


df_raw, cuisines_raw, summary = load_data()


# ---------------------------------------------------------------------------
# Sidebar Filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"<h2 style='color:{ZOMATO_RED}; margin-bottom:0.2rem;'>🍽️ Filters</h2>", unsafe_allow_html=True)
    st.caption("Slice the dataset across geography, price, service & rating.")

    scope = st.radio(
        "Market Scope",
        options=["All Markets", "India (90.6%)", "Rest of World (9.4%)"],
        index=0,
        help="India accounts for 90.6% of all records. Switch to Rest of World to explore international markets clearly.",
    )

    scoped_df = df_raw.copy()
    if scope.startswith("India"):
        scoped_df = scoped_df[scoped_df["Is_India"]]
    elif scope.startswith("Rest of World"):
        scoped_df = scoped_df[~scoped_df["Is_India"]]

    continents = sorted(scoped_df["Continent"].dropna().unique())
    sel_continents = st.multiselect("Continent", options=continents, default=[])
    if sel_continents:
        scoped_df = scoped_df[scoped_df["Continent"].isin(sel_continents)]

    countries = sorted(scoped_df["Country"].dropna().unique())
    sel_countries = st.multiselect("Country", options=countries, default=[])
    if sel_countries:
        scoped_df = scoped_df[scoped_df["Country"].isin(sel_countries)]

    cities = sorted(scoped_df["City"].dropna().unique())
    sel_cities = st.multiselect("City", options=cities, default=[])
    if sel_cities:
        scoped_df = scoped_df[scoped_df["City"].isin(sel_cities)]

    sel_prices = st.multiselect(
        "Price Tier",
        options=PRICE_ORDER,
        default=[],
    )
    if sel_prices:
        scoped_df = scoped_df[scoped_df["Price_Tier"].isin(sel_prices)]

    sel_ratings = st.multiselect(
        "Rating Category",
        options=RATING_ORDER,
        default=[],
    )
    if sel_ratings:
        scoped_df = scoped_df[scoped_df["Rating text"].isin(sel_ratings)]

    col_d, col_b = st.columns(2)
    with col_d:
        delivery_filter = st.selectbox("Online Delivery", ["All", "Yes", "No"])
    with col_b:
        booking_filter = st.selectbox("Table Booking", ["All", "Yes", "No"])

    if delivery_filter != "All":
        scoped_df = scoped_df[scoped_df["Has Online delivery"] == delivery_filter]
    if booking_filter != "All":
        scoped_df = scoped_df[scoped_df["Has Table booking"] == booking_filter]

    st.divider()
    st.markdown("**Data Quality Controls**")
    exclude_unrated = st.checkbox(
        "Exclude 'Not rated' from avg rating",
        value=True,
        help="2,148 restaurants (22.5%) have 0.0 / 'Not rated'.",
    )
    exclude_zero_cost = st.checkbox(
        "Exclude $0 / missing cost in cost charts",
        value=True,
        help="18 restaurants list 0 as Average Cost for two.",
    )

    st.divider()
    st.caption(
        f"Source: Zomato Global Dataset ({summary['total_restaurants']:,} restaurants, "
        f"{summary['total_countries']} countries, {summary['total_cities']} cities). "
        "Costs normalized to approximate USD."
    )

filtered = scoped_df
filtered_cuisines = cuisines_raw[cuisines_raw["Restaurant ID"].isin(filtered["Restaurant ID"])]

# ---------------------------------------------------------------------------
# Hero Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-bar">
      <h1>Zomato Global Restaurant Analytics</h1>
      <p>Interactive exploration of 9,551 restaurants across 15 countries — with USD-normalized pricing, exploded cuisine analytics, and India vs. Global slicing.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No restaurants match your current filters. Adjust or clear a filter in the sidebar.")
    st.stop()

# ---------------------------------------------------------------------------
# Top KPI Row
# ---------------------------------------------------------------------------
rated_subset = filtered[filtered["Is_Rated"]] if exclude_unrated else filtered
cost_subset = filtered[filtered["Has_Valid_Cost"]] if exclude_zero_cost else filtered

avg_rating = rated_subset["Aggregate rating"].mean() if not rated_subset.empty else float("nan")
median_cost_usd = cost_subset["Cost_USD"].median() if not cost_subset.empty else float("nan")
online_pct = (filtered["Has Online delivery"] == "Yes").mean() * 100
booking_pct = (filtered["Has Table booking"] == "Yes").mean() * 100
share_pct = len(filtered) / len(df_raw) * 100

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Restaurants", f"{len(filtered):,}", f"{share_pct:.1f}% of dataset")
k2.metric("Geography", f"{filtered['Country'].nunique()} countries", f"{filtered['City'].nunique()} cities")
k3.metric(
    "Avg Rating" + (" (rated)" if exclude_unrated else " (all)"),
    f"{avg_rating:.2f} / 5" if pd.notna(avg_rating) else "N/A",
    f"{len(rated_subset):,} restaurants",
)
k4.metric(
    "Median Cost for Two",
    f"${median_cost_usd:,.2f}" if pd.notna(median_cost_usd) else "N/A",
    "Approx. USD",
)
k5.metric("Online Delivery", f"{online_pct:.1f}%", f"{booking_pct:.1f}% table booking")

# ---------------------------------------------------------------------------
# Main Tabs
# ---------------------------------------------------------------------------
tab_overview, tab_cuisines, tab_cost, tab_insights, tab_explorer = st.tabs(
    [
        "🌍 Global Overview",
        "🍽️ Cuisines Analysis",
        "💰 Cost & Ratings",
        "💡 Key Insights",
        "🔎 Restaurant Explorer",
    ]
)

# ── Tab 1: Global Overview ──────────────────────────────────────────────────
with tab_overview:
    geo_df = filtered[filtered["Has_Valid_Coords"]].copy()
    dropped_coords = len(filtered) - len(geo_df)

    st.subheader("Restaurant Locations & Ratings")
    if dropped_coords > 0:
        st.caption(
            f"Showing {len(geo_df):,} restaurants with valid coordinates "
            f"({dropped_coords:,} excluded with missing or 0,0 coordinates)."
        )
    else:
        st.caption(f"Showing all {len(geo_df):,} restaurants with valid coordinates.")

    if not geo_df.empty:
        fig_map = px.scatter_geo(
            geo_df,
            lat="Latitude",
            lon="Longitude",
            color="Rating text",
            color_discrete_map=RATING_COLOR_MAP,
            category_orders={"Rating text": RATING_ORDER},
            hover_name="Restaurant Name",
            hover_data={
                "City": True,
                "Country": True,
                "Cuisines": True,
                "Aggregate rating": True,
                "Votes": True,
                "Cost_USD": ":$.2f",
                "Latitude": False,
                "Longitude": False,
            },
            projection="natural earth",
            height=430,
        )
        fig_map.update_traces(marker=dict(size=6, opacity=0.72))
        fig_map.update_layout(
            margin=dict(l=0, r=0, t=10, b=0),
            legend_title_text="Rating Slab",
            geo=dict(
                showland=True,
                landcolor="#F3F4F6",
                showocean=True,
                oceancolor="#EBF3F9",
                showcountries=True,
                countrycolor="#D1D5DB",
                fitbounds="locations" if len(filtered["Country"].unique()) <= 3 else False,
            ),
        )
        st.plotly_chart(fig_map, width="stretch")
    else:
        st.info("No restaurants with valid coordinates in the current selection.")

    col_left, col_right = st.columns(2)
    group_col = "City" if filtered["Country"].nunique() == 1 else "Country"

    with col_left:
        st.subheader(f"Top {group_col}s by Restaurant Count")
        count_df = (
            filtered.groupby(group_col, as_index=False)
            .size()
            .rename(columns={"size": "Restaurants"})
            .sort_values("Restaurants", ascending=False)
            .head(12)
        )
        fig_cnt = px.bar(
            count_df.sort_values("Restaurants", ascending=True),
            x="Restaurants",
            y=group_col,
            orientation="h",
            text="Restaurants",
            color_discrete_sequence=[ZOMATO_RED],
            height=380,
        )
        fig_cnt.update_layout(margin=dict(l=0, r=10, t=10, b=0), yaxis_title="")
        fig_cnt.update_traces(textposition="outside")
        st.plotly_chart(fig_cnt, width="stretch")

    with col_right:
        st.subheader(f"Avg Rating by {group_col} (min 5 rated)")
        r_base = filtered[filtered["Is_Rated"]] if exclude_unrated else filtered
        rating_geo = (
            r_base.groupby(group_col, as_index=False)
            .agg(
                Avg_Rating=("Aggregate rating", "mean"),
                Count=("Restaurant ID", "count"),
                Median_Cost_USD=("Cost_USD", "median"),
            )
        )
        rating_geo = rating_geo[rating_geo["Count"] >= 5].sort_values(
            "Avg_Rating", ascending=False
        ).head(12)

        if not rating_geo.empty:
            fig_rat = px.bar(
                rating_geo.sort_values("Avg_Rating", ascending=True),
                x="Avg_Rating",
                y=group_col,
                orientation="h",
                text=rating_geo.sort_values("Avg_Rating", ascending=True)["Avg_Rating"].map(
                    lambda v: f"{v:.2f}"
                ),
                hover_data={"Count": True, "Median_Cost_USD": ":$.2f"},
                color="Avg_Rating",
                color_continuous_scale=["#FDE68A", "#8BC34A", "#1B7A43"],
                height=380,
            )
            fig_rat.update_layout(
                margin=dict(l=0, r=10, t=10, b=0),
                yaxis_title="",
                xaxis_range=[0, 5],
                coloraxis_showscale=False,
            )
            fig_rat.update_traces(textposition="outside")
            st.plotly_chart(fig_rat, width="stretch")
        else:
            st.info(f"Not enough rated restaurants per {group_col.lower()} (min 5) in this filter.")

# ── Tab 2: Cuisines Analysis ────────────────────────────────────────────────
with tab_cuisines:
    st.subheader("Exploded Cuisine Analytics")
    st.caption(
        "Each restaurant's comma-separated cuisine list is split into individual tags so "
        "popular cuisines (like North Indian, Chinese, and Fast Food) are counted accurately."
    )

    c_clean = filtered_cuisines[filtered_cuisines["Cuisine"] != "Unknown"].copy()
    if c_clean.empty:
        st.info("No cuisine data available for the selected filters.")
    else:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("#### Top 15 Most Common Cuisines")
            top_cuis = (
                c_clean.groupby("Cuisine", as_index=False)
                .agg(Restaurants=("Restaurant ID", "nunique"))
                .sort_values("Restaurants", ascending=False)
                .head(15)
            )
            fig_top_c = px.bar(
                top_cuis.sort_values("Restaurants", ascending=True),
                x="Restaurants",
                y="Cuisine",
                orientation="h",
                text="Restaurants",
                color_discrete_sequence=[ZOMATO_RED],
                height=440,
            )
            fig_top_c.update_layout(margin=dict(l=0, r=10, t=10, b=0), yaxis_title="")
            fig_top_c.update_traces(textposition="outside")
            st.plotly_chart(fig_top_c, width="stretch")

        with col_c2:
            st.markdown("#### Quality vs. Cost (Top 25 Cuisines)")
            c_r_base = c_clean[c_clean["Is_Rated"]] if exclude_unrated else c_clean
            if exclude_zero_cost:
                c_r_base = c_r_base[c_r_base["Has_Valid_Cost"]]
            c_stats = (
                c_r_base.groupby("Cuisine", as_index=False)
                .agg(
                    Restaurants=("Restaurant ID", "nunique"),
                    Avg_Rating=("Aggregate rating", "mean"),
                    Median_Cost_USD=("Cost_USD", "median"),
                    Total_Votes=("Votes", "sum"),
                )
                .sort_values("Restaurants", ascending=False)
                .head(25)
            )
            fig_bub = px.scatter(
                c_stats,
                x="Median_Cost_USD",
                y="Avg_Rating",
                size="Restaurants",
                color="Avg_Rating",
                hover_name="Cuisine",
                hover_data={"Total_Votes": ":,", "Median_Cost_USD": ":$.2f", "Avg_Rating": ":.2f"},
                color_continuous_scale=["#EF4444", "#F59E0B", "#1B7A43"],
                height=440,
                labels={
                    "Median_Cost_USD": "Median Cost for Two (USD)",
                    "Avg_Rating": "Average Rating",
                },
            )
            fig_bub.update_layout(margin=dict(l=0, r=10, t=10, b=0), coloraxis_showscale=False)
            st.plotly_chart(fig_bub, width="stretch")

        st.divider()
        st.markdown("#### Explore Restaurants by Cuisine")
        all_cuis_options = sorted(c_clean["Cuisine"].unique())
        chosen_cuisine = st.selectbox("Pick a cuisine to inspect", options=all_cuis_options, index=0)
        cuisine_matches = filtered[
            filtered["Restaurant ID"].isin(
                c_clean.loc[c_clean["Cuisine"] == chosen_cuisine, "Restaurant ID"]
            )
        ].sort_values(["Aggregate rating", "Votes"], ascending=[False, False])

        st.dataframe(
            cuisine_matches[
                [
                    "Restaurant Name",
                    "City",
                    "Country",
                    "Cuisines",
                    "Aggregate rating",
                    "Votes",
                    "Cost_USD",
                    "Has Online delivery",
                    "Has Table booking",
                ]
            ].head(50),
            width="stretch",
            hide_index=True,
            column_config={
                "Cost_USD": st.column_config.NumberColumn("Cost for Two (USD)", format="$%.2f"),
                "Aggregate rating": st.column_config.NumberColumn("Rating", format="%.1f"),
            },
        )

# ── Tab 3: Cost & Ratings ───────────────────────────────────────────────────
with tab_cost:
    st.subheader("USD-Normalized Cost & Rating Distributions")
    st.caption(
        "Unlike raw local-currency charts, all costs here are converted to approximate USD "
        "so comparisons across countries are meaningful."
    )

    c_base = filtered[filtered["Has_Valid_Cost"]].copy() if exclude_zero_cost else filtered.copy()

    col_hi, col_lo = st.columns(2)
    with col_hi:
        st.markdown("#### Top 10 Highest Cost for Two (USD)")
        hi_df = c_base.sort_values("Cost_USD", ascending=False).head(10)
        fig_hi = px.bar(
            hi_df.sort_values("Cost_USD", ascending=True),
            x="Cost_USD",
            y="Restaurant Name",
            orientation="h",
            color="Country",
            hover_data={
                "City": True,
                "Average Cost for two": ":,.0f",
                "Currency": True,
                "Aggregate rating": True,
            },
            labels={"Cost_USD": "Cost for Two (USD)"},
            height=380,
        )
        fig_hi.update_layout(margin=dict(l=0, r=10, t=10, b=0), yaxis_title="")
        st.plotly_chart(fig_hi, width="stretch")

    with col_lo:
        st.markdown("#### Top 10 Lowest Cost for Two (USD)")
        lo_df = c_base.sort_values(["Cost_USD", "Aggregate rating"], ascending=[True, False]).head(10)
        fig_lo = px.bar(
            lo_df.sort_values("Cost_USD", ascending=False),
            x="Cost_USD",
            y="Restaurant Name",
            orientation="h",
            color="Country",
            hover_data={
                "City": True,
                "Average Cost for two": ":,.0f",
                "Currency": True,
                "Aggregate rating": True,
            },
            labels={"Cost_USD": "Cost for Two (USD)"},
            height=380,
        )
        fig_lo.update_layout(margin=dict(l=0, r=10, t=10, b=0), yaxis_title="")
        st.plotly_chart(fig_lo, width="stretch")

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.markdown("#### Rating Category Breakdown")
        rat_dist = (
            filtered.groupby("Rating text", as_index=False)
            .size()
            .rename(columns={"size": "Restaurants"})
        )
        fig_rdist = px.bar(
            rat_dist,
            x="Rating text",
            y="Restaurants",
            color="Rating text",
            color_discrete_map=RATING_COLOR_MAP,
            category_orders={"Rating text": RATING_ORDER},
            text="Restaurants",
            height=360,
        )
        fig_rdist.update_layout(
            margin=dict(l=0, r=10, t=10, b=0),
            showlegend=False,
            xaxis_title="",
        )
        fig_rdist.update_traces(textposition="outside")
        st.plotly_chart(fig_rdist, width="stretch")

    with col_r2:
        st.markdown("#### Cost Distribution by Price Tier (USD)")
        # Trim extreme 99th percentile outlier for readable box plot
        q99 = c_base["Cost_USD"].quantile(0.99) if not c_base.empty else 0
        box_df = c_base[c_base["Cost_USD"] <= q99] if q99 > 0 else c_base
        fig_box = px.box(
            box_df,
            x="Price_Tier",
            y="Cost_USD",
            color="Price_Tier",
            category_orders={"Price_Tier": PRICE_ORDER},
            labels={"Cost_USD": "Cost for Two (USD)", "Price_Tier": ""},
            height=360,
        )
        fig_box.update_layout(margin=dict(l=0, r=10, t=10, b=0), showlegend=False)
        st.plotly_chart(fig_box, width="stretch")
        st.caption("Trimmed at the 99th percentile for visual clarity.")

# ── Tab 4: Key Insights ─────────────────────────────────────────────────────
with tab_insights:
    st.subheader("Data-Driven Insights (Current Filter)")
    r_for_ins = filtered[filtered["Is_Rated"]] if exclude_unrated else filtered
    c_for_ins = filtered[filtered["Has_Valid_Cost"]] if exclude_zero_cost else filtered

    col_i1, col_i2 = st.columns(2)

    with col_i1:
        st.markdown("#### Impact of Online Delivery")
        del_stats = (
            r_for_ins.groupby("Has Online delivery", as_index=False)
            .agg(
                Restaurants=("Restaurant ID", "count"),
                Avg_Rating=("Aggregate rating", "mean"),
                Median_Votes=("Votes", "median"),
                Median_Cost_USD=("Cost_USD", "median"),
            )
        )
        fig_del = px.bar(
            del_stats,
            x="Has Online delivery",
            y="Avg_Rating",
            color="Has Online delivery",
            text=del_stats["Avg_Rating"].map(lambda v: f"{v:.2f}"),
            hover_data={"Restaurants": ":,", "Median_Votes": ":,.0f", "Median_Cost_USD": ":$.2f"},
            color_discrete_map={"Yes": ZOMATO_RED, "No": "#6B7280"},
            height=320,
            labels={"Avg_Rating": "Average Rating", "Has Online delivery": "Online Delivery"},
        )
        fig_del.update_layout(margin=dict(l=0, r=10, t=10, b=0), showlegend=False, yaxis_range=[0, 5])
        fig_del.update_traces(textposition="outside")
        st.plotly_chart(fig_del, width="stretch")

    with col_i2:
        st.markdown("#### Impact of Table Booking")
        book_stats = (
            r_for_ins.groupby("Has Table booking", as_index=False)
            .agg(
                Restaurants=("Restaurant ID", "count"),
                Avg_Rating=("Aggregate rating", "mean"),
                Median_Votes=("Votes", "median"),
                Median_Cost_USD=("Cost_USD", "median"),
            )
        )
        fig_book = px.bar(
            book_stats,
            x="Has Table booking",
            y="Avg_Rating",
            color="Has Table booking",
            text=book_stats["Avg_Rating"].map(lambda v: f"{v:.2f}"),
            hover_data={"Restaurants": ":,", "Median_Votes": ":,.0f", "Median_Cost_USD": ":$.2f"},
            color_discrete_map={"Yes": "#1B7A43", "No": "#6B7280"},
            height=320,
            labels={"Avg_Rating": "Average Rating", "Has Table booking": "Table Booking"},
        )
        fig_book.update_layout(margin=dict(l=0, r=10, t=10, b=0), showlegend=False, yaxis_range=[0, 5])
        fig_book.update_traces(textposition="outside")
        st.plotly_chart(fig_book, width="stretch")

    st.markdown("#### Price Tier Performance Summary")
    tier_tbl = (
        filtered.groupby("Price_Tier", as_index=False)
        .agg(
            Restaurants=("Restaurant ID", "count"),
            Online_Delivery_Pct=("Has Online delivery", lambda s: round((s == "Yes").mean() * 100, 1)),
            Table_Booking_Pct=("Has Table booking", lambda s: round((s == "Yes").mean() * 100, 1)),
            Median_Votes=("Votes", "median"),
        )
    )
    tier_rating = (
        r_for_ins.groupby("Price_Tier", as_index=False)
        .agg(Avg_Rating=("Aggregate rating", "mean"))
    )
    tier_cost = (
        c_for_ins.groupby("Price_Tier", as_index=False)
        .agg(Median_Cost_USD=("Cost_USD", "median"))
    )
    tier_tbl = tier_tbl.merge(tier_rating, on="Price_Tier", how="left").merge(
        tier_cost, on="Price_Tier", how="left"
    )
    tier_tbl["Order"] = tier_tbl["Price_Tier"].map({k: i for i, k in enumerate(PRICE_ORDER)})
    tier_tbl = tier_tbl.sort_values("Order").drop(columns=["Order"])
    st.dataframe(
        tier_tbl,
        width="stretch",
        hide_index=True,
        column_config={
            "Price_Tier": "Price Tier",
            "Restaurants": st.column_config.NumberColumn("Restaurants", format="%d"),
            "Avg_Rating": st.column_config.NumberColumn("Avg Rating", format="%.2f"),
            "Median_Cost_USD": st.column_config.NumberColumn("Median Cost (USD)", format="$%.2f"),
            "Online_Delivery_Pct": st.column_config.NumberColumn("Online Delivery %", format="%.1f%%"),
            "Table_Booking_Pct": st.column_config.NumberColumn("Table Booking %", format="%.1f%%"),
            "Median_Votes": st.column_config.NumberColumn("Median Votes", format="%.0f"),
        },
    )

    st.markdown("#### Top-Rated Cities (min 10 rated restaurants)")
    top_cities = (
        r_for_ins.groupby(["City", "Country"], as_index=False)
        .agg(
            Rated_Restaurants=("Restaurant ID", "count"),
            Avg_Rating=("Aggregate rating", "mean"),
            Median_Cost_USD=("Cost_USD", "median"),
            Total_Votes=("Votes", "sum"),
        )
    )
    top_cities = top_cities[top_cities["Rated_Restaurants"] >= 10].sort_values(
        "Avg_Rating", ascending=False
    ).head(10)
    if not top_cities.empty:
        st.dataframe(
            top_cities,
            width="stretch",
            hide_index=True,
            column_config={
                "Avg_Rating": st.column_config.NumberColumn("Avg Rating", format="%.2f"),
                "Median_Cost_USD": st.column_config.NumberColumn("Median Cost (USD)", format="$%.2f"),
                "Total_Votes": st.column_config.NumberColumn("Total Votes", format="%d"),
            },
        )
    else:
        st.info("Select a broader scope to see cities with at least 10 rated restaurants.")

# ── Tab 5: Restaurant Explorer ──────────────────────────────────────────────
with tab_explorer:
    st.subheader("Search & Export Restaurants")
    s_col1, s_col2, s_col3 = st.columns([3, 1.5, 1])
    with s_col1:
        query = st.text_input(
            "Search by name, city, locality, or cuisine",
            placeholder="e.g. Burger, Indiranagar, Italian, Tokyo...",
        )
    with s_col2:
        sort_by = st.selectbox(
            "Sort by",
            options=["Aggregate rating", "Votes", "Cost_USD", "Cuisine_Count", "Restaurant Name"],
            index=0,
        )
    with s_col3:
        ascending = st.radio("Order", ["Desc", "Asc"], horizontal=True) == "Asc"

    explorer_df = filtered.copy()
    if query.strip():
        q = query.strip()
        mask = (
            explorer_df["Restaurant Name"].astype(str).str.contains(q, case=False, na=False)
            | explorer_df["City"].astype(str).str.contains(q, case=False, na=False)
            | explorer_df["Locality"].astype(str).str.contains(q, case=False, na=False)
            | explorer_df["Cuisines"].astype(str).str.contains(q, case=False, na=False)
        )
        explorer_df = explorer_df[mask]

    explorer_df = explorer_df.sort_values(sort_by, ascending=ascending, na_position="last")

    display_cols = [
        "Restaurant Name",
        "City",
        "Country",
        "Locality",
        "Cuisines",
        "Cuisine_Count",
        "Aggregate rating",
        "Rating text",
        "Votes",
        "Cost_USD",
        "Average Cost for two",
        "Currency",
        "Has Online delivery",
        "Has Table booking",
    ]
    st.caption(f"Showing {len(explorer_df):,} matching restaurants.")
    st.dataframe(
        explorer_df[display_cols],
        width="stretch",
        hide_index=True,
        height=480,
        column_config={
            "Cost_USD": st.column_config.NumberColumn("Cost (USD)", format="$%.2f"),
            "Average Cost for two": st.column_config.NumberColumn("Local Cost", format="%.0f"),
            "Aggregate rating": st.column_config.NumberColumn("Rating", format="%.1f"),
            "Cuisine_Count": st.column_config.NumberColumn("# Cuisines", format="%d"),
        },
    )

    csv_bytes = explorer_df[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download filtered results as CSV",
        data=csv_bytes,
        file_name="zomato_filtered.csv",
        mime="text/csv",
    )
