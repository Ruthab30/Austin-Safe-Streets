# styles.py
# Everything about how the app LOOKS: the CSS and small HTML builders.
# No data work happens in here.

import streamlit as st

from places import COLORS, SEVERITY_COLORS, SEVERITY_ORDER

C = COLORS  # shorter name, used inside the CSS below

# CSS = the styling language of web pages. Streamlit lets us add our own.
# Any st.container(key="card-...") gets the white card look automatically.
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&display=swap');

[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 3.6rem; padding-bottom: 1.5rem; max-width: 1480px; }}

div[class*="st-key-card"] {{
    background: {C['card']};
    border: 1px solid {C['border']};
    border-radius: 22px;
    padding: 20px 22px;
    box-shadow: 0 1px 3px rgba(16, 24, 40, 0.04);
}}

div.st-key-refresh button {{
    background: #111111; color: #FFFFFF; border: none; border-radius: 12px;
}}
div.st-key-refresh button:hover {{ background: #333333; color: #FFFFFF; }}

.brand {{ display: flex; align-items: center; gap: 14px; }}
.logo {{
    width: 44px; height: 44px; border-radius: 14px; background: #111111;
    display: flex; align-items: center; justify-content: center; font-size: 22px;
}}
.page-title {{
    font-family: 'DM Serif Display', Georgia, serif; font-size: 34px;
    color: {C['text']}; line-height: 1.05;
}}
.page-sub {{ font-size: 14px; color: {C['muted']}; margin-top: 2px; }}

.kpi {{
    background: {C['card']}; border: 1px solid {C['border']}; border-radius: 22px;
    padding: 18px 20px 16px; box-shadow: 0 1px 3px rgba(16, 24, 40, 0.04);
    margin-bottom: 14px;
}}
.kpi-top {{ display: flex; justify-content: space-between; align-items: flex-start; }}
.kpi-label {{ font-size: 15px; color: {C['text']}; font-weight: 500; }}
.badge {{
    width: 34px; height: 34px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center; font-size: 16px;
}}
.kpi-value {{ font-size: 34px; font-weight: 500; line-height: 1.1; margin-top: 6px; }}
.kpi-unit {{ font-size: 14px; color: {C['muted']}; margin-left: 4px; font-weight: 400; }}
.kpi-change {{ font-size: 12.5px; margin-top: 4px; color: {C['muted']}; }}
.kpi-change b {{ font-weight: 600; }}
.bars {{ display: flex; align-items: flex-end; gap: 2px; height: 46px; margin-top: 12px; }}
.bars div {{ flex: 1; border-radius: 2px 2px 0 0; min-height: 2px; }}

.card-title {{ font-size: 18px; font-weight: 600; color: {C['text']}; }}
.card-sub {{ font-size: 13px; color: {C['muted']}; margin: 2px 0 10px; }}

.sev-bar {{ display: flex; gap: 5px; height: 14px; margin-top: 10px; }}
.sev-bar div {{ border-radius: 999px; min-width: 6px; }}
.pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
.pill {{
    border: 1px solid {C['border']}; border-radius: 999px; padding: 4px 10px;
    font-size: 12.5px; color: {C['text']}; background: #FFFFFF;
}}
.pill span {{ color: {C['muted']}; margin-left: 4px; }}
.dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 6px; }}

.risk-row {{ display: flex; gap: 12px; margin-top: 4px; }}
.risk {{ flex: 1; border-radius: 16px; padding: 14px 16px; }}
.risk-value {{ font-size: 28px; font-weight: 500; color: {C['text']}; line-height: 1.2; margin-top: 4px; }}
.risk-label {{ font-size: 12.5px; color: {C['muted']}; }}

.zone-list {{ margin-top: 4px; }}
.zone {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 7px 4px; font-size: 14px; color: {C['text']};
    border-bottom: 1px solid {C['grid']};
}}
.zone.selected {{ font-weight: 600; }}
.zone-count {{ font-variant-numeric: tabular-nums; }}
.zone-count small {{ color: {C['muted']}; font-size: 11.5px; margin-left: 6px; }}

