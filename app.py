# app.py
# The web page: one dashboard screen. Run it with:  python -m streamlit run app.py

import plotly.express as px
import pydeck as pdk
import streamlit as st

from analysis import (
    crashes_by_hour,
    crashes_by_month,
    filter_by_area,
    filter_by_time,
    filter_previous_period,
    hour_label,
    percent_change,
    search_street,
    severity_counts,
    summarize,
    top_locations,
)
from data import load_with_backup
from places import AUSTIN_CENTER, COLORS, PLACES, RADIUS_CHOICES, TIME_RANGES
from styles import (
    apply_styles,
    brand_header,
    card_title,
    chip,
    kpi_card,
    map_legend,
    risk_tiles,
    severity_bar,
    style_chart,
)

# ---------- Page setup (must be the first Streamlit command) ----------
st.set_page_config(page_title="Austin Safe Streets", page_icon="🚦", layout="wide")
apply_styles()

# Map colors as [red, green, blue] lists, because pydeck wants numbers, not hex codes.
HEX_COLORS = [
    [205, 184, 255],  # lavender: few crashes
    [168, 132, 255],
    [123, 77, 255],   # purple
    [90, 50, 200],
    [198, 244, 50],   # lime: the most crashes
    [230, 255, 140],
]
LIME_RGB = [198, 244, 50]


# Free building outlines with heights from OpenStreetMap, served as map tiles
# by OpenFreeMap (no API key needed). Buildings are only in the close-up tiles.
BUILDING_TILES = "https://tiles.openfreemap.org/planet"


def buildings_layer():
    """3D buildings: each building outline is raised to its real height."""
    return pdk.Layer(
        "MVTLayer",                      # MVT = map tiles that contain shapes
        data=BUILDING_TILES,
        load_options={"mvt": {"layers": ["building"]}},  # only read buildings
        min_zoom=13,                     # buildings only exist when zoomed in
        max_zoom=14,
        binary=False,
        extruded=True,                   # raise each outline into a 3D block
        get_elevation="properties.render_height",  # height in meters
        get_fill_color=[40, 40, 54, 240],          # dark slate, so crash columns stand out
        stroked=False,
        pickable=False,
    )


# ---------- Cached work (done once, then reused on every click) ----------

@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def get_data():
    """Load the crash data once and keep it in memory for 6 hours."""
    return load_with_backup()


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
    }


# ---------- Right side: the map and the table ----------
# @st.fragment means: when a widget INSIDE this function changes,
# only this function reruns, not the whole page. Much faster.

@st.fragment
def map_card(in_range):
    """A 3D map: real Austin buildings plus glowing crash columns."""
    with st.container(key="card-map"):
        place_col, radius_col, toggle_col = st.columns([5, 3, 2], vertical_alignment="bottom")
        choices = ["All of Austin"] + list(PLACES.keys())
        focus = place_col.selectbox("Focus area", choices, index=2)  # starts on Downtown
        radius = radius_col.select_slider(
            "Radius (miles)", options=RADIUS_CHOICES, value=1.0,
            disabled=(focus == "All of Austin"),
        )
        show_buildings = toggle_col.toggle("3D buildings", value=True)

        # Pick what to show and how far to zoom.
        if focus == "All of Austin":
            shown = in_range
            lat, lon = AUSTIN_CENTER
            zoom, pitch, hex_size, max_height = 10.2, 50, 300, 7000
        else:
            shown = filter_by_area(in_range, focus, radius)
            lat, lon = PLACES[focus]
            zoom = {0.5: 14.6, 1.0: 13.8, 2.0: 13.0}[radius]
            pitch, hex_size, max_height = 60, 45, 900

        serious = shown[shown["severity"].isin(["Fatal", "Serious injury"])]
        chip(f"Crashes on map: {len(shown):,}  ·  Serious or fatal: {len(serious):,}")

        if len(shown) == 0:
            st.info("No crashes found here for this time range. "
                    "Try a bigger radius or a longer time range.")
            return

        layers = []
        if show_buildings:
            layers.append(buildings_layer())
        layers.append(pdk.Layer(
            "HexagonLayer",
            data=shown[["longitude", "latitude"]],
            get_position=["longitude", "latitude"],
            radius=hex_size,                 # size of each hexagon, in meters
            elevation_range=[0, max_height],  # tallest column, in meters
            elevation_scale=1,
            extruded=True,                   # 3D columns instead of flat tiles
            coverage=0.8,                    # small gaps between columns
            color_range=HEX_COLORS,
            opacity=0.9,
            pickable=True,                   # show a tooltip on hover
        ))
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            data=serious[["longitude", "latitude"]],
            get_position=["longitude", "latitude"],
            get_radius=hex_size * 0.5,
            get_fill_color=LIME_RGB + [200],
        ))

        view = pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom, pitch=pitch, bearing=-25)
        deck = pdk.Deck(
            layers=layers,
            initial_view_state=view,
            map_provider="carto",
            map_style=pdk.map_styles.CARTO_DARK,
            tooltip={
                "html": "<b>{elevationValue}</b> crashes here",
                "style": {"backgroundColor": "#1C1C22", "color": "#F5F5F7",
                          "borderRadius": "12px", "padding": "8px 12px"},
            },
        )
        st.pydeck_chart(deck, height=540)
        map_legend()
        st.caption("Gray blocks are real buildings (OpenStreetMap), shown when zoomed in. "
                   "Drag to move, right-drag to tilt, scroll over the map to zoom.")


