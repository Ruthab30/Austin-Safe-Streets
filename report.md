## 1. Introduction

We chose **Austin Safe Streets** because traffic safety is relevant to everyday life, uses real municipal open data, and provides practical value to students when exploring areas near campus. Raw crash datasets are large and difficult to interpret quickly, so we built an interactive Python web application using Streamlit and Plotly that shows when, where, and how crashes happen across Austin using selectable time windows, landmarks, radius distances, and street-name searches.

## 2. Previous Work

Public portals such as the City of Austin's **Vision Zero Viewer** and Texas Department of Transportation (TxDOT) crash reports provide official traffic safety records, but broad civic tools can feel heavy for quick everyday checks. Building on the City of Austin Crash Report dataset (`y2wy-tgr5`), our project offers a focused dashboard tailored to radius checks around specific places, hourly and weekday crash patterns, and fast street lookups.

## 3. Methodology

### Modular Architecture & Data Pipeline

The application divides ingestion, constants, analytics, and UI across four Python files:

- **Configuration & Constants (`places.py`):** Defines `PLACES` (12 Austin locations mapped to approximate `(latitude, longitude)` coordinate tuples, including campus areas), `RADIUS_CHOICES` (`[0.5, 1.0, 2.0]` miles), `TIME_RANGES` (`Last 3 months`: 3, `Last 12 months`: 12, `Last 2 years`: 24), `SEVERITY_ORDER`, `SEVERITY_COLORS` (hex colors from `"Fatal"` to `"No injury"`), and `WEEKDAYS` (Monday through Sunday in calendar order).
- **Data Ingestion, Cleaning & Fallback (`data.py`):** `load_crashes()` queries the City of Austin Socrata JSON API (`y2wy-tgr5`) for the past 730 days (`is_deleted = false`) with explicit `$select` columns and `"$limit": 200000` to bypass the default 1,000-row limit. `clean_crashes()` parses timestamps (`hour`, `weekday`, `month`), converts numeric fields (`fillna(0)`), filters coordinates within Austin bounds (`latitude` 29.9–30.7, `longitude` -98.2–-97.3), builds a unified `location` label, assigns worst-outcome `severity` and `color`, and adds `pedestrian_hurt` and `cyclist_hurt` flags. `load_with_backup()` refreshes `crashes_backup.csv` on live success and falls back to the local CSV if the live request fails.
- **Filtering, Aggregation & UI (`analysis.py`, `app.py`):** `filter_by_time()` filters relative to the newest timestamp via `pd.DateOffset(months=months)`. `filter_by_area()` computes approximate distances in miles via `miles_between()` (scaling latitude differences by 69 miles/degree and longitude differences by 60 miles/degree for Austin's latitude, then applying the Pythagorean theorem). `search_street()`, `summarize()`, `top_locations()`, `crashes_by_hour()`, `crashes_by_weekday()`, `crashes_by_month()`, and `hour_weekday_table()` (`pd.crosstab`) supply the five tabs in `app.py` (**Overview**, **Area explorer**, **When**, **Street search**, **About**), backed by `@st.cache_data` with a 6-hour TTL.

### Data Structures & GenAI Usage

The codebase uses **pandas DataFrames** for filtering, grouping, and cross-tabulation, **Python dictionaries** for lookups (`PLACES`, `TIME_RANGES`, `SEVERITY_COLORS`), summary metrics (`summarize`), and hourly counts (`crashes_by_hour`), **lists and tuples** for ordered choices, categories, and coordinates, and a **CSV backup file** (`crashes_backup.csv`) for offline resilience. We used **Claude** as a Generative AI assistant to help draft initial UI and helper code, then organized the modules, added API pagination limit handling, coordinate bounds and CSV backup fallback logic, and customized the area, time, and street views.

## 4. Results

The web application presents summary metric cards at the top alongside interactive visualizations across five tabs (**Overview**, **Area explorer**, **When**, **Street search**, and **About**), showing monthly trend charts, severity bar charts, top crash location tables, radius maps, hourly and weekday bar charts, day-by-hour heatmaps, and street-level collision breakdowns. In working with the dataset, we mainly kept recent crash-reporting lag and occasional missing location or field values in mind.

<!-- Insert app screenshots below -->

## 5. Conclusion

**Austin Safe Streets** turns public crash data into a practical, easy-to-use tool for checking local road safety, including routes relevant to students. By combining automated API loading, cleaning and backup fallback, clear data structures, and interactive charts in Python, the project fulfills our goal of building a useful real-world application.
