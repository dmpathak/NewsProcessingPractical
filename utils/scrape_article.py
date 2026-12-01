"""Simple article scraper."""

from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def scrape_article(url: str) -> dict[str, str]:
    """Scrape company name, title, and content from one web page."""
    response = requests.get(
        url,
        timeout=15,
        headers={"User-Agent": "NewsProcessingPractical/1.0"},
    )
    response.raise_for_status()

    page = BeautifulSoup(response.text, "html.parser")

    # Most websites publish their real name in the HTML metadata.
    company_name = ""
    for attribute, value in [
        ("property", "og:site_name"),
        ("name", "application-name"),
        ("name", "author"),
    ]:
        metadata = page.find("meta", attrs={attribute: value})
        if metadata and metadata.get("content"):
            company_name = metadata["content"].strip()
            break

    # If metadata is missing, use the domain as a fallback.
    if not company_name:
        website_name = urlparse(url).netloc.replace("www.", "")
        website_parts = website_name.split(".")
        company_name = website_parts[-2] if len(website_parts) > 1 else website_parts[0]
        company_name = company_name.capitalize()

    title = page.title.get_text(" ", strip=True) if page.title else ""

    paragraphs = []
    for paragraph in page.find_all("p"):
        text = paragraph.get_text(" ", strip=True)
        if text:
            paragraphs.append(text)

    content = "\n\n".join(paragraphs)

    if not title or not content:
        raise ValueError("Could not find the article title or content")

    return {
        "company_name": company_name,
        "title": title,
        "content": content,
        "url": url,
    }
