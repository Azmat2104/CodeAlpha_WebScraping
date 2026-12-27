"""Task 1: books.toscrape.com (practice website) se book data scrape karna."""
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_soup(url):
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    response.encoding = "utf-8"
    return BeautifulSoup(response.text, "html.parser")


def scrape():
    home = get_soup(BASE_URL)
    books = []
    for link in home.select("div.side_categories ul li ul li a"):
        category = link.get_text(strip=True)
        url = urljoin(BASE_URL, link["href"])
        while url:  # category ke saare pages
            soup = get_soup(url)
            for card in soup.select("article.product_pod"):
                books.append({
                    "title": card.h3.a["title"],
                    "category": category,
                    "price_gbp": card.select_one("p.price_color").get_text(strip=True).lstrip("£"),
                    "rating": RATINGS[card.select_one("p.star-rating")["class"][1]],
                    "availability": card.select_one("p.availability").get_text(strip=True),
                })
            next_link = soup.select_one("li.next a")
            url = urljoin(url, next_link["href"]) if next_link else None
            time.sleep(0.2)  # website par load kam rakhne ke liye
        print(f"Done: {category} (total {len(books)})")
    return pd.DataFrame(books)


if __name__ == "__main__":
    df = scrape()
    df.to_csv("books.csv", index=False, encoding="utf-8")
    print(f"{len(df)} books saved in books.csv")
