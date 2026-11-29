# places.py
# Settings and color dictionaries the rest of the app looks things up in.

# Where the map starts when showing all of Austin.
AUSTIN_CENTER = (30.290, -97.745)

# Time range choices: label shown to the user -> number of months.
TIME_RANGES = {
    "3 months": 3,
    "12 months": 12,
    "2 years": 24,
}

# The four severity levels, worst first.
SEVERITY_ORDER = ["Fatal", "Serious injury", "Injury", "No injury"]

# The app's color palette (light, minimal dashboard style).
COLORS = {
    "background": "#F4F4F2",
    "card": "#FFFFFF",
    "border": "#ECECE8",
    "text": "#1A1A1A",
    "muted": "#8A8A86",
    "grid": "#EFEFEC",
    "red": "#E5484D",
    "orange": "#F76B15",
    "amber": "#F5A524",
    "teal": "#12A5B8",
    "green": "#30A46C",
    "gray": "#D6D6D2",
}

# One color per severity, from calm (gray) to alarming (red).
SEVERITY_COLORS = {
    "Fatal": COLORS["red"],
    "Serious injury": COLORS["orange"],
    "Injury": COLORS["amber"],
    "No injury": COLORS["gray"],
}

# How much each crash counts on the heatmap: worse crashes glow hotter.
SEVERITY_WEIGHTS = {
    "Fatal": 10,
    "Serious injury": 5,
    "Injury": 2,
    "No injury": 1,
}

# One outline color per City Council district (1 to 10).
DISTRICT_COLORS = {
    1: "#8E4EC6",   # purple
    2: "#30A46C",   # green
    3: "#E2B203",   # yellow
    4: "#F76B15",   # orange
    5: "#0090FF",   # blue
    6: "#12A594",   # teal
    7: "#3E63DD",   # indigo
    8: "#D6409F",   # pink
    9: "#E5484D",   # red
    10: "#8D6E63",  # brown
}

# Days of the week in calendar order (so charts don't sort them alphabetically).
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
