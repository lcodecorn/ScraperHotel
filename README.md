# 1rst_Kayak — Hotel Finder with Live Weather

A Python project that scrapes hotel for French destinations and provides a Streamlit app to browse hotels and view live weather. Data is stored in CSV and can be explored in Jupyter notebooks.

---

## Project structure

```
Kayak/
├── README.md
├── Data/
│   ├── all_hotels.csv      # Scraped hotel data (all cities)
│   └── cities.csv          # City list with coordinates (lat, lon)
├── Notebooks/
│   ├── explo.ipynb         # Exploration & visualisation (cities, plotly)
│   ├── explo2.ipynb        # Additional exploration
│   └── cities.csv          # Copy of city list for notebooks
└── src/
    ├── app.py           # Main Streamlit app (Hotel Finder + Weather)
    ├── unactive_scraper_app.py   # Selenium scraper (unactive because you'll need to find the website and the selectors)
    └── unactive_scraper1.py         # Standalone Selenium scraper (unactive because you'll need to find the website and the selectors)
```

---

## Features

- **Scraping**: Headless Chrome (Selenium) scrapes for hotels by city: name, rating, review count, URL. Optional filters (e.g. “Hotels only”).
- **Streamlit app**: Browse scraped hotels, filter by city, see live weather (Open-Meteo) and city coordinates (Nominatim). Trigger scraping for a new city from the app.
- **Data**: `Data/all_hotels.csv` holds `global_index`, `city`, `nom_hotel`, `note`, `nombre_avis`, `recommended_units_text`, `url`. `Data/cities.csv` holds `city`, `lat`, `lon` for French destinations.
- **Notebooks**: Exploratory analysis and visualisation (e.g. Plotly) using `cities.csv` and related data.

---

## Requirements

- **Python** 3.8+
- **Chrome** (browser) for Selenium
- **ChromeDriver** (or use `webdriver-manager` for automatic driver management)

### Python dependencies (install with pip)

```text
streamlit
pandas
requests
selenium
webdriver-manager
```

Optional for notebooks: `plotly`, `jupyter`, `notebook`.

---

## Setup

1. **Clone or copy** the `Kayak1` folder.

2. **Install dependencies** (from the project root or `Kayak1`):

   ```bash
   pip install streamlit pandas requests selenium webdriver-manager
   ```

3. **Data paths**: The app uses:
   - Scraper: `src/scraper_optimized.py`
   - CSV: `Data/all_hotels.csv`
   - Cities: `Data/cities.csv` (used by scraper/notebooks)

   In `app2_fixed.py`, `DATA_DIR` is set to an absolute path. If you move the project, update:

   ```python
   DATA_DIR = r'c:\Users\souri\Desktop\Kayak\Kayak1\Data'
   ```

   to your own path (or make it relative to the script).

---

## Running the app

From the `Kayak1` folder (or from `src` with adjusted paths):

```bash
streamlit run src/app.py
```

Then open the URL shown in the terminal (e.g. `http://localhost:8501`).

- **Sidebar**: File locations, number of hotels, breakdown by city.
- **Main view**: Load existing hotel data, filter by city, see weather for the selected city (Open-Meteo + Nominatim). Option to run the scraper for a new city (writes/updates `Data/all_hotels.csv`).

---

## Running the scraper

The app runs the scraper when you request data for a new city. You can also run it from the command line (example for one city and a specific CSV):

```bash
python src/active_scraper_app.py "Paris" "Data/all_hotels.csv"
```

(Exact usage may depend on how `active_scraper_app.py` parses arguments and paths; check its `if __name__ == "__main__"` block.)

- **Chrome**: Must be installed; the scraper uses headless Chrome.
- **webdriver-manager**: Recommended so ChromeDriver is fetched automatically:

  ```bash
  pip install webdriver-manager
  ```

---

## Data files

| File               | Description |
|--------------------|-------------|
| `Data/cities.csv`  | City names and coordinates (`city`, `lat`, `lon`) for French destinations. |
| `Data/all_hotels.csv` | Scraped hotels: `global_index`, `city`, `nom_hotel`, `note`, `nombre_avis`, `recommended_units_text`, `url`. |

---

## External APIs (no keys required in the app)

- **Open-Meteo**: Current weather (temperature, humidity, wind, precipitation, weather code) for the selected city.
- **OpenStreetMap Nominatim**: Resolves city name to coordinates and display name when needed for weather.

---

## Notebooks

- **Notebooks/explo.ipynb**: Loads `cities.csv`, uses `requests`, `pandas`, `plotly` for exploration and maps/tables.
- **Notebooks/explo2.ipynb**: Extra exploration; may assume `Notebooks/cities.csv` or similar.

Run Jupyter from the project root or `Notebooks`:

```bash
pip install jupyter plotly
jupyter notebook
```

---

## Script roles

| Script                   | Role |
|--------------------------|------|
| `app2_fixed.py`          | Main Streamlit UI: load/filter hotels, show weather, trigger scraper. |
| `active_scraper_app.py`  | Selenium scraper used by the app; performance-oriented (e.g. fewer images, shorter waits). |
| `active_scraper1.py`     | Standalone scraper; handles popups, search, filters, and CSV output. |

---

## Notes

- Scraping depends on HTML structure; if the site changes, selectors in the scrapers may need updates.
- The app caches hotel data briefly (`ttl=10` s) and clears cache after a successful scrape so new data appears.
- Respect terms of use and robots.txt; use reasonable delays and avoid overloading the site.
- This project is purely for educative purposes if you want copy that project you'll need to find the selector yourself.

---

## License

Use and modify as needed for personal or educational use. Ensure compliance and any third-party API terms when scraping or calling external services.