@st.fragment
def locations_card(in_range):
    """The most dangerous locations, with filter pills and a street search."""
    with st.container(key="card-table"):
        title_col, pills_col = st.columns([2, 3])
        with title_col:
            card_title("Most dangerous locations")
        with pills_col:
            pick = st.segmented_control(
                "Show", ["All crashes", "Serious & fatal", "Pedestrians", "Cyclists"],
                default="All crashes", label_visibility="collapsed",
            )
        text = st.text_input("Search a street", placeholder="🔍  Search a street: Lamar, Riverside, IH 35...",
                             label_visibility="collapsed")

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
        st.download_button("Download this table", table.to_csv(index_label="Rank"),
                           file_name="austin_dangerous_locations.csv",
                           icon=":material/download:")
        st.dataframe(
            table,
            width="stretch",
            column_config={
                "Crashes": st.column_config.ProgressColumn(
                    "Crashes", format="%d", min_value=0, max_value=int(table["Crashes"].max()),
                ),
            },
        )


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
brand_col, range_col, refresh_col = st.columns([5, 3, 1], vertical_alignment="center")
with brand_col:
    note = f"Real City of Austin crash data · newest report {newest_date}"
    if source == "backup":
        note += " · offline copy"
    brand_header(note)
with range_col:
    time_label = st.segmented_control("Time range", list(TIME_RANGES.keys()),
                                      default="12 months", label_visibility="collapsed")
    if time_label is None:  # clicking the selected pill again un-selects it
        time_label = "12 months"
with refresh_col:
    if st.button("Refresh", icon=":material/refresh:",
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


compare_text = f"vs previous {time_label}"

left, right = st.columns([2, 3], gap="medium")

# ---------- Left side: the cards ----------
with left:
    a, b = st.columns(2)
    with a:
        kpi_card("Crashes", f"{summary['crashes']:,}", f"last {time_label}", highlight=True,
                 change=change("crashes"), compare_text=compare_text)
    with b:
        kpi_card("Serious injuries", f"{summary['serious']:,}",
                 change=change("serious"), compare_text=compare_text)
    c, d = st.columns(2)
    with c:
        kpi_card("Deaths", f"{summary['deaths']:,}",
                 change=change("deaths"), compare_text=compare_text)
    with d:
        hours = stats["by_hour"]
        peak = hours.sort_values("Crashes", ascending=False).iloc[0]
        kpi_card("Most dangerous hour", hour_label(int(peak["Hour"])),
                 f"{int(peak['Crashes']):,} crashes")

    with st.container(key="card-severity"):
        card_title("Severity overview", "How bad were the crashes?")
        severity_bar(stats["severity"])

    with st.container(key="card-risk"):
        card_title("Who's at risk", "People walking and biking, in the selected time range")
        risk_tiles(int(in_range["pedestrian_hurt"].sum()), int(in_range["cyclist_hurt"].sum()))

    with st.container(key="card-trend"):
        card_title("Crashes per month",
                   "The latest month looks low: reports take a few weeks to arrive.")
        trend = px.area(stats["by_month"], x="Month", y="Crashes",
                        color_discrete_sequence=[COLORS["lime"]])
        trend.update_traces(line=dict(width=3), fillcolor="rgba(198, 244, 50, 0.12)")
        st.plotly_chart(style_chart(trend), width="stretch")

    with st.container(key="card-hours"):
        card_title("When crashes happen", "Crashes by hour of day")
        bar_colors = [COLORS["lime"] if h == int(peak["Hour"]) else COLORS["purple"]
                      for h in hours["Hour"]]
        hour_bars = px.bar(hours, x="Hour", y="Crashes")
        hour_bars.update_traces(marker_color=bar_colors, marker_line_width=0)
        hour_bars.update_xaxes(
            tickvals=[0, 3, 6, 9, 12, 15, 18, 21],
            ticktext=["12 AM", "3 AM", "6 AM", "9 AM", "Noon", "3 PM", "6 PM", "9 PM"],
        )
        st.plotly_chart(style_chart(hour_bars, height=190), width="stretch")

# ---------- Right side: map and table ----------
with right:
    map_card(in_range)
    locations_card(in_range)

with st.expander("About this data"):
    st.markdown(
        """
**Source:** [Austin Crash Report Data – Crash Level Records](https://data.austintexas.gov/d/y2wy-tgr5),
City of Austin Open Data Portal, from police crash reports in TxDOT's crash database. It also powers the
City's [Vision Zero Viewer](https://visionzero.austin.gov/viewer).

- Covers the last 2 years of crashes inside Austin city limits. New reports take a few weeks to appear.
- Place locations are approximate; distances are straight-line.
- Fast loading: data is saved and reused for 12 hours, citywide numbers are cached, and the map and
  table update on their own without reloading the page.

**Built by:** Rutha B. & Mina S. for Intro to Programming, with Python, pandas, Plotly, pydeck and Streamlit.
"""
    )
