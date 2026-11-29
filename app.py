# app.py
# The web page. Run it with:  streamlit run app.py

import plotly.express as px
import streamlit as st

from analysis import (
    crashes_by_hour,
    crashes_by_month,
    crashes_by_weekday,
    filter_by_area,
    filter_by_time,
    hour_label,
    hour_weekday_table,
    search_street,
    severity_counts,
    summarize,
    top_locations,
)
from data import load_with_backup
from places import PLACES, RADIUS_CHOICES, SEVERITY_COLORS, TIME_RANGES

# ---------- Page setup (must be the first Streamlit command) ----------
st.set_page_config(page_title="Austin Safe Streets", page_icon="🚦", layout="wide")

CHART_STYLE = "plotly_dark"
RED = SEVERITY_COLORS["Fatal"]


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def get_data():
    """Load the data once and reuse it for 6 hours instead of on every click."""
    return load_with_backup()


def show_cards(summary):
    """Four number cards across the top of a section."""
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Crashes", f"{summary['crashes']:,}")
    col2.metric("Serious injuries", f"{summary['serious']:,}")
    col3.metric("Deaths", f"{summary['deaths']:,}")
    col4.markdown(
        f"**Worst location**  \n{summary['worst_location']}  \n"
        f"{summary['worst_count']:,} crashes"
    )


def severity_chart(df, title):
    """Bar chart of crashes by severity, using our severity colors."""
    chart = px.bar(
        severity_counts(df), x="Severity", y="Crashes", color="Severity",
        color_discrete_map=SEVERITY_COLORS, title=title, template=CHART_STYLE,
    )
    chart.update_layout(showlegend=False)
    st.plotly_chart(chart, width="stretch")


def hour_chart(df, title):
    """Bar chart of crashes by hour of day."""
    chart = px.bar(crashes_by_hour(df), x="Hour", y="Crashes", title=title,
                   template=CHART_STYLE, color_discrete_sequence=[RED])
    chart.update_xaxes(dtick=2)
    st.plotly_chart(chart, width="stretch")


# ---------- Load the data ----------
with st.spinner("Loading Austin crash data..."):
    try:
        crashes, source = get_data()
    except Exception:
        st.error("Couldn't reach the City of Austin data, and there's no backup file yet. "
                 "Check your internet connection and refresh the page.")
        st.stop()

newest_date = crashes["crash_time"].max().strftime("%B %d, %Y")

# ---------- Sidebar filters ----------
st.sidebar.title("🚦 Filters")
time_label = st.sidebar.radio("Time range", list(TIME_RANGES.keys()), index=1)
place = st.sidebar.selectbox("Place", list(PLACES.keys()))
radius = st.sidebar.select_slider("Radius (miles)", options=RADIUS_CHOICES, value=1.0)
st.sidebar.caption("Place and radius apply to the Area explorer tab.")

in_range = filter_by_time(crashes, TIME_RANGES[time_label])

# ---------- Header ----------
st.title("🚦 Austin Safe Streets")
st.markdown("**Know your streets.** See where, when and how crashes happen in Austin, "
            "using real crash data from the City of Austin.")
note = f"Newest crash in the data: {newest_date}."
if source == "backup":
    note += " Showing saved backup data (the live City data couldn't be reached)."
st.caption(note)

show_cards(summarize(in_range))
st.divider()

overview_tab, area_tab, when_tab, street_tab, about_tab = st.tabs(
    ["📊 Overview", "🗺️ Area explorer", "⏰ When", "🔍 Street search", "ℹ️ About"]
)

