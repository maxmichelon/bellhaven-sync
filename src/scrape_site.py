"""Scrape every Bellhaven community from the public website.

Links come from the homepage AND every directory page, because the homepage
links at least one community the directory does not list.

Run:  python -m src.scrape_site
"""
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

SITE = "https://analyst-assessment-production.up.railway.app"
OUT = Path("data/clean/website_locations.csv")
DELAY_SECONDS = 0.5
HISTORY_WORDS = ["formerly", "previously", "known as", "renamed", "joined", "acquired"]


def fetch(url):
    time.sleep(DELAY_SECONDS)  # be polite
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def community_links(soup):
    """All /communities/<slug> links on a page (not the directory itself)."""
    links = []
    for a in soup.find_all("a", href=True):
        if re.match(r"^/communities/[^/?#]+$", a["href"]):
            links.append(urljoin(SITE, a["href"]))
    return links


def collect_links():
    """Return (homepage_links, directory_links), each a de-duplicated list."""
    home_links = list(dict.fromkeys(community_links(fetch(SITE + "/"))))

    directory_links = []
    url = SITE + "/communities?page=1"
    while url:
        soup = fetch(url)
        directory_links.extend(community_links(soup))
        next_link = soup.find("a", string=re.compile(r"Next"))
        url = urljoin(SITE, next_link["href"]) if next_link else None
    return home_links, list(dict.fromkeys(directory_links))


def parse_address(dd):
    """'210 Orchard Lane<br>Maplewood, OH 44280' -> street, city, state, zip."""
    lines = [line.strip() for line in dd.get_text("\n").split("\n") if line.strip()]
    street = lines[0] if lines else ""
    city = state = zip_code = ""
    if len(lines) > 1:
        match = re.match(r"^(.*?),\s*([A-Z]{2})\s+(\d{5}(?:-\d{4})?)$", lines[-1])
        if match:
            city, state, zip_code = match.groups()
        else:
            city = lines[-1]  # keep the raw text so nothing is lost
    return street, city, state, zip_code


def parse_detail(url):
    soup = fetch(url)
    row = {"name": soup.find("h1").get_text(strip=True), "source_url": url}

    # The detail block is a <dl> of label/value pairs. Keep every pair we find.
    for dt in soup.select("dl.detail dt"):
        label = dt.get_text(strip=True).lower()
        dd = dt.find_next_sibling("dd")
        if label == "address":
            row["street"], row["city"], row["state"], row["zip"] = parse_address(dd)
        elif label == "care offerings":
            row["care_offerings"] = "; ".join(b.get_text(strip=True) for b in dd.select(".badge"))
        else:
            row[label.replace(" ", "_")] = dd.get_text(" ", strip=True)

    # Any history / "formerly known as" sentence anywhere in the main content.
    content = soup.select_one(".wrap")
    text_blocks = [el.get_text(" ", strip=True) for el in content.find_all(["p", "div", "dd", "small", "em"])]
    history = [t for t in text_blocks if any(w in t.lower() for w in HISTORY_WORDS)]
    row["history"] = " | ".join(dict.fromkeys(history))
    return row


def main():
    home_links, directory_links = collect_links()
    all_links = list(dict.fromkeys(directory_links + home_links))
    homepage_only = [u for u in home_links if u not in directory_links]

    rows = [parse_detail(url) for url in all_links]
    df = pd.DataFrame(rows)
    df["found_on"] = df["source_url"].map(lambda u: "homepage_only" if u in homepage_only else "directory")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    print(f"Directory links: {len(directory_links)} | Homepage links: {len(home_links)} | Total unique: {len(df)}")
    print("Homepage-only communities:")
    for url in homepage_only:
        print("  ", df.loc[df["source_url"] == url, "name"].iloc[0], "-", url)
    print("Columns:", list(df.columns))
    print(f"With history text: {(df['history'] != '').sum()}")


if __name__ == "__main__":
    main()
