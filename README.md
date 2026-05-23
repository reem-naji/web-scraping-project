# 📚 Books to Scrape — Web Scraping & Analysis Dashboard

A web scraping project that collects book data from [books.toscrape.com](https://books.toscrape.com) and presents it through an interactive Streamlit dashboard with multiple visualisations.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-scraping-green)

---

## Features

- **Category-level scraping** — pick any combination of the 50 available genres and scrape on demand
- **Automatic data cleaning** — prices converted to floats, star-rating words mapped to integers
- **Live metrics** — total books, category count, average rating and average price update instantly after each scrape
- **Five charts** out of the box:
  - Stacked bar: top-5 categories broken down by star rating
  - Bar chart: overall rating distribution
  - Horizontal bar: average price per category
  - Histogram + KDE: price distribution
  - Horizontal bar: number of books per category

---

## Project Structure

```
.
├── app.py                  # Streamlit dashboard
├── scraper.py              # Scraping & data-cleaning logic
├── books_scraping.ipynb    # Exploratory notebook (scraping walkthrough)
├── requirements.txt
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/books-scraping.git
cd books-scraping
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.  
Select one or more categories from the dropdown and click **Scrape Books** — the charts populate automatically once the scrape finishes.

---

## How It Works

1. **`scraper.py`** sends HTTP requests to `books.toscrape.com`, parses the HTML with BeautifulSoup, and extracts the title, price, star rating, and category for each book (up to 6 pages per category).
2. **`clean_data()`** strips the `£` symbol, converts prices to `float`, maps rating words (`One`–`Five`) to integers (`1`–`5`), and casts string columns to the pandas `string` dtype.
3. **`app.py`** stores the resulting DataFrame in Streamlit's session state so it persists across reruns, then renders the metrics and Altair/Matplotlib/Seaborn charts.

The full step-by-step exploration that led to this implementation is documented in **`books_scraping.ipynb`**.

---

## Tech Stack

| Library | Purpose |
|---|---|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `pandas` | Data manipulation |
| `streamlit` | Interactive dashboard |
| `altair` | Declarative charts |
| `matplotlib` / `seaborn` | Statistical plots |

---

## Notes

- The target site (`books.toscrape.com`) is a sandbox built for scraping practice — no rate-limiting or `robots.txt` restrictions apply.
- The scraper uses the site's URL index scheme (`travel_2`, `mystery_3`, …) so the category order in `AVAILABLE_CATEGORIES` must stay in sync with the site's navigation list.
