# app.py
# The web page: one dashboard screen. Run it with:  python -m streamlit run app.py

import math

import plotly.express as px
import pydeck as pdk
import streamlit as st

from analysis import (
    crashes_by_hour,
    crashes_by_month,
    district_counts,
    filter_by_time,
    filter_previous_period,
    hour_label,
    percent_change,
    search_street,
    severity_counts,
    summarize,
    top_locations,
    weekly_totals,
)
from data import load_with_backup
from places import AUSTIN_CENTER, COLORS, DISTRICT_COLORS, TIME_RANGES
from styles import (
    apply_styles,
    card_title,
    chip,
    heat_legend,
    kpi_card,
    location_list,
    page_header,
    risk_tiles,
    severity_bar,
    style_chart,
    zone_list,
)
from zones import district_bounds, district_centers, load_districts

# ---------- Page setup (must be the first Streamlit command) ----------
st.set_page_config(page_title="Austin Safe Streets", page_icon="🚦", layout="wide")
apply_styles()

# Heatmap colors as [red, green, blue, see-through-ness], from a faint warm glow
# to dark red. The low end is mostly see-through, so quiet streets fade away
# and only the real hotspots stand out.
HEAT_COLORS = [
    [255, 237, 160, 40],
    [254, 217, 118, 110],
    [254, 178, 76, 160],
    [253, 141, 60, 200],
    [240, 59, 32, 225],
    [189, 0, 38, 245],
]


def rgb(hex_color, alpha=255):
    """Turn '#E5484D' into [229, 72, 77, alpha], the format pydeck wants."""
    return [int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16), alpha]


# ---------- Cached work (done once, then reused on every click) ----------

@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def get_data():
    """Load the crash data once and keep it in memory for 6 hours."""
    return load_with_backup()


@st.cache_data(show_spinner=False)
def get_districts():
    """The district shapes, or an empty list if they couldn't be downloaded."""
    try:
        return load_districts()
    except Exception:
        return []


@st.cache_data(show_spinner=False)
def citywide_stats(months):
    """All the citywide numbers for one time range, calculated once and cached."""
    crashes, _ = get_data()
    in_range = filter_by_time(crashes, months)
    previous = filter_previous_period(crashes, months)
    return {
        "in_range": in_range,
        "summary": summarize(in_range),
        "previous": summarize(previous) if previous is not None else None,
        "by_month": crashes_by_month(in_range),
        "by_hour": crashes_by_hour(in_range),
        "severity": severity_counts(in_range),
        "districts": district_counts(in_range),
        "weekly_crashes": weekly_totals(in_range),
        "weekly_serious": weekly_totals(in_range, "sus_serious_injry_cnt"),
        "weekly_deaths": weekly_totals(in_range, "death_cnt"),
    }


# ---------- The map card ----------
# @st.fragment means: when a widget INSIDE this function changes,
# only this function reruns, not the whole page. Much faster.

@st.fragment
def map_card(in_range, counts):
    """A flat heatmap of crashes, divided into Austin's council districts."""
    districts = get_districts()
    with st.container(key="card-map"):
        title_col, focus_col, toggle_col = st.columns([4, 3, 2], vertical_alignment="bottom")
        with title_col:
            card_title("Crash heatmap", "Where crashes cluster, by City Council district")
        choices = ["All of Austin"] + [f"District {d['number']}" for d in districts]
        focus = focus_col.selectbox("Focus", choices, label_visibility="collapsed")
        show_zones = toggle_col.toggle("Districts", value=True, disabled=not districts)

        selected = None if focus == "All of Austin" else int(focus.split()[1])
        lat, lon = AUSTIN_CENTER
        zoom = 10.1
        if selected is not None:
            district = next(d for d in districts if d["number"] == selected)
            west, south, east, north = district_bounds(district)
            lat, lon = (south + north) / 2, (west + east) / 2
            zoom = min(13.5, 9.6 + math.log2(0.6 / max(east - west, (north - south) * 1.15)))
            shown = in_range[in_range["district"] == selected]
            serious = shown["severity"].isin(["Fatal", "Serious injury"]).sum()
            chip(f"District {selected}: {len(shown):,} crashes · {serious:,} serious or fatal")

        map_col, list_col = st.columns([3, 1])
        with map_col:
            layers = []
            if show_zones and districts:
                layers += district_layers(districts, selected)
            layers.append(pdk.Layer(
                "HeatmapLayer",
                data=in_range[["longitude", "latitude", "weight"]],
                get_position=["longitude", "latitude"],
                get_weight="weight",          # worse crashes glow hotter
                radius_pixels=40,             # how far each crash's glow spreads
                intensity=1.6,
                threshold=0.06,               # hide the faintest glow
                color_range=HEAT_COLORS,
                opacity=0.9,
            ))
            deck = pdk.Deck(
                layers=layers,
                initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom),
                map_provider="carto",
                map_style=pdk.map_styles.CARTO_LIGHT,
            )
            st.pydeck_chart(deck, height=520)
            heat_legend()
        with list_col:
            card_title("Districts", "Crashes, most first")
            if len(counts) == 0:
                st.caption("District shapes couldn't be loaded right now.")
            else:
                zone_list(counts, DISTRICT_COLORS, selected)


