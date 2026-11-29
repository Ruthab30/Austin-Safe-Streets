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
.block-container {{ padding-top: 1.4rem; padding-bottom: 1rem; max-width: 1500px; }}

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
.kpi.highlight {{ background: #FFFFFF; }}
.kpi.highlight .kpi-label, .kpi.highlight .kpi-note {{ color: #4A4A55; }}
.kpi.highlight .kpi-value {{ color: {C['background']}; }}

.card-title {{ font-size: 20px; font-weight: 600; color: {C['text']}; margin-bottom: 2px; }}
.card-sub {{ font-size: 13px; color: {C['muted']}; margin-bottom: 10px; }}

.sev-bar {{ display: flex; gap: 6px; height: 22px; margin-top: 8px; }}
.sev-bar div {{ border-radius: 999px; min-width: 6px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 16px; margin-top: 14px; font-size: 13px; color: #C9C9D1; }}
.dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 6px; }}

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


def kpi_card(label, value, note="", highlight=False):
    """One rounded number card. highlight=True makes it white."""
    css_class = "kpi highlight" if highlight else "kpi"
    show_html(
        f'<div class="{css_class}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}<span class="kpi-note">{note}</span></div>'
        '</div>'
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
