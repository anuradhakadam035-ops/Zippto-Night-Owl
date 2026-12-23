
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl Analysis",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Are late-night orders making or losing money?")
st.caption("Business Analysis | Launch period: 28 Sep – 22 Nov 2026")


# ---------------- LOAD DATA ----------------
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"


@st.cache_data
def load_data():

    orders = pd.read_csv(DATA_DIR / "analysis_orders.csv")
    experiment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"], errors="coerce"
    )

    orders["date"] = pd.to_datetime(
        orders["date"], errors="coerce"
    )

    orders["week"] = (
        orders["date"].dt.to_period("W").dt.start_time
    )

    orders["hour"] = pd.to_numeric(
        orders["hour"], errors="coerce"
    )

    # Add experiment group to each order
    orders = orders.merge(
        experiment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    orders["experiment_group"] = (
        orders["experiment_group"].fillna("Not assigned")
    )

    # Create hour bands
    hour_band_map = {
        0: "12 AM - 1 AM",
        1: "1 AM - 2 AM",
        2: "2 AM - 3 AM",
        3: "3 AM - 4 AM"
    }

    def get_hour_band(hour):
        if pd.isna(hour):
            return "Unknown"
        hour = int(hour)
        if hour in hour_band_map:
            return hour_band_map[hour]
        elif 4 <= hour < 12:
            return "4 AM - 12 PM"
        elif 12 <= hour < 18:
            return "12 PM - 6 PM"
        else:
            return "6 PM - 12 AM"

    orders["hour_band"] = orders["hour"].apply(get_hour_band)

    return orders, experiment


try:
    orders, experiment = load_data()

except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()


# ---------------- FILTERS ----------------
st.sidebar.header("Dashboard Filters")

cities = sorted(orders["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

periods = ["Day", "Night"]

selected_periods = st.sidebar.multiselect(
    "Select Period",
    periods,
    default=periods
)

hours = sorted(
    orders["hour"].dropna().unique().astype(int).tolist()
)

selected_hours = st.sidebar.multiselect(
    "Select Hour",
    hours,
    default=hours
)

hour_band_order = [
    "12 AM - 1 AM",
    "1 AM - 2 AM",
    "2 AM - 3 AM",
    "3 AM - 4 AM",
    "4 AM - 12 PM",
    "12 PM - 6 PM",
    "6 PM - 12 AM"
]

available_bands = [
    band for band in hour_band_order
    if band in orders["hour_band"].unique()
]

selected_hour_bands = st.sidebar.multiselect(
    "Select Hour Band",
    available_bands,
    default=available_bands
)

weeks = sorted(orders["week"].dropna().unique())

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    weeks,
    default=weeks,
    format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y")
)

experiment_groups = sorted(
    orders["experiment_group"].dropna().unique()
)

selected_experiment_groups = st.sidebar.multiselect(
    "Select Experiment Group",
    experiment_groups,
    default=experiment_groups
)


# ---------------- FILTER DATA ----------------
filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["period"].isin(selected_periods)
    & orders["hour"].isin(selected_hours)
    & orders["hour_band"].isin(selected_hour_bands)
    & orders["week"].isin(selected_weeks)
    & orders["experiment_group"].isin(selected_experiment_groups)
].copy()


if filtered.empty:
    st.warning("No orders found for the selected filters.")
    st.stop()


# ---------------- KPI CARDS ----------------
total_orders = len(filtered)

total_revenue = filtered["net_revenue"].sum()

total_contribution = filtered["contribution_margin"].sum()

cm_per_order = total_contribution / total_orders

night_data = filtered[
    filtered["period"] == "Night"
]

night_loss = night_data["contribution_margin"].sum()

st.header("Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Orders", f"{total_orders:,}")
c2.metric("Net Revenue", f"₹{total_revenue:,.0f}")
c3.metric("Total Contribution", f"₹{total_contribution:,.0f}")
c4.metric("Contribution / Order", f"₹{cm_per_order:,.2f}")

st.metric(
    "Night Contribution / Loss",
    f"₹{night_loss:,.0f}"
)


# ---------------- CITY-WISE NIGHT PROFITABILITY ----------------
st.header("City-wise Night Profitability")

night_city_data = filtered[
    filtered["period"] == "Night"
].copy()

if not night_city_data.empty:

    city_summary = (
        night_city_data.groupby("city")
        .agg(
            orders=("order_id", "count"),
            contribution=("contribution_margin", "sum")
        )
        .reset_index()
    )

    city_summary["cm_per_order"] = (
        city_summary["contribution"]
        / city_summary["orders"]
    )

    fig_city = px.bar(
        city_summary,
        x="city",
        y="cm_per_order",
        color="cm_per_order",
        title="Night Contribution per Order by City",
        labels={
            "city": "City",
            "cm_per_order": "Night Contribution per Order (₹)"
        },
        color_continuous_midpoint=0
    )

    fig_city.add_hline(
        y=0,
        line_dash="dash",
        line_color="red"
    )

    st.plotly_chart(
        fig_city,
        use_container_width=True
    )

    st.subheader("City-wise Night Details")

    city_display = city_summary.copy()

    city_display["contribution"] = (
        city_display["contribution"].map(lambda x: f"₹{x:,.2f}")
    )

    city_display["cm_per_order"] = (
        city_display["cm_per_order"].map(lambda x: f"₹{x:,.2f}")
    )

    city_display.columns = [
        "City",
        "Night Orders",
        "Total Contribution",
        "Contribution per Order"
    ]

    st.dataframe(
        city_display,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Select Night in the Period filter to view Night profitability.")


# ---------------- HOUR-WISE PERFORMANCE ----------------
st.header("Hour-wise Performance")

hour_summary = (
    filtered.groupby("hour")
    .agg(
        orders=("order_id", "count"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

hour_summary["cm_per_order"] = (
    hour_summary["contribution"]
    / hour_summary["orders"]
)

fig_hour = px.bar(
    hour_summary,
    x="hour",
    y="cm_per_order",
    title="Contribution per Order by Hour",
    labels={
        "hour": "Hour (IST)",
        "cm_per_order": "Contribution per Order (₹)"
    }
)

fig_hour.add_hline(
    y=0,
    line_dash="dash",
    line_color="red"
)

st.plotly_chart(
    fig_hour,
    use_container_width=True
)


# ---------------- DAY VS NIGHT COMPARISON ----------------
st.header("Day vs Night Comparison")

period_summary = (
    filtered.groupby("period")
    .agg(
        orders=("order_id", "count"),
        revenue=("net_revenue", "sum"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

period_summary["cm_per_order"] = (
    period_summary["contribution"]
    / period_summary["orders"]
)

st.dataframe(
    period_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# ---------------- WEEKLY CONTRIBUTION TREND ----------------
st.header("Weekly Contribution Trend")

weekly = (
    filtered.groupby(["week", "period"])
    .agg(
        contribution=("contribution_margin", "sum"),
        orders=("order_id", "count")
    )
    .reset_index()
)

weekly["cm_per_order"] = (
    weekly["contribution"]
    / weekly["orders"]
)

fig_week = px.line(
    weekly,
    x="week",
    y="cm_per_order",
    color="period",
    markers=True,
    title="Weekly Contribution per Order",
    labels={
        "week": "Week",
        "cm_per_order": "Contribution per Order (₹)",
        "period": "Period"
    }
)

fig_week.add_hline(
    y=0,
    line_dash="dash",
    line_color="red"
)

st.plotly_chart(
    fig_week,
    use_container_width=True
)


# ---------------- FREE DELIVERY EXPERIMENT ----------------
st.header("Free Delivery Experiment")

st.caption(
    "Experiment analysis includes all 42,000 assigned customers "
    "and their Night orders. Dashboard filters do not change "
    "the overall experiment comparison."
)

all_night_orders = orders[
    orders["period"] == "Night"
].copy()

customer_metrics = (
    all_night_orders.groupby("customer_id")
    .agg(
        night_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_net_revenue=("net_revenue", "sum"),
        contribution=("contribution_before_store", "sum")
    )
    .reset_index()
)

experiment_data = experiment.merge(
    customer_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

metric_columns = [
    "night_orders",
    "total_gmv",
    "total_net_revenue",
    "contribution"
]

experiment_data[metric_columns] = (
    experiment_data[metric_columns].fillna(0)
)

experiment_summary = (
    experiment_data.groupby("experiment_group")
    .agg(
        assigned_customers=("customer_id", "nunique"),
        converted_customers=(
            "night_orders",
            lambda x: (x > 0).sum()
        ),
        night_orders=("night_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        net_revenue=("total_net_revenue", "sum"),
        contribution=("contribution", "sum")
    )
    .reset_index()
)

experiment_summary["conversion_rate_pct"] = (
    experiment_summary["converted_customers"]
    / experiment_summary["assigned_customers"] * 100
)

experiment_summary["orders_per_assigned_customer"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_customers"]
)

experiment_summary["aov"] = (
    experiment_summary["total_gmv"]
    / experiment_summary["night_orders"].replace(0, float("nan"))
)

experiment_summary["contribution_per_assigned_customer"] = (
    experiment_summary["contribution"]
    / experiment_summary["assigned_customers"]
)

experiment_display = experiment_summary.copy()

experiment_display["total_gmv"] = (
    experiment_display["total_gmv"].map(lambda x: f"₹{x:,.2f}")
)

experiment_display["net_revenue"] = (
    experiment_display["net_revenue"].map(lambda x: f"₹{x:,.2f}")
)

experiment_display["contribution"] = (
    experiment_display["contribution"].map(lambda x: f"₹{x:,.2f}")
)

experiment_display["aov"] = (
    experiment_display["aov"].map(lambda x: f"₹{x:,.2f}")
)

experiment_display["contribution_per_assigned_customer"] = (
    experiment_display["contribution_per_assigned_customer"]
    .map(lambda x: f"₹{x:,.2f}")
)

experiment_display["conversion_rate_pct"] = (
    experiment_display["conversion_rate_pct"].map(lambda x: f"{x:.2f}%")
)

experiment_display["orders_per_assigned_customer"] = (
    experiment_display["orders_per_assigned_customer"]
    .map(lambda x: f"{x:.3f}")
)

experiment_display.columns = [
    "Experiment Group",
    "Assigned Customers",
    "Converted Customers",
    "Night Orders",
    "Total GMV",
    "Net Revenue",
    "Contribution Before Store",
    "Conversion Rate",
    "Orders per Assigned Customer",
    "AOV",
    "Contribution per Assigned Customer"
]

st.subheader("Experiment Group Comparison")

st.dataframe(
    experiment_display,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Contribution is before store cost. "
    "It is not the fully loaded contribution margin."
)


# ---------------- ORDER-LEVEL DRILL-DOWN ----------------
st.header("Order-level Drill-down")

st.caption(
    "Search using a complete or partial Order ID. "
    "Results are based on the selected dashboard filters."
)

search_id = st.text_input(
    "Search by Order ID",
    placeholder="Example: O0281663"
)

drilldown = filtered.copy()

if search_id.strip():

    drilldown = drilldown[
        drilldown["order_id"].astype(str).str.contains(
            search_id.strip(),
            case=False,
            na=False,
            regex=False
        )
    ]

    if drilldown.empty:
        st.warning(
            "No matching Order ID found in the selected filters."
        )
    else:
        st.success(
            f"{len(drilldown):,} matching order(s) found."
        )

display_columns = [
    "order_id",
    "customer_id",
    "city",
    "created_at_ist",
    "period",
    "hour",
    "experiment_group",
    "gmv",
    "net_revenue",
    "contribution_margin"
]

st.dataframe(
    drilldown[display_columns],
    use_container_width=True,
    hide_index=True
)


# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Zippto Night Owl | Built using Python, Pandas, "
    "Streamlit and Plotly"
)