# ---------- Tab 1: Overview ----------
with overview_tab:
    left, right = st.columns([3, 2])
    with left:
        chart = px.line(crashes_by_month(in_range), x="Month", y="Crashes", markers=True,
                        title=f"Crashes per month, {time_label.lower()}",
                        template=CHART_STYLE, color_discrete_sequence=[RED])
        st.plotly_chart(chart, width="stretch")
        st.caption("Crash reports take a few weeks to reach the City's data, "
                   "so the most recent month always looks lower than it really is.")
    with right:
        severity_chart(in_range, "How bad were the crashes?")
    st.subheader("Most dangerous locations in Austin")
    st.dataframe(top_locations(in_range, 10), width="stretch")

# ---------- Tab 2: Area explorer ----------
with area_tab:
    st.subheader(f"Crashes within {radius:g} mile(s) of {place}")
    area = filter_by_area(in_range, place, radius)
    if len(area) == 0:
        st.info("No crashes found here for this time range. Try a bigger radius or a longer time range.")
    else:
        show_cards(summarize(area))
        st.map(area, latitude="latitude", longitude="longitude", color="color", size=25)
        st.caption("🔴 Fatal   🟠 Serious injury   🟡 Injury   ⚪ No injury")
        left, right = st.columns(2)
        with left:
            st.markdown("**Top 10 locations in this area**")
            st.dataframe(top_locations(area, 10), width="stretch")
        with right:
            hour_chart(area, "When crashes happen in this area")

# ---------- Tab 3: When ----------
with when_tab:
    hours = crashes_by_hour(in_range)
    worst = hours.sort_values("Crashes", ascending=False).iloc[0]
    st.subheader(f"The most dangerous hour is {hour_label(int(worst['Hour']))}, "
                 f"with {int(worst['Crashes']):,} crashes")
    left, right = st.columns(2)
    with left:
        hour_chart(in_range, "Crashes by hour of day")
    with right:
        chart = px.bar(crashes_by_weekday(in_range), x="Day", y="Crashes",
                       title="Crashes by day of week", template=CHART_STYLE,
                       color_discrete_sequence=[RED])
        st.plotly_chart(chart, width="stretch")
    heatmap = px.imshow(hour_weekday_table(in_range), color_continuous_scale="YlOrRd",
                        labels={"x": "Hour of day", "y": "", "color": "Crashes"},
                        title="Crash hot spots: day of week × hour of day",
                        template=CHART_STYLE, aspect="auto")
    st.plotly_chart(heatmap, width="stretch")

# ---------- Tab 4: Street search ----------
with street_tab:
    text = st.text_input("Type a street name", placeholder="e.g. Lamar, Riverside, IH 35")
    if text.strip() == "":
        st.info("Type part of a street name above to see its crash history.")
    else:
        results = search_street(in_range, text)
        if len(results) == 0:
            st.warning(f"No crashes found on a street matching \"{text}\". "
                       "Check the spelling or try a shorter part of the name.")
        else:
            show_cards(summarize(results))
            left, right = st.columns(2)
            with left:
                severity_chart(results, f"Severity of crashes on \"{text}\"")
            with right:
                types = results["collsn_desc"].fillna("Unknown").value_counts().head(5)
                st.markdown("**Most common types of collision**")
                st.dataframe(types.rename_axis("Collision type").reset_index(name="Crashes"),
                             width="stretch", hide_index=True)
            st.markdown("**Worst spots on this street**")
            st.dataframe(top_locations(results, 10), width="stretch")

# ---------- Tab 5: About ----------
with about_tab:
    st.markdown(
        """
**Data source:** [Austin Crash Report Data – Crash Level Records](https://data.austintexas.gov/d/y2wy-tgr5),
City of Austin Open Data Portal. The data comes from police crash reports in the Texas Department of
Transportation's crash database, and also powers the City's [Vision Zero Viewer](https://visionzero.austin.gov/viewer).

**Notes**
- This app loads the last 2 years of crashes inside Austin city limits.
- New reports take a few weeks to appear, so the most recent weeks are incomplete.
- Place locations are approximate, and distances are straight-line distances.

**Built by:** [your names] for [class name], with Python, pandas, Plotly and Streamlit.
"""
    )
