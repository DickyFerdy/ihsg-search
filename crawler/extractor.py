"""Modul ekstraksi artikel berita (CNBC Indonesia & sumber berita umum).

Berisi fungsi validasi URL dan ekstraksi konten artikel dari HTML.
"""

import hashlib
import json
import re
import urllib.parse

from bs4 import BeautifulSoup

ARTICLE_URL_PATTERN = re.compile(r"^https://www\.cnbcindonesia\.com/market/\d{14}-\d+-\d+/[^/?#]+$")
DISALLOWED_SUBSTRINGS = ["?", "/embed", "/logout", "/search", "/api", "/partner", "/indeks/"]

_FALLBACK_CONTENT_SELECTORS = [
    ("div", {"class_": "detail-text"}),
    ("div", {"class_": "detail_text"}),
    ("div", {"class_": "read__content"}),
    ("div", {"itemprop": "articleBody"}),
    ("article", {}),
    ("main", {}),
]


def is_allowed_url(url: str) -> bool:
    """Memeriksa apakah URL mematuhi aturan konservatif path terlarang."""
    parsed = urllib.parse.urlparse(url)
    full_path_query = parsed.path + ("?" + parsed.query if parsed.query else "")
    for disallowed in DISALLOWED_SUBSTRINGS:
        if disallowed in full_path_query:
            return False
    return True


def _extract_title(soup: BeautifulSoup) -> str:
    """Mengekstrak judul dari og:title, tag <title>, atau <h1>."""
    og_title = soup.find("meta", property="og:title")
    title = og_title.get("content", "").strip() if og_title else ""
    if not title:
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""
    if not title:
        h1_tag = soup.find("h1")
        title = h1_tag.get_text(strip=True) if h1_tag else ""
    return title


def _extract_date(soup: BeautifulSoup) -> str:
    """Mengekstrak tanggal publikasi dari JSON-LD, meta article:published_time, atau <time>."""
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            data = json.loads(script.string.strip())
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict):
                    if "datePublished" in item:
                        return str(item["datePublished"])
                    for sub in item.get("@graph", []):
                        if isinstance(sub, dict) and "datePublished" in sub:
                            return str(sub["datePublished"])
        except (json.JSONDecodeError, AttributeError):
            continue

    meta_pub = soup.find("meta", property="article:published_time")
    if meta_pub and meta_pub.get("content"):
        return meta_pub["content"].strip()

    time_tag = soup.find("time")
    if time_tag and time_tag.get("datetime"):
        return time_tag["datetime"].strip()

    return ""


def _extract_body_container(soup: BeautifulSoup):
    """Mencari kontainer isi artikel, memprioritaskan div.detail-text terdalam (CNBC)."""
    detail_divs = soup.find_all("div", class_="detail-text")
    if detail_divs:
        return detail_divs[-1]

    for tag_name, attrs in _FALLBACK_CONTENT_SELECTORS[1:]:
        found = soup.find(tag_name, **attrs)
        if found and len(found.find_all("p")) >= 2:
            return found

    return None


def extract_article(html_content: str, url: str, min_text_len: int = 300, require_ihsg: bool = True) -> dict | None:
    """Mengekstrak judul, tanggal publikasi, dan isi berita dari HTML artikel."""
    soup = BeautifulSoup(html_content, "html.parser")
    title = _extract_title(soup)
    date_published = _extract_date(soup)

    container = _extract_body_container(soup)
    if container is None:
        return None

    paragraphs = []
    for p in container.find_all("p"):
        p_text = p.get_text(strip=True)
        if len(p_text) <= 30:
            continue
        if p_text.startswith("Baca:") or p_text.startswith("Foto:") or "Gambas:" in p_text:
            continue
        paragraphs.append(p_text)

    full_text = " ".join(paragraphs)

    # Menghapus awalan dateline umum seperti 'Jakarta, CNBC Indonesia -'
    full_text = re.sub(r"^(?:Jakarta,\s*)?CNBC\s+Indonesia\s*[-\u2013\u2014]\s*", "", full_text, flags=re.IGNORECASE)
    full_text = re.sub(r"\s+", " ", full_text).strip()

    text_lower = full_text.lower()
    if len(full_text) <= min_text_len:
        return None
    if require_ihsg and "ihsg" not in text_lower and "indeks harga saham gabungan" not in text_lower:
        return None

    doc_id = "d" + hashlib.md5(url.encode("utf-8")).hexdigest()[:10]
    return {
        "id": doc_id,
        "title": title,
        "date": date_published,
        "text": full_text,
        "url": url,
    }
