import requests
from bs4 import BeautifulSoup
import pandas as pd
import re


def scrape_categories():
    """Fetch all available book categories from the website."""
    categories = []
    base_url = "https://books.toscrape.com/"
    response = requests.get(base_url)
    soup = BeautifulSoup(response.text, "html.parser")

    ul_nav = soup.find("ul", class_="nav nav-list")
    a_tags = ul_nav.find_all("a")
    text_pattern = re.compile(r"\s*([^\n\t]+?)\s*$", re.MULTILINE)

    for a_tag in a_tags:
        text_match = text_pattern.search(a_tag.text)
        if text_match:
            categories.append(text_match.group(1))

    categories.pop(0)  # Remove the top-level "Books" entry
    return categories


def scrape_books_from_page(soup, category):
    """Parse all book entries from a single page of results."""
    book_list = soup.find_all("li", class_="col-xs-6 col-sm-4 col-md-3 col-lg-3")
    books = []

    for book in book_list:
        try:
            title_tag = book.find("h3").find("a")
            title = re.search(r'title="([^"]*)"', str(title_tag)).group(1)

            price_tag = book.find("p", class_="price_color")
            price = re.search(r"£([\d.]+)", str(price_tag)).group(0)

            # Fix: read rating from the current `book`, not always `book_list[0]`
            star_rating = book.find("p", class_="star-rating")
            rating = re.search(r'"star-rating\s(.*)"', str(star_rating)).group(1)

            books.append({
                "title": title,
                "price": price,
                "rating": rating,
                "category": category,
            })
        except Exception as e:
            print(f"Error parsing book in category '{category}': {e}")
            continue

    return books


def scrape(categories):
    """
    Scrape books for each given category (up to MAX_PAGES pages each).

    Categories are mapped to their index on the site by their position in
    `available_categories` in app.py (starting at index 2, matching the
    site's URL scheme).
    """
    MAX_PAGES = 6
    all_books = []

    # The site's URL index for each category starts at 2 and increments
    # in the order they appear on the site's nav list.
    for index, category in enumerate(categories, start=2):
        for page in range(1, MAX_PAGES + 1):
            slug = category.lower().replace(" ", "-")
            if page == 1:
                page_url = f"https://books.toscrape.com/catalogue/category/books/{slug}_{index}/index.html"
            else:
                page_url = f"https://books.toscrape.com/catalogue/category/books/{slug}_{index}/page-{page}.html"

            response = requests.get(page_url)
            if response.status_code == 404:
                break

            soup = BeautifulSoup(response.text, "html.parser")
            page_books = scrape_books_from_page(soup, category)

            if not page_books:
                break

            all_books.extend(page_books)

    return all_books


def clean_data(df):
    """Convert raw scraped strings into typed columns."""
    df["price"] = pd.to_numeric(df["price"].str.replace("£", "", regex=False))

    rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    df["rating"] = df["rating"].map(rating_map)

    df["category"] = df["category"].astype("string")
    df["title"] = df["title"].astype("string")

    return df
