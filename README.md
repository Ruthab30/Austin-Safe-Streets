# 🚦 Austin Safe Streets

See where, when and how traffic crashes happen in Austin, using real crash data from the City of Austin.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

| File | What it does |
| --- | --- |
| `app.py` | The web page: sidebar, cards, tabs, charts, map |
| `data.py` | Downloads the City's crash data, cleans it, saves a backup copy |
| `analysis.py` | Filtering, counting and ranking crashes |
| `places.py` | Dictionaries: Austin places, colors, time ranges |
| `.streamlit/config.toml` | Dark theme |
| `crashes_backup.csv` | Created on the first run; used if the City data can't be reached |

## Data

[Austin Crash Report Data – Crash Level Records](https://data.austintexas.gov/d/y2wy-tgr5), City of Austin Open Data Portal. No API key needed.
