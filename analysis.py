# analysis.py
# Filtering, counting and ranking crashes. No web page code in here.

import pandas as pd

from places import SEVERITY_ORDER, WEEKDAYS


def miles_between(lat1, lon1, lat2, lon2):
    """Distance in miles between two points (accurate enough inside one city).

    At Austin's latitude, 1 degree north-south is about 69 miles and
    1 degree east-west is about 60 miles. Then it's the Pythagorean theorem.
    Works on single numbers or on whole pandas columns.
    """
    north_south = (lat2 - lat1) * 69
    east_west = (lon2 - lon1) * 60
    return (north_south ** 2 + east_west ** 2) ** 0.5


def filter_by_time(df, months):
    """Keep only crashes from the last `months` months of the data.

    The cutoff is moved to the start of a month, so the monthly chart
    never begins with a half-empty month.
    """
    newest = df["crash_time"].max()
    cutoff = newest - pd.DateOffset(months=months)
    cutoff = cutoff.to_period("M").to_timestamp() + pd.DateOffset(months=1)
    return df[df["crash_time"] >= cutoff]


def filter_previous_period(df, months):
    """The stretch of time just BEFORE the current time range, of the same length.

    Used to compare: "crashes this year vs. the year before".
    Returns None when the data doesn't go back far enough.
    """
    current = filter_by_time(df, months)
    start = current["crash_time"].min().normalize()  # first day of the current range
    length = df["crash_time"].max() - start         # how long the current range is
    previous_start = start - length
    if df["crash_time"].min() > previous_start + pd.Timedelta(days=7):
        return None  # we don't have that much history
    return df[(df["crash_time"] >= previous_start) & (df["crash_time"] < start)]


def percent_change(new, old):
    """How much a number went up or down, in percent. None if old is 0."""
    if old == 0:
        return None
    return (new - old) / old * 100


def search_street(df, text):
    """Find crashes whose location contains the text (any capitalization)."""
    text = text.strip()
    if text == "":
        return df.iloc[0:0]  # an empty table with the same columns
    matches = df["location"].str.contains(text, case=False, na=False, regex=False)
    return df[matches]


def summarize(df):
    """The numbers for the top-of-page cards, in a dictionary."""
    summary = {
        "crashes": len(df),
        "serious": int(df["sus_serious_injry_cnt"].sum()),
        "deaths": int(df["death_cnt"].sum()),
        "worst_location": "None",
        "worst_count": 0,
    }
    if len(df) > 0:
        counts = df["location"].value_counts()
        summary["worst_location"] = counts.index[0]
        summary["worst_count"] = int(counts.iloc[0])
    return summary


def top_locations(df, n=10):
    """The n locations with the most crashes, with injury and death totals."""
    table = (
        df.groupby("location")
        .agg(
            crashes=("location", "size"),
            serious_injuries=("sus_serious_injry_cnt", "sum"),
            deaths=("death_cnt", "sum"),
        )
        .sort_values("crashes", ascending=False)
        .head(n)
        .reset_index()
    )
    table.index = range(1, len(table) + 1)  # rank 1, 2, 3...
    return table.rename(columns={
        "location": "Location",
        "crashes": "Crashes",
        "serious_injuries": "Serious injuries",
        "deaths": "Deaths",
    })


def crashes_by_hour(df):
    """Count crashes for each hour of the day, 0 (midnight) to 23 (11 PM).

    Written with a plain loop and a dictionary on purpose, to show what
    the pandas shortcut does:  df["hour"].value_counts().sort_index()
    """
    counts = {}
    for hour in range(24):
        counts[hour] = 0  # start every hour at zero
    for hour in df["hour"]:
        counts[int(hour)] += 1
    return pd.DataFrame({"Hour": list(counts.keys()), "Crashes": list(counts.values())})


def weekly_totals(df, column=None, max_bars=52):
    """Totals per week, for the small bar charts inside the number cards.

    column=None counts crashes; otherwise it adds up that column.
    Long time ranges are grouped into bigger chunks so there are never too many bars.
    """
    weeks = df.set_index("crash_time").resample("W")
    totals = weeks.size() if column is None else weeks[column].sum()
    totals = totals.to_list()
    chunk = max(1, -(-len(totals) // max_bars))  # round up
    return [sum(totals[i:i + chunk]) for i in range(0, len(totals), chunk)]


def district_counts(df):
    """Crashes and serious-or-fatal crashes in each council district, most first."""
    in_districts = df[df["district"] > 0]
    table = (
        in_districts.groupby("district")
        .agg(crashes=("district", "size"),
             serious=("severity", lambda s: s.isin(["Fatal", "Serious injury"]).sum()))
        .sort_values("crashes", ascending=False)
        .reset_index()
    )
    return table


def crashes_by_weekday(df):
    """Count crashes for each day of the week, Monday first."""
    counts = df["weekday"].value_counts().reindex(WEEKDAYS, fill_value=0)
    return pd.DataFrame({"Day": WEEKDAYS, "Crashes": counts.values})


def crashes_by_month(df):
    """Count crashes for each month."""
    counts = df.groupby("month").size().reset_index(name="Crashes")
    return counts.rename(columns={"month": "Month"})


def severity_counts(df):
    """Count crashes at each severity level, worst first."""
    counts = df["severity"].value_counts().reindex(SEVERITY_ORDER, fill_value=0)
    return pd.DataFrame({"Severity": SEVERITY_ORDER, "Crashes": counts.values})


def hour_weekday_table(df):
    """A grid of crash counts: one row per weekday, one column per hour."""
    table = pd.crosstab(df["weekday"], df["hour"])
    return table.reindex(index=WEEKDAYS, columns=range(24), fill_value=0)


def hour_label(hour):
    """Turn 0-23 into a friendly label like '5 PM'."""
    if hour == 0:
        return "midnight"
    elif hour < 12:
        return f"{hour} AM"
    elif hour == 12:
        return "noon"
    else:
        return f"{hour - 12} PM"