def district_layers(districts, selected):
    """Soft colored fills for each district, outlines on top, and a label in each."""
    fills, edges = [], []
    for district in districts:
        number = district["number"]
        faded = selected is not None and number != selected
        color = DISTRICT_COLORS[number]
        for polygon in district["polygons"]:
            fills.append({"shape": polygon, "color": rgb(color, 6 if faded else 26)})
            # Each outline is drawn as many short straight lines, one per edge.
            outline = polygon[0]
            for i in range(len(outline) - 1):
                edges.append({
                    "start": outline[i],
                    "end": outline[i + 1],
                    "color": rgb(color, 70 if faded else 235),
                    "width": 4 if number == selected else 2,
                })
    fill_layer = pdk.Layer(
        "PolygonLayer",
        data=fills,
        get_polygon="shape",
        get_fill_color="color",
        filled=True,
        stroked=False,
    )
    outline_layer = pdk.Layer(
        "LineLayer",
        data=edges,
        get_source_position="start",
        get_target_position="end",
        get_color="color",
        get_width="width",
    )
    centers = district_centers(districts)
    labels = pdk.Layer(
        "TextLayer",
        data=[{"label": f"District {n}", "position": list(xy)} for n, xy in centers.items()],
        get_position="position",
        get_text="label",
        get_size=12,
        get_color=[60, 60, 60, 220],
        font_weight=600,
        outline_width=3,
        outline_color=[255, 255, 255, 230],
        font_settings={"sdf": True},
    )
    return [fill_layer, outline_layer, labels]


# ---------- The locations card ----------

@st.fragment
def locations_card(in_range):
    """The most dangerous locations, with filter pills and a street search."""
    with st.container(key="card-table"):
        title_col, pills_col = st.columns([2, 3], vertical_alignment="center")
        with title_col:
            card_title("Most dangerous locations")
        with pills_col:
            pick = st.segmented_control(
                "Show", ["All crashes", "Serious & fatal", "Pedestrians", "Cyclists"],
                default="All crashes", label_visibility="collapsed",
            )
        search_col, download_col = st.columns([3, 1], vertical_alignment="center")
        text = search_col.text_input("Search a street", label_visibility="collapsed",
                                     placeholder="🔍  Search a street: Lamar, Riverside, IH 35...")

        # Apply the filters one at a time.
        rows = in_range
        if pick == "Serious & fatal":
            rows = rows[rows["severity"].isin(["Fatal", "Serious injury"])]
        elif pick == "Pedestrians":
            rows = rows[rows["pedestrian_hurt"]]
        elif pick == "Cyclists":
            rows = rows[rows["cyclist_hurt"]]
        if text.strip() != "":
            rows = search_street(rows, text)

        if len(rows) == 0:
            if text.strip() != "":
                st.warning(f"No crashes match \"{text}\". Check the spelling or try a different filter.")
            else:
                st.info("No crashes of this type in this time range.")
            return

        table = top_locations(rows, 8)
        download_col.download_button("Export", table.to_csv(index_label="Rank"),
                                     file_name="austin_dangerous_locations.csv",
                                     icon=":material/download:", width="stretch")
        location_list(table)


# ---------- Load the data ----------
with st.spinner("Loading Austin crash data (the first load can take up to a minute)..."):
    try:
        crashes, source = get_data()
    except Exception:
        st.error("Couldn't reach the City of Austin data, and there's no backup file yet. "
                 "Check your internet connection and refresh the page.")
        st.stop()

newest_date = crashes["crash_time"].max().strftime("%b %d, %Y")

# ---------- Top bar ----------
title_col, range_col, refresh_col = st.columns([6, 3, 1], vertical_alignment="center")
with title_col:
    note = f"Real City of Austin crash reports · newest report {newest_date}"
    if source == "backup":
        note += " · offline copy"
    page_header(note)
with range_col:
    time_label = st.segmented_control("Time range", list(TIME_RANGES.keys()),
                                      default="12 months", label_visibility="collapsed")
    if time_label is None:  # clicking the selected pill again un-selects it
        time_label = "12 months"
