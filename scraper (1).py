"""Respectful Web Scraper: scrapes the fictional EdVyro practice bookshop."""
import csv
import re
import sys
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

URL = "https://edvyro.in/datasets/source-materials/book-catalogue-practice"
ROBOTS_URL = "https://edvyro.in/robots.txt"
HEADERS = {"User-Agent": "RespectfulWebScraper/1.0 (student learning project)"}
TIMEOUT = 10  # seconds
EXPECTED_BOOKS = 30
COLUMNS = ["Title", "Author", "Category", "Price", "Rating",
           "Stock_Status", "Page_Count"]


def check_robots():
    """Stop if robots.txt does not allow us to read the page."""
    response = requests.get(ROBOTS_URL, headers=HEADERS, timeout=TIMEOUT)
    if response.status_code == 404:
        return  # no robots.txt file means there are no rules
    check_status(response)
    rules = RobotFileParser()
    rules.parse(response.text.splitlines())
    if not rules.can_fetch(HEADERS["User-Agent"], URL):
        raise PermissionError("robots.txt does not allow scraping this page.")


def check_status(response):
    """Accept only status 200 (OK)."""
    if response.status_code != 200:
        raise ValueError(f"Bad status code {response.status_code} from {response.url}")


def fetch_page():
    """Download the catalogue page once."""
    response = requests.get(URL, headers=HEADERS, timeout=TIMEOUT)
    check_status(response)
    response.encoding = "utf-8"  # keeps the rupee and star symbols readable
    return response.text


def parse_html(html):
    return BeautifulSoup(html, "html.parser")


def get_book_lines(heading):
    """Collect the pieces of text between this book title and the next one."""
    lines = []
    for text in heading.find_all_next(string=True):
        parent = text.find_parent("h3")
        if parent is heading:
            continue  # this is the title itself
        if parent is not None:
            break  # we reached the next book
        if text.strip():
            lines.append(text.strip())
    return lines


def get_page_count(lines):
    """Return the page count, or an empty string if the book has none."""
    for line in lines:
        match = re.fullmatch(r"(\d+)\s*pages", line)
        if match:
            return int(match.group(1))
    return ""


def extract_book(heading):
    """Turn one book's text into a dictionary."""
    title = heading.get_text(strip=True)
    lines = get_book_lines(heading)
    try:
        # The "by" word and the name may or may not be in the same tag
        start = next(i for i, x in enumerate(lines) if x == "by" or x.startswith("by "))
        if lines[start] == "by":
            author, category = lines[start + 1], lines[start + 2]
        else:
            author, category = lines[start][3:].strip(), lines[start + 1]
        price_text = next(x for x in lines if x.startswith("₹"))
        stars = next(x for x in lines if "★" in x or "☆" in x)
        stock = next(x for x in lines if x in ("In stock", "Out of stock"))
    except (StopIteration, IndexError):
        raise ValueError(f"Missing information for book: {title}")
    rating = stars.count("★")
    if not 1 <= rating <= 5:
        raise ValueError(f"Invalid rating for book: {title}")
    return {
        "Title": title,
        "Author": author,
        "Category": category,
        "Price": int(price_text.replace("₹", "").replace(",", "")),
        "Rating": rating,
        "Stock_Status": stock,
        "Page_Count": get_page_count(lines),
    }


def extract_books(soup):
    books = [extract_book(h) for h in soup.find_all("h3")]
    if len(books) != EXPECTED_BOOKS:
        raise ValueError(f"Expected {EXPECTED_BOOKS} books, found {len(books)}.")
    return books


def save_to_csv(books, filename="books.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(books)


def average_price_by_category(books):
    prices = {}
    for book in books:
        prices.setdefault(book["Category"], []).append(book["Price"])
    return {name: sum(p) / len(p) for name, p in sorted(prices.items())}


def top_five_in_stock(books):
    """Highest rating first. Books with equal ratings keep catalogue order."""
    in_stock = [b for b in books if b["Stock_Status"] == "In stock"]
    return sorted(in_stock, key=lambda b: b["Rating"], reverse=True)[:5]


def print_report(books):
    print(f"Books scraped: {len(books)}")
    print("\nAverage price per category")
    for name, price in average_price_by_category(books).items():
        print(f"  {name}: ₹{price:.2f}")
    print("\nTop five highest-rated books in stock")
    for number, b in enumerate(top_five_in_stock(books), 1):
        print(f"  {number}. {b['Title']} by {b['Author']} | "
              f"{b['Rating']}/5 | ₹{b['Price']} | {b['Category']}")


def main():
    try:
        check_robots()
        books = extract_books(parse_html(fetch_page()))
        save_to_csv(books)
        print_report(books)
    except requests.exceptions.RequestException as error:
        sys.exit(f"Connection problem: {error}")
    except (ValueError, PermissionError, OSError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
