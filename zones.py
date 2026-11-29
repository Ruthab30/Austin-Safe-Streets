# zones.py
# Austin's 10 City Council districts: downloading their shapes,
# and working out which district each crash happened in.

import json
import os

import numpy as np
import requests

# The City's official district boundaries (no API key needed).
DISTRICTS_URL = "https://data.austintexas.gov/resource/w3v2-cj58.json"
DISTRICTS_FILE = "districts_backup.json"


def load_districts():
    """Return a list of districts: [{"number": 1, "polygons": [...]}, ...].

    Each district's shape is a list of polygons, and each polygon is a list
    of rings (outlines). Each ring is a list of [longitude, latitude] points.
    Uses the saved copy if we have one; otherwise downloads and saves it.
    """
    if os.path.exists(DISTRICTS_FILE):
        with open(DISTRICTS_FILE) as file:
            return json.load(file)

    settings = {"$select": "district_number, the_geom", "$order": "district_number"}
    response = requests.get(DISTRICTS_URL, params=settings, timeout=60)
    response.raise_for_status()

    districts = []
    for row in response.json():
        shape = row["the_geom"]
        polygons = shape["coordinates"]
        if shape["type"] == "Polygon":  # just one piece: wrap it in a list
            polygons = [polygons]
        districts.append({"number": int(row["district_number"]), "polygons": polygons})

    with open(DISTRICTS_FILE, "w") as file:
        json.dump(districts, file)
    return districts


def points_in_ring(lons, lats, ring):
    """For many points at once: True for each point inside one ring (outline).

    The "ray casting" trick: imagine a line from each point going right.
    Every time it crosses an edge of the shape, flip inside/outside.
    An odd number of crossings means the point is inside.
    """
    inside = np.zeros(len(lons), dtype=bool)
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        crosses = (y1 > lats) != (y2 > lats)          # edge spans the point's height
        with np.errstate(divide="ignore", invalid="ignore"):
            edge_x = x1 + (lats - y1) * (x2 - x1) / (y2 - y1)  # where the edge is at that height
        inside ^= crosses & (lons < edge_x)            # ^= means "flip"
    return inside


def assign_districts(df, districts):
    """Add a 'district' column: the district number each crash is in (0 = none)."""
    lons = df["longitude"].to_numpy()
    lats = df["latitude"].to_numpy()
    result = np.zeros(len(df), dtype=int)
    for district in districts:
        in_district = np.zeros(len(df), dtype=bool)
        for polygon in district["polygons"]:
            in_polygon = np.zeros(len(df), dtype=bool)
            for ring in polygon:  # the outline, plus any holes (holes flip back to outside)
                in_polygon ^= points_in_ring(lons, lats, ring)
            in_district |= in_polygon
        result[in_district & (result == 0)] = district["number"]
    df = df.copy()
    df["district"] = result
    return df


def add_districts(df):
    """Make sure the crash table has a 'district' column, even if offline."""
    if "district" in df.columns:
        return df
    try:
        return assign_districts(df, load_districts())
    except Exception:
        df = df.copy()
        df["district"] = 0  # couldn't get the districts: the app still works without them
        return df


def district_centers(districts):
    """A label position for each district: the middle of its biggest piece."""
    centers = {}
    for district in districts:
        biggest = max(district["polygons"], key=lambda polygon: len(polygon[0]))
        outline = np.array(biggest[0])
        centers[district["number"]] = (float(outline[:, 0].mean()), float(outline[:, 1].mean()))
    return centers


def district_bounds(district):
    """The west, south, east and north edges of one district."""
    points = np.array([point for polygon in district["polygons"] for point in polygon[0]])
    return points[:, 0].min(), points[:, 1].min(), points[:, 0].max(), points[:, 1].max()