.legend {{ display: flex; align-items: center; gap: 10px; font-size: 12px; color: {C['muted']}; margin-top: 8px; }}
.ramp {{
    width: 160px; height: 9px; border-radius: 999px;
    background: linear-gradient(90deg, #FFF3C4, #FED976, #FEB24C, #FD8D3C, #F03B20, #BD0026);
}}

.chip {{
    display: inline-block; background: {C['background']}; color: {C['text']};
    border-radius: 999px; padding: 6px 14px; font-size: 13.5px; font-weight: 500;
}}

.loc {{
    display: flex; align-items: center; gap: 14px; padding: 11px 2px;
    border-bottom: 1px solid {C['grid']};
}}
.loc:last-child {{ border-bottom: none; }}
.rank {{
    width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 600;
}}
.loc-name {{ font-size: 14.5px; color: {C['text']}; font-weight: 500; }}
.loc-sub {{ font-size: 12px; color: {C['muted']}; }}
.loc-pill {{
    margin-left: auto; border-radius: 999px; padding: 4px 12px;
    font-size: 12.5px; font-weight: 500; white-space: nowrap;
}}
</style>
"""


def apply_styles():
    """Add our CSS to the page. Call once, right after set_page_config."""
    st.markdown(CSS, unsafe_allow_html=True)


def show_html(html):
    """Draw a piece of HTML on the page."""
    st.markdown(html, unsafe_allow_html=True)


def tint(hex_color, alpha):
    """A see-through version of a color, for soft backgrounds."""
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def page_header(subtitle):
    """The logo, page title and subtitle at the top left."""
    show_html(
        '<div class="brand"><div class="logo">🚦</div><div>'
        '<div class="page-title">Austin Street Safety Overview</div>'
        f'<div class="page-sub">{subtitle}</div>'
        '</div></div>'
    )


def mini_bars(values, color, highlight_index=None):
    """A row of thin bars, like a tiny chart, for the bottom of a number card."""
    biggest = max(values) if values and max(values) > 0 else 1
    html = '<div class="bars">'
    for i, value in enumerate(values):
        height = max(4, value / biggest * 100)
        strong = (i == highlight_index) if highlight_index is not None else (i == len(values) - 1)
        shade = color if strong else tint(color, 0.45)
        html += f'<div style="height:{height:.0f}%; background:{shade};"></div>'
    return html + '</div>'


def kpi_card(label, value, icon, color, bars, unit="", change=None, compare_text="",
             note="", highlight_index=None):
    """One white number card with an icon, a change line and tiny bars.

    change = percent up or down vs. the previous period (None hides it).
    For crashes, going UP is bad (red) and going DOWN is good (green).
    """
    if change is not None:
        arrow, shade = ("▲", C["red"]) if change > 0 else ("▼", C["green"])
        change_html = (f'<div class="kpi-change"><b style="color:{shade}">{arrow} {abs(change):.0f}%</b>'
                       f' {compare_text}</div>')
    else:
        change_html = f'<div class="kpi-change">{note}&nbsp;</div>'
    show_html(
        '<div class="kpi">'
        f'<div class="kpi-top"><div class="kpi-label">{label}</div>'
        f'<div class="badge" style="background:{tint(color, 0.14)}">{icon}</div></div>'
        f'<div class="kpi-value" style="color:{color if color == C["red"] else C["text"]}">'
        f'{value}<span class="kpi-unit">{unit}</span></div>'
        f'{change_html}'
        f'{mini_bars(bars, color, highlight_index)}'
        '</div>'
    )


def card_title(title, subtitle=""):
    """A heading for the inside of a card."""
    html = f'<div class="card-title">{title}</div>'
    if subtitle:
        html += f'<div class="card-sub">{subtitle}</div>'
    show_html(html)


def severity_bar(counts):
    """A rounded bar split by severity, plus pill labels with percentages.

    `counts` is the table from analysis.severity_counts().
    """
    total = counts["Crashes"].sum()
    if total == 0:
        show_html('<div class="card-sub">No crashes in this time range.</div>')
        return
    bar, pills = '<div class="sev-bar">', '<div class="pills">'
    for severity in reversed(SEVERITY_ORDER):  # calm -> alarming, left to right
        count = int(counts.loc[counts["Severity"] == severity, "Crashes"].iloc[0])
        share = count / total * 100
        color = SEVERITY_COLORS[severity]
        bar += f'<div style="width:{share:.1f}%; background:{color};"></div>'
        pills += (f'<div class="pill"><span class="dot" style="background:{color}"></span>'
                  f'{severity}<span>{share:.1f}%</span></div>')
    show_html(bar + '</div>' + pills + '</div>')


def risk_tiles(pedestrians, cyclists):
    """Two soft tiles: pedestrians and cyclists seriously hurt or killed."""
    show_html(
        '<div class="risk-row">'
        f'<div class="risk" style="background:{tint(C["amber"], 0.12)}">🚶'
        f'<div class="risk-value">{pedestrians:,}</div>'
        '<div class="risk-label">pedestrians seriously hurt or killed</div></div>'
        f'<div class="risk" style="background:{tint(C["teal"], 0.12)}">🚲'
        f'<div class="risk-value">{cyclists:,}</div>'
        '<div class="risk-label">cyclists seriously hurt or killed</div></div>'
        '</div>'
    )


def zone_list(counts, colors, selected=None):
    """The list of council districts beside the map, with crash counts."""
    html = '<div class="zone-list">'
    for _, row in counts.iterrows():
        number = int(row["district"])
        css_class = "zone selected" if number == selected else "zone"
        html += (f'<div class="{css_class}"><span><span class="dot" '
                 f'style="background:{colors[number]}"></span>District {number}</span>'
                 f'<span class="zone-count">{int(row["crashes"]):,}'
                 f'<small>{int(row["serious"])} serious</small></span></div>')
    show_html(html + '</div>')


def heat_legend():
    """The color ramp under the heatmap."""
    show_html('<div class="legend">Low <div class="ramp"></div> High crash density'
              '<span style="margin-left:10px">· serious and fatal crashes count extra</span></div>')


def chip(text):
    """A soft pill-shaped label, like 'District 9: 1,234 crashes'."""
    show_html(f'<span class="chip">{text}</span>')


# Road words that should stay in capitals, like "IH 35" or "US 183".
KEEP_UPPER = {"IH", "US", "SH", "FM", "RM", "SVRD", "N", "S", "E", "W", "NB", "SB", "EB", "WB"}


def nice_name(location):
    """'N LAMAR BLVD & W 38TH ST' -> 'N Lamar Blvd & W 38th St'."""
    words = []
    for word in location.split():
        if word in KEEP_UPPER:
            words.append(word)
        elif word[0].isdigit():
            words.append(word.lower())   # 38TH -> 38th
        else:
            words.append(word.capitalize())
    return " ".join(words)


def location_list(table):
    """The most dangerous locations as clean rows instead of a spreadsheet.

    `table` is the result of analysis.top_locations().
    """
    html = ""
    for rank, row in table.iterrows():
        top_three = rank <= 3
        rank_style = (f'background:{tint(C["red"], 0.12)}; color:{C["red"]}' if top_three
                      else f'background:{C["background"]}; color:{C["muted"]}')
        pill_style = (f'background:{tint(C["red"], 0.10)}; color:{C["red"]}' if top_three
                      else f'background:{C["background"]}; color:{C["text"]}')
        html += (
            f'<div class="loc"><div class="rank" style="{rank_style}">{rank}</div>'
            f'<div><div class="loc-name">{nice_name(row["Location"])}</div>'
            f'<div class="loc-sub">{int(row["Serious injuries"])} serious injuries · '
            f'{int(row["Deaths"])} deaths</div></div>'
            f'<div class="loc-pill" style="{pill_style}">{int(row["Crashes"]):,} crashes</div></div>'
        )
    show_html(html)


def style_chart(chart, height=210):
    """Make a Plotly chart match the light cards: no background, no clutter."""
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
