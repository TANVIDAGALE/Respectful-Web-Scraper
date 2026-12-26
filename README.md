# Respectful Web Scraper

A beginner Python project that collects book data from a fictional practice bookshop.

## Objective
Learn web scraping with `requests` and BeautifulSoup while being polite to the website.

## Website
https://edvyro.in/datasets/source-materials/book-catalogue-practice

A fictional catalogue made by EdVyro for scraping practice. The books, authors and prices are invented.

## Technologies
Python 3, requests, BeautifulSoup (bs4), csv, re, urllib.robotparser

## Features
- Extracts title, author, category, price, rating, stock status and page count for 30 books
- Saves the data to `books.csv`
- Prints the average price per category and the top five rated books in stock

## Responsible scraping
- Sends a descriptive User-Agent
- Checks `robots.txt` first and stops if the page is disallowed
- Requires HTTP status 200 before parsing
- Uses a 10 second timeout
- Makes only two requests per run (robots.txt and the catalogue)
- Handles connection errors and unexpected content

## Installation
```
pip install -r requirements.txt
```

## How to run
```
python scraper.py
```
`books.csv` is created in the folder you run the command from.

## Project structure
```
Respectful-Web-Scraper/
├── scraper.py
├── books.csv
├── README.md
└── requirements.txt
```

## Results
30 books extracted.

### Average price per category
| Category | Books | Average price |
|---|---|---|
| Fiction | 1 | ₹649.00 |
| History | 7 | ₹534.71 |
| Science | 9 | ₹660.11 |
| Self-help | 6 | ₹424.00 |
| Technology | 7 | ₹449.00 |

### Top five highest-rated books in stock
| Title | Author | Rating | Price | Category |
|---|---|---|---|---|
| The Distant Orchard | C. Bose | 5 | ₹699 | History |
| The Midnight Orchard | Z. Iyer | 5 | ₹249 | Self-help |
| The Golden Compass | A. Kulkarni | 5 | ₹299 | History |
| The Monsoon Market | A. Iyer | 5 | ₹199 | Science |
| The Monsoon Lantern | Q. Nair | 5 | ₹849 | Technology |

Six in-stock books have 5 stars. Ties keep catalogue order, so The Hidden Market (B. Mehra, ₹749, Science) is sixth.

## Missing page counts
Four books show no page count: The Distant Orchard, The Monsoon Market, The Little River and The Golden River. Their `Page_Count` cell is left blank. They are not skipped or guessed.

## Sample terminal output
```
Books scraped: 30

Average price per category
  Fiction: ₹649.00
  History: ₹534.71
  Science: ₹660.11
  Self-help: ₹424.00
  Technology: ₹449.00

Top five highest-rated books in stock
  1. The Distant Orchard by C. Bose | 5/5 | ₹699 | History
  2. The Midnight Orchard by Z. Iyer | 5/5 | ₹249 | Self-help
  3. The Golden Compass by A. Kulkarni | 5/5 | ₹299 | History
  4. The Monsoon Market by A. Iyer | 5/5 | ₹199 | Science
  5. The Monsoon Lantern by Q. Nair | 5/5 | ₹849 | Technology
```
