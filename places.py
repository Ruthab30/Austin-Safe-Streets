# places.py
# Dictionaries the rest of the app looks things up in.

# Austin places people can pick to zoom the map in on.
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

# Where the map starts when showing all of Austin.
AUSTIN_CENTER = (30.285, -97.735)

# The radius choices, in miles.
RADIUS_CHOICES = [0.5, 1.0, 2.0]

# Time range choices: label shown to the user -> number of months.
TIME_RANGES = {
    "3 months": 3,
    "12 months": 12,
    "2 years": 24,
}

# The four severity levels, worst first.
SEVERITY_ORDER = ["Fatal", "Serious injury", "Injury", "No injury"]

# The app's color palette (dark dashboard style).
COLORS = {
    "background": "#0B0B0F",
    "card": "#1C1C22",
    "purple": "#7B4DFF",
    "lavender": "#CDB8FF",
    "lime": "#C6F432",
    "pink": "#FF4D6D",
    "text": "#F5F5F7",
    "muted": "#9A9AA5",
    "grid": "#2A2A33",
}

# One color per severity, from calm (lavender) to alarming (pink).
SEVERITY_COLORS = {
    "Fatal": COLORS["pink"],
    "Serious injury": COLORS["lime"],
    "Injury": COLORS["purple"],
    "No injury": COLORS["lavender"],
}

# Days of the week in calendar order (so charts don't sort them alphabetically).
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
