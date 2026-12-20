#!/usr/bin/env python3
"""Sync Goodreads' currently-reading widget into Jekyll data."""

import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree


WIDGET_URL = (
    "https://www.goodreads.com/review/custom_widget/108079212.currently%20reading"
    "?num_books=50&order=d&shelf=currently-reading&show_author=1&show_cover=1"
    "&show_rating=0&show_review=0&show_tags=0&show_title=1&sort=date_added&widget_id=108079212"
)
OUTPUT = Path(__file__).resolve().parents[1] / "_data" / "currently_reading.json"


def parse_widget(script: str) -> list[dict[str, str]]:
    # Decode the quoted XHTML as data. Never run the widget's JavaScript.
    match = re.search(r"^[ \t]*var widget_code = '(.*)';?[ \t]*$", script, re.MULTILINE)
    if not match:
        raise ValueError("Missing Goodreads widget")
    markup = json.loads('"' + match[1].replace(r"\'", "'") + '"')
    root = ElementTree.fromstring(markup)
    link = root.find("./h2/a")
    shelf = urlsplit(link.get("href", "") if link is not None else "")
    if (
        root.get("class") != "gr_custom_container_108079212"
        or shelf.hostname != "www.goodreads.com"
        or not re.fullmatch(r"/review/list/108079212(?:-[^/]*)?", shelf.path)
        or parse_qs(shelf.query).get("shelf") != ["currently-reading"]
    ):
        raise ValueError("Unexpected Goodreads shelf")

    # An empty shelf still has the heading and the complete widget footer.
    rows = root.findall("./div")
    expected = ["h2"] + ["div"] * len(rows) + ["br", "center", "noscript"]
    if [child.tag for child in root] != expected or (root[0].tail or "").strip():
        raise ValueError("Unexpected Goodreads widget layout")

    books = []
    seen = set()
    for row in rows:
        title = row.findtext("./div[@class='gr_custom_title_108079212']/a", "").strip()
        author = row.findtext("./div[@class='gr_custom_author_108079212']/a", "").strip()
        # The title links to a review. The cover filename carries the edition ID.
        image = row.find("./div[@class='gr_custom_book_container_108079212']/a/img")
        cover = image.get("src", "") if image is not None else ""
        book = re.search(r"/books/[^/]+/([0-9]+)\.", cover)
        if not (book and title and author):
            raise ValueError("Incomplete Goodreads book")
        book_id = book[1]
        if book_id in seen:
            continue
        seen.add(book_id)
        books.append(
            {
                "author": author,
                "title": title,
                "url": f"https://www.goodreads.com/book/show/{book_id}",
            }
        )
    return books


def main() -> None:
    request = Request(WIDGET_URL, headers={"User-Agent": "kiankyars.github.io shelf sync"})
    with urlopen(request, timeout=30) as response:
        books = parse_widget(response.read().decode("utf-8"))

    rendered = json.dumps(books, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if OUTPUT.exists() and OUTPUT.read_text(encoding="utf-8") == rendered:
        print("Currently-reading data is already current.")
        return

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(rendered, encoding="utf-8")
    print(f"Updated {OUTPUT.relative_to(OUTPUT.parents[1])} with {len(books)} book(s).")


if __name__ == "__main__":
    main()