with refresh_col:
    if st.button("Refresh", icon=":material/refresh:", key="refresh", width="stretch",
                 help="Download the latest data from the City"):
        load_with_backup(force_refresh=True)
        st.cache_data.clear()
        st.rerun()

stats = citywide_stats(TIME_RANGES[time_label])
in_range = stats["in_range"]
summary = stats["summary"]
previous = stats["previous"]  # None when there's no earlier period to compare to


def change(key):
    """Percent change of one card's number vs. the previous period."""
    if previous is None:
        return None
    return percent_change(summary[key], previous[key])


compare_text = f"vs. previous {time_label}"
hours = stats["by_hour"]
peak = hours.sort_values("Crashes", ascending=False).iloc[0]
peak_hour = int(peak["Hour"])

# ---------- Row 1: the four number cards ----------
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi_card("Crashes", f"{summary['crashes']:,}", "🚗", COLORS["amber"], stats["weekly_crashes"],
             unit=f"last {time_label}", change=change("crashes"), compare_text=compare_text)
with k2:
    kpi_card("Serious injuries", f"{summary['serious']:,}", "🩹", COLORS["orange"],
             stats["weekly_serious"], change=change("serious"), compare_text=compare_text)
with k3:
    kpi_card("Deaths", f"{summary['deaths']:,}", "⚠️", COLORS["red"], stats["weekly_deaths"],
             change=change("deaths"), compare_text=compare_text)
with k4:
    kpi_card("Most dangerous hour", hour_label(peak_hour), "⏰", COLORS["teal"],
             hours["Crashes"].to_list(), unit=f"{int(peak['Crashes']):,} crashes",
             note="crashes by hour, midnight to 11 PM", highlight_index=peak_hour)

# ---------- Row 2: map, with severity and who's-at-risk beside it ----------
map_col, side_col = st.columns([2.2, 1], gap="medium")
with map_col:
    map_card(in_range, stats["districts"])
with side_col:
    with st.container(key="card-severity"):
        card_title("Severity overview", "How bad were the crashes?")
        severity_bar(stats["severity"])
    with st.container(key="card-risk"):
        card_title("Who's at risk", "People walking and biking")
        risk_tiles(int(in_range["pedestrian_hurt"].sum()), int(in_range["cyclist_hurt"].sum()))
    with st.container(key="card-hours"):
        card_title("When crashes happen", "Crashes by hour of day")
        bar_colors = [COLORS["red"] if h == peak_hour else COLORS["gray"] for h in hours["Hour"]]
        hour_bars = px.bar(hours, x="Hour", y="Crashes")
        hour_bars.update_traces(marker_color=bar_colors, marker_line_width=0)
        hour_bars.update_xaxes(tickvals=[0, 6, 12, 18], ticktext=["12 AM", "6 AM", "Noon", "6 PM"])
        st.plotly_chart(style_chart(hour_bars, height=150), width="stretch")

# ---------- Row 3: locations list and the monthly trend ----------
list_col, trend_col = st.columns([2.2, 1], gap="medium")
with list_col:
    locations_card(in_range)
with trend_col:
    with st.container(key="card-trend"):
        card_title("Crashes per month",
                   "The latest month looks low: reports take a few weeks to arrive.")
        trend = px.area(stats["by_month"], x="Month", y="Crashes",
                        color_discrete_sequence=[COLORS["red"]])
        trend.update_traces(line=dict(width=2.5), fillcolor="rgba(229, 72, 77, 0.08)")
        st.plotly_chart(style_chart(trend, height=300), width="stretch")

with st.expander("About this data"):
    st.markdown(
        """
**Source:** [Austin Crash Report Data – Crash Level Records](https://data.austintexas.gov/d/y2wy-tgr5)
and [City of Austin Council Districts](https://data.austintexas.gov/d/w3v2-cj58), City of Austin Open
Data Portal. Crash data comes from police crash reports in TxDOT's crash database and also powers the
City's [Vision Zero Viewer](https://visionzero.austin.gov/viewer).

- Covers the last 2 years of crashes inside Austin city limits. New reports take a few weeks to appear.
- The heatmap weighs each crash by how bad it was: a fatal crash counts 10, a serious injury 5,
  another injury 2, and a crash with no injuries 1.
- Fast loading: data is saved and reused for 12 hours, citywide numbers are cached, and the map and
  list update on their own without reloading the page.

**Built by:** Rutha B. & Mina S. for Intro to Programming, with Python, pandas, Plotly, pydeck and Streamlit.
"""
    )
