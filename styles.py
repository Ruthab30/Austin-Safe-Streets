# styles.py
# Everything about how the app LOOKS: the CSS and small HTML card builders.
# No data work happens in here.

import streamlit as st

from places import COLORS, SEVERITY_COLORS, SEVERITY_ORDER

C = COLORS  # shorter name, used inside the CSS below

# CSS = the styling language of web pages. Streamlit lets us add our own.
# Any st.container(key="card-...") gets the rounded card look automatically.
CSS = f"""
<style>
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 3.6rem; padding-bottom: 1rem; max-width: 1500px; }}

div[class*="st-key-card"] {{
    background: {C['card']};
    border-radius: 24px;
    padding: 20px 22px;
}}

.brand {{ display: flex; align-items: center; gap: 14px; }}
.logo {{
    width: 46px; height: 46px; border-radius: 50%;
    background: {C['lime']}; color: {C['background']};
    display: flex; align-items: center; justify-content: center; font-size: 24px;
}}
.brand-name {{ font-size: 26px; font-weight: 600; color: {C['text']}; line-height: 1.1; }}
.brand-sub {{ font-size: 13px; color: {C['muted']}; }}

.kpi {{
    background: {C['card']}; border-radius: 24px; padding: 18px 20px;
    min-height: 132px; display: flex; flex-direction: column; justify-content: space-between;
    margin-bottom: 12px;
}}
.kpi-label {{ font-size: 15px; color: #C9C9D1; }}
.kpi-value {{ font-size: 36px; font-weight: 600; color: {C['text']}; line-height: 1.1; }}
.kpi-note {{ font-size: 12px; color: {C['muted']}; margin-left: 6px; font-weight: 400; }}
.kpi-change {{ font-size: 12px; font-weight: 600; margin-top: 4px; }}
.up {{ color: {C['pink']}; }}
.down {{ color: {C['lime']}; }}
.kpi.highlight .up {{ color: #D6234A; }}
.kpi.highlight .down {{ color: #4E7A00; }}
.kpi.highlight {{ background: #FFFFFF; }}
.kpi.highlight .kpi-label, .kpi.highlight .kpi-note {{ color: #4A4A55; }}
.kpi.highlight .kpi-value {{ color: {C['background']}; }}

.card-title {{ font-size: 20px; font-weight: 600; color: {C['text']}; margin-bottom: 2px; }}
.card-sub {{ font-size: 13px; color: {C['muted']}; margin-bottom: 10px; }}

.sev-bar {{ display: flex; gap: 6px; height: 22px; margin-top: 8px; }}
.sev-bar div {{ border-radius: 999px; min-width: 6px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 16px; margin-top: 14px; font-size: 13px; color: #C9C9D1; }}
.dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 6px; }}

.risk-row {{ display: flex; gap: 12px; margin-top: 6px; }}
.risk {{ flex: 1; background: {C['background']}; border-radius: 18px; padding: 14px 16px; }}
.risk-icon {{ font-size: 22px; }}
.risk-value {{ font-size: 28px; font-weight: 600; color: {C['text']}; line-height: 1.2; }}
.risk-label {{ font-size: 12px; color: {C['muted']}; }}

.map-legend {{ display: flex; align-items: center; gap: 10px; font-size: 12px; color: {C['muted']}; }}
.ramp {{
    width: 140px; height: 10px; border-radius: 999px;
    background: linear-gradient(90deg, {C['lavender']}, {C['purple']}, {C['lime']});
}}

.chip {{
    display: inline-block; background: #FFFFFF; color: {C['background']};
    border-radius: 999px; padding: 7px 18px; font-weight: 600; font-size: 15px;
}}
</style>
"""


def apply_styles():
    """Add our CSS to the page. Call once, right after set_page_config."""
    st.markdown(CSS, unsafe_allow_html=True)


def show_html(html):
    """Draw a piece of HTML on the page."""
    st.markdown(html, unsafe_allow_html=True)


def brand_header(subtitle):
    """The logo and app name at the top left."""
    show_html(
        '<div class="brand"><div class="logo">🚦</div><div>'
        '<div class="brand-name">Austin Safe Streets</div>'
        f'<div class="brand-sub">{subtitle}</div>'
        '</div></div>'
    )


def kpi_card(label, value, note="", highlight=False, change=None, compare_text=""):
    """One rounded number card. highlight=True makes it white.

    change = percent up or down vs. the previous period (or None to hide it).
    For crashes, going UP is bad (pink) and going DOWN is good (lime).
    """
    css_class = "kpi highlight" if highlight else "kpi"
    change_html = ""
    if change is not None:
        arrow, color = ("▲", "up") if change > 0 else ("▼", "down")
        change_html = (f'<div class="kpi-change {color}">{arrow} {abs(change):.0f}% '
                       f'<span class="kpi-note" style="margin-left:2px">{compare_text}</span></div>')
    show_html(
        f'<div class="{css_class}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div><div class="kpi-value">{value}<span class="kpi-note">{note}</span></div>'
        f'{change_html}</div>'
        '</div>'
    )


def risk_tiles(pedestrians, cyclists):
    """Two dark tiles: pedestrians and cyclists seriously hurt or killed."""
    show_html(
        '<div class="risk-row">'
        f'<div class="risk"><div class="risk-icon">🚶</div><div class="risk-value">{pedestrians:,}</div>'
        '<div class="risk-label">pedestrians seriously hurt or killed</div></div>'
        f'<div class="risk"><div class="risk-icon">🚲</div><div class="risk-value">{cyclists:,}</div>'
        '<div class="risk-label">cyclists seriously hurt or killed</div></div>'
        '</div>'
    )


def map_legend():
    """A small color ramp explaining the map columns."""
    show_html(
        '<div class="map-legend">Fewer crashes <div class="ramp"></div> More crashes'
        '<span style="margin-left:14px"><span class="dot" style="background:#C6F432"></span>'
        'Serious or fatal crash</span></div>'
    )


def card_title(title, subtitle=""):
    """A heading for the inside of a card."""
    html = f'<div class="card-title">{title}</div>'
    if subtitle:
        html += f'<div class="card-sub">{subtitle}</div>'
    show_html(html)


def severity_bar(counts):
    """A rounded bar split by severity, plus a legend with percentages.

    `counts` is the table from analysis.severity_counts().
    """
    total = counts["Crashes"].sum()
    if total == 0:
        show_html('<div class="card-sub">No crashes in this time range.</div>')
        return

    bar = '<div class="sev-bar">'
    legend = '<div class="legend">'
    # Least severe first, so the bar reads calm -> alarming from left to right.
    for severity in reversed(SEVERITY_ORDER):
        count = int(counts.loc[counts["Severity"] == severity, "Crashes"].iloc[0])
        share = count / total * 100
        color = SEVERITY_COLORS[severity]
        bar += f'<div style="width:{share:.1f}%; background:{color};"></div>'
        legend += (f'<span><span class="dot" style="background:{color};"></span>'
                   f'{severity} · {share:.1f}%</span>')
    show_html(bar + '</div>' + legend + '</div>')


def chip(text):
    """A white pill-shaped label, like 'Crashes on map: 1,234'."""
    show_html(f'<span class="chip">{text}</span>')


def style_chart(chart, height=210):
    """Make a Plotly chart match the dark cards: no background, no clutter."""
    chart.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=6, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=C["muted"], size=12),
        showlegend=False,
        title=None,
    )
    chart.update_xaxes(showgrid=False, title=None)
    chart.update_yaxes(gridcolor=C["grid"], title=None, zeroline=False)
    return chart
