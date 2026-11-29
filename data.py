# data.py
# Downloading the crash data from the City of Austin, cleaning it,
# and keeping a backup copy for when the internet is down.

import io
import os
from datetime import datetime, timedelta

import pandas as pd
import requests

from places import SEVERITY_COLORS, SEVERITY_WEIGHTS
from zones import add_districts

# The City of Austin crash dataset (one row per crash). No API key needed.
# We ask for CSV instead of JSON: it's a smaller download and faster to read.
URL = "https://data.austintexas.gov/resource/y2wy-tgr5.csv"

# The file we save a copy of the data to, and a file that remembers when.
BACKUP_FILE = "crashes_backup.csv"
TIME_FILE = "last_download.txt"

# Reuse the saved copy if it's newer than this. The City only adds new
# crash reports about once a day, so downloading more often wastes time.
FRESH_HOURS = 12

# The only columns we ask the API for (the dataset has about 45).
COLUMNS = [
    "crash_timestamp_ct",
    "latitude",
    "longitude",
    "address_display",
    "rpt_street_name",
    "crash_speed_limit",
    "collsn_desc",
    "units_involved",
    "tot_injry_cnt",
    "sus_serious_injry_cnt",
    "death_cnt",
    "pedestrian_serious_injury_count",
    "pedestrian_death_count",
    "bicycle_serious_injury_count",
    "bicycle_death_count",
]

# Columns that hold numbers (the API sends them as text).
NUMBER_COLUMNS = [
    "crash_speed_limit",
    "tot_injry_cnt",
    "sus_serious_injry_cnt",
    "death_cnt",
    "pedestrian_serious_injury_count",
    "pedestrian_death_count",
    "bicycle_serious_injury_count",
    "bicycle_death_count",
]


def load_crashes():
    """Download the last 2 years of Austin crashes from the City's API."""
    two_years_ago = datetime.now() - timedelta(days=730)
    start = two_years_ago.strftime("%Y-%m-%dT00:00:00")

    settings = {
        "$select": ", ".join(COLUMNS),
        "$where": f"crash_timestamp_ct > '{start}' AND is_deleted = false",
        "$limit": 200000,  # without this the API only sends 1,000 rows
    }
    response = requests.get(URL, params=settings, timeout=90)
    response.raise_for_status()  # stop here if the API sent an error
    return pd.read_csv(io.StringIO(response.text))


def get_severity(row):
    """Return the worst outcome of one crash, as a word."""
    if row["death_cnt"] > 0:
        return "Fatal"
    elif row["sus_serious_injry_cnt"] > 0:
        return "Serious injury"
    elif row["tot_injry_cnt"] > 0:
        return "Injury"
    else:
        return "No injury"


def clean_crashes(df):
    """Fix the data types, drop unusable rows, and add helper columns."""
    df = df.copy()

    # Make sure every column we use exists (missing ones become blank).
    for column in COLUMNS:
        if column not in df.columns:
            df[column] = None

    # Text -> dates, and pull out the parts the charts need.
    df["crash_time"] = pd.to_datetime(df["crash_timestamp_ct"], errors="coerce")
    df = df.dropna(subset=["crash_time"])
    df["hour"] = df["crash_time"].dt.hour
    df["weekday"] = df["crash_time"].dt.day_name()
    df["month"] = df["crash_time"].dt.to_period("M").dt.to_timestamp()

    # Text -> numbers. Anything that isn't a number becomes 0.
    for column in NUMBER_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    # Locations: drop rows without coordinates or outside the Austin area.
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"])
    df = df[df["latitude"].between(29.9, 30.7) & df["longitude"].between(-98.2, -97.3)]

    # One readable location name per crash.
    df["location"] = df["address_display"].fillna(df["rpt_street_name"])
    df["location"] = df["location"].fillna("Unknown location").astype(str).str.strip()

    # Severity word and its map color.
    df["severity"] = df.apply(get_severity, axis=1)
    df["color"] = df["severity"].map(SEVERITY_COLORS)
    df["weight"] = df["severity"].map(SEVERITY_WEIGHTS)  # how hot it glows on the heatmap

    # True/False: was a pedestrian or cyclist seriously hurt or killed?
    df["pedestrian_hurt"] = (df["pedestrian_serious_injury_count"] + df["pedestrian_death_count"]) > 0
    df["cyclist_hurt"] = (df["bicycle_serious_injury_count"] + df["bicycle_death_count"]) > 0

    return df.reset_index(drop=True)


def save_backup(df):
    """Save the cleaned table, and write down the time we downloaded it."""
    df.to_csv(BACKUP_FILE, index=False)
    with open(TIME_FILE, "w") as file:
        file.write(datetime.now().isoformat())


def read_backup():
    """Read the saved table and fix the column types CSV files lose."""
    df = pd.read_csv(BACKUP_FILE)
    df["crash_time"] = pd.to_datetime(df["crash_time"])
    df["month"] = pd.to_datetime(df["month"])
    df["location"] = df["location"].astype(str)
    if "weight" not in df.columns:  # backups made by older versions of the app
        df["weight"] = df["severity"].map(SEVERITY_WEIGHTS)
    return df


def backup_is_fresh():
    """True if we downloaded the data less than FRESH_HOURS hours ago."""
    if not (os.path.exists(BACKUP_FILE) and os.path.exists(TIME_FILE)):
        return False
    try:
        with open(TIME_FILE) as file:
            saved_time = datetime.fromisoformat(file.read().strip())
        age = datetime.now() - saved_time
        return age < timedelta(hours=FRESH_HOURS)
    except (ValueError, TypeError):
        return False  # the time file is damaged: treat the copy as old


def load_with_backup(force_refresh=False):
    """Get the crash data the fastest way that works.

    1. If the saved copy is recent, use it (instant, no download).
    2. Otherwise download fresh data from the City and save a new copy.
    3. If the download fails, fall back to the saved copy, even if it's old.

    Returns the cleaned table and a word saying where it came from.
    """
    if not force_refresh and backup_is_fresh():
        return add_districts(read_backup()), "saved"
    try:
        df = add_districts(clean_crashes(load_crashes()))
        save_backup(df)
        return df, "live"
    except Exception:
        if os.path.exists(BACKUP_FILE):
            return add_districts(read_backup()), "backup"
        raise  # no internet AND no backup: nothing we can do
