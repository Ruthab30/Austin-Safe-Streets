# places.py
# Dictionaries the rest of the app looks things up in.

# Austin places people can pick in the sidebar.
# Each name points to a (latitude, longitude) tuple.
# These coordinates are approximate: double-check any you change on Google Maps.
PLACES = {
    "UT Austin campus (UT Tower)": (30.2862, -97.7394),
    "Downtown (Congress Ave & 6th St)": (30.2686, -97.7428),
    "South Congress (SoCo)": (30.2500, -97.7494),
    "Zilker Park": (30.2669, -97.7729),
    "East Austin (E 6th St)": (30.2627, -97.7240),
    "East Riverside": (30.2380, -97.7230),
    "Hyde Park": (30.3060, -97.7290),
    "Mueller": (30.2985, -97.7050),
    "St. Edward's University": (30.2290, -97.7540),
    "North Lamar & Rundberg": (30.3570, -97.6960),
    "The Domain": (30.4021, -97.7253),
    "Austin airport (AUS)": (30.1975, -97.6664),
}

# The radius choices, in miles.
RADIUS_CHOICES = [0.5, 1.0, 2.0]

# Time range choices: label shown to the user -> number of months.
TIME_RANGES = {
    "Last 3 months": 3,
    "Last 12 months": 12,
    "Last 2 years": 24,
}

# The four severity levels, worst first.
SEVERITY_ORDER = ["Fatal", "Serious injury", "Injury", "No injury"]

# One color per severity. Red always means the worst outcome.
SEVERITY_COLORS = {
    "Fatal": "#FF4B4B",
    "Serious injury": "#FF8C42",
    "Injury": "#FFD166",
    "No injury": "#6C7A89",
}

# Days of the week in calendar order (so charts don't sort them alphabetically).
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
