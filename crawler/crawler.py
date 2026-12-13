"""Modul inti crawler berita pasar modal/IHSG (multi-sumber).

Menjalankan crawling terfokus dan idempoten dari CNBC Indonesia maupun
sumber tambahan yang dikonfigurasi, dengan dukungan graceful stop via stop_event.
"""

from collections import deque
import json
import re
import threading
import time
import urllib.parse
import urllib.robotparser
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

import config
from crawler.extractor import ARTICLE_URL_PATTERN, extract_article, is_allowed_url

_URL_TIMESTAMP_RE = re.compile(r"/market/(\d{14})-")


def _count_existing_corpus() -> int:
    """Menghitung jumlah artikel yang saat ini tersimpan di PATH_CORPUS."""
    if not config.PATH_CORPUS.exists():
        return 0
    with open(config.PATH_CORPUS, "r", encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def _load_robots_parser(
    session,
    user_agent: str,
    request_timeout: int,
    robots_url: str = "https://www.cnbcindonesia.com/robots.txt",
):
    """Mengambil dan mem-parse robots.txt memakai session proyek."""
    try:
        resp = session.get(robots_url, timeout=request_timeout)
        if resp.status_code != 200:
            return None
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(resp.text.splitlines())
        return rp
    except Exception:
        return None


def _get_robots_for_url(url: str, robots_cache: dict, session, user_agent: str, request_timeout: int):
    """Mengambil atau menggunakan cache RobotFileParser per domain."""
    parsed = urllib.parse.urlparse(url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    if base not in robots_cache:
        robots_cache[base] = _load_robots_parser(
            session, user_agent, request_timeout, robots_url=f"{base}/robots.txt"
        )
    return robots_cache[base]


def _can_fetch_url(url: str, rp, user_agent: str) -> bool:
    """Memeriksa kepatuhan URL terhadap batas konservatif lokal dan robots.txt."""
    if not is_allowed_url(url):
        return False
    if rp is not None and not rp.can_fetch(user_agent, url):
        return False
    return True


def _url_sort_key(url: str) -> tuple[int, int]:
    """Urutkan prioritas antrean: slug memuat 'ihsg' lebih dulu, lalu timestamp terbaru."""
    ihsg_prio = 0 if "ihsg" in url.lower() else 1
    match = _URL_TIMESTAMP_RE.search(url)
    ts_prio = -int(match.group(1)) if match else 0
    return (ihsg_prio, ts_prio)


def _sleep_with_stop(seconds: float, stop_event: threading.Event | None) -> bool:
    """Menunggu selama `seconds`; mengembalikan True jika dihentikan lebih awal oleh stop_event."""
    if seconds <= 0:
        return bool(stop_event and stop_event.is_set())
    if stop_event is not None:
        return stop_event.wait(timeout=seconds)
    time.sleep(seconds)
    return False


def _compile_source_rules(sources: list[dict] | None) -> list[dict]:
    """Menyiapkan aturan sumber aktif beserta pola regex terkompilasi."""
    raw_sources = sources if sources is not None else getattr(config, "CRAWL_SOURCES", [])
    rules = []
    for src in raw_sources:
        if not src.get("enabled", True):
            continue
        pattern_str = (src.get("url_pattern") or "").strip()
        compiled = None
        if pattern_str:
            try:
                compiled = re.compile(pattern_str)
            except re.error:
                compiled = None

        domains = set()
        for u in list(src.get("sitemap_urls") or []) + list(src.get("seed_urls") or []):
            netloc = urllib.parse.urlparse(u).netloc.lower()
            if netloc:
                domains.add(netloc)

        rules.append({
            "name": src.get("name", "Sumber Kustom"),
            "sitemap_urls": list(src.get("sitemap_urls") or []),
            "seed_urls": list(src.get("seed_urls") or []),
            "pattern": compiled,
            "domains": domains,
        })

    if not rules:
        rules.append({
            "name": "CNBC Indonesia (Market)",
            "sitemap_urls": [
                "https://www.cnbcindonesia.com/market/sitemap_news.xml",
                "https://www.cnbcindonesia.com/market/sitemap_web.xml",
            ],
            "seed_urls": ["https://www.cnbcindonesia.com/market"],
            "pattern": ARTICLE_URL_PATTERN,
            "domains": {"www.cnbcindonesia.com"},
        })
    return rules


def _matches_source_rules(url: str, rules: list[dict]) -> bool:
    """Memeriksa apakah URL cocok dengan salah satu sumber aktif."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"

    for rule in rules:
        if rule["pattern"] is not None:
            if rule["pattern"].match(url):
                return True
        elif netloc in rule["domains"] and len(path) > 10 and not path.endswith((".xml", ".jpg", ".png", ".pdf")):
            return True
    return False


def _source_already_in_queue(rule: dict, known_urls: list[str], visited_urls: set[str]) -> bool:
    """Memeriksa apakah antrean/riwayat sudah memuat URL yang cocok dengan pola sumber ini."""
    if not known_urls:
        return False
    all_seen = list(known_urls) + list(visited_urls)
    if rule["pattern"] is not None:
        return any(rule["pattern"].match(u) for u in all_seen)
    seed_prefixes = tuple(u.rstrip("/") for u in rule["seed_urls"])
    if seed_prefixes:
        return any(u.startswith(seed_prefixes) for u in all_seen)
    return False


def _discover_urls_from_sources(
    source_rules: list[dict],
    known_urls: list[str],
    visited_urls: set[str],
    robots_cache: dict,
    session,
    user_agent: str,
    request_timeout: int,
    crawl_delay: float,
    stop_event: threading.Event | None,
    update_ui,
    saved_count: int,
) -> list[str]:
    """Memindai sitemap & seed URL dari sumber aktif yang belum terwakili di antrean."""
    discovered = list(known_urls)

    for rule in source_rules:
        if stop_event and stop_event.is_set():
            break
        if _source_already_in_queue(rule, known_urls, visited_urls):
            continue

        for sm_url in rule["sitemap_urls"]:
            if stop_event and stop_event.is_set():
                break
            sm_rp = _get_robots_for_url(sm_url, robots_cache, session, user_agent, request_timeout)
            if not _can_fetch_url(sm_url, sm_rp, user_agent):
                continue
            update_ui(
                f"Membaca sitemap ({rule['name']}): {sm_url}",
                f"Menemukan kandidat URL artikel (delay {crawl_delay} dtk)",
                saved=saved_count,
            )
            try:
                resp = session.get(sm_url, timeout=request_timeout)
                if resp.status_code == 200:
                    root = ET.fromstring(resp.content)
                    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
                    for loc in root.findall(".//sm:loc", ns):
                        u = loc.text.strip() if loc.text else ""
                        if u and _matches_source_rules(u, source_rules) and u not in visited_urls:
                            rp = _get_robots_for_url(u, robots_cache, session, user_agent, request_timeout)
                            if _can_fetch_url(u, rp, user_agent):
                                discovered.append(u)
                _sleep_with_stop(crawl_delay, stop_event)
            except Exception as e:
                update_ui(f"Peringatan: gagal membaca sitemap ({type(e).__name__})", sm_url, saved=saved_count)

        for seed_url in rule["seed_urls"]:
            if stop_event and stop_event.is_set():
                break
            seed_rp = _get_robots_for_url(seed_url, robots_cache, session, user_agent, request_timeout)
            if not _can_fetch_url(seed_url, seed_rp, user_agent):
                continue
            update_ui(
                f"Memindai halaman awal ({rule['name']}): {seed_url}",
                f"Kandidat sementara: {len(discovered)} URL",
                saved=saved_count,
            )
            try:
                resp = session.get(seed_url, timeout=request_timeout)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    for a_tag in soup.find_all("a", href=True):
                        full_u = urllib.parse.urljoin(seed_url, a_tag["href"]).split("#")[0]
                        if _matches_source_rules(full_u, source_rules) and full_u not in visited_urls:
                            rp = _get_robots_for_url(full_u, robots_cache, session, user_agent, request_timeout)
                            if _can_fetch_url(full_u, rp, user_agent):
                                discovered.append(full_u)
                _sleep_with_stop(crawl_delay, stop_event)
            except Exception as e:
                update_ui(f"Peringatan: gagal memindai halaman awal ({type(e).__name__})", seed_url, saved=saved_count)

    return discovered


def _create_default_ui(target_docs: int):
    """Membuat UI monitor: widget ipywidgets jika tersedia, fallback ke print."""
    try:
        from crawler.ui import _build_crawler_monitor
        from IPython.display import display
        monitor_box, update_fn = _build_crawler_monitor(target_docs)
        display(monitor_box)
        return update_fn
    except Exception:
        def _print_update(status_msg, detail_msg="", saved=None, bar_style=None, new_max=None):
            print(status_msg)
            if detail_msg:
                print(f"  {detail_msg}")
        return _print_update


def run_crawler(
    target_docs=None,
    crawl_delay=None,
    max_fetches=None,
    contact_email=None,
    use_corpus_urls=True,
    request_timeout=10,
    max_consecutive_errors=8,
    min_text_len=300,
    require_ihsg=True,
    session=None,
    ui_updater=None,
    stop_event: threading.Event | None = None,
    sources: list[dict] | None = None,
    allow_fast_crawl: bool = False,
    update_corpus_urls: bool = True,
):
    """Menjalankan crawling berita pasar modal secara terfokus, multi-sumber, dan idempoten."""
    target_docs = int(config.TARGET_DOCS if target_docs is None else target_docs)
    crawl_delay = float(config.CRAWL_DELAY if crawl_delay is None else crawl_delay)
    max_fetches = int(config.MAX_FETCHES if max_fetches is None else max_fetches)
    email = (config.CONTACT_EMAIL if contact_email is None else contact_email).strip()
    if not email:
        raise ValueError("Crawling ditolak: CONTACT_EMAIL wajib diisi sebelum menjalankan crawler.")
    if not allow_fast_crawl and session is None and crawl_delay < 2.0:
        raise ValueError("Crawling ditolak: CRAWL_DELAY tidak boleh kurang dari 2.0 detik.")

    user_agent = f"IR-Course-Bot/1.0 (tugas kuliah Information Retrieval; kontak: {email})"
    source_rules = _compile_source_rules(sources)

    update_ui = ui_updater if ui_updater is not None else _create_default_ui(target_docs)
    update_ui(
        f"Memeriksa korpus lokal di {config.PATH_CORPUS}...",
        "Menghitung artikel yang sudah tersimpan",
        saved=0,
        bar_style="info",
        new_max=target_docs,
    )

    existing_docs = {}
    if config.PATH_CORPUS.exists():
        with open(config.PATH_CORPUS, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    doc = json.loads(line)
                    existing_docs[doc["url"]] = doc
        if len(existing_docs) >= target_docs:
            update_ui(
                f"Korpus sudah mencapai target ({len(existing_docs)}/{target_docs} artikel). Pengambilan data dilewati.",
                f"Berkas: {config.PATH_CORPUS}",
                saved=target_docs,
                bar_style="success",
            )
            return

    if session is None:
        session = requests.Session()
        session.headers.update({"User-Agent": user_agent})

    robots_cache = {}
    update_ui(
        "Memuat riwayat visited_urls dan known_urls...",
        f"Artikel lokal saat ini: {len(existing_docs)}/{target_docs}",
        saved=len(existing_docs),
    )

    visited_urls = set(existing_docs.keys())
    if config.PATH_VISITED_URLS.exists():
        with open(config.PATH_VISITED_URLS, "r", encoding="utf-8") as f:
            visited_urls.update(line.strip() for line in f if line.strip())

    known_urls = []
    if config.PATH_KNOWN_URLS.exists():
        with open(config.PATH_KNOWN_URLS, "r", encoding="utf-8") as f:
            known_urls = [line.strip() for line in f if line.strip() and line.strip() not in visited_urls]

    reproduce_mode = False
    if use_corpus_urls and config.PATH_CORPUS_URLS.exists():
        with open(config.PATH_CORPUS_URLS, "r", encoding="utf-8") as f:
            target_urls = [line.strip() for line in f if line.strip()]
        if set(existing_docs.keys()).issubset(set(target_urls)):
            needed_urls = [u for u in target_urls if u not in existing_docs]
            if needed_urls:
                known_urls = needed_urls
                reproduce_mode = True
                update_ui(
                    f"Mode reproduksi aktif: {len(needed_urls)} URL target dimuat dari corpus_urls.txt.",
                    f"Artikel lokal: {len(existing_docs)}/{target_docs}",
                    saved=len(existing_docs),
                )

    if not reproduce_mode:
        known_urls = _discover_urls_from_sources(
            source_rules=source_rules,
            known_urls=known_urls,
            visited_urls=visited_urls,
            robots_cache=robots_cache,
            session=session,
            user_agent=user_agent,
            request_timeout=request_timeout,
            crawl_delay=crawl_delay,
            stop_event=stop_event,
            update_ui=update_ui,
            saved_count=len(existing_docs),
        )
        known_urls = list(dict.fromkeys(known_urls))
        known_urls.sort(key=_url_sort_key)
    known_set = set(known_urls)
    known_queue = deque(known_urls)
    consecutive_errors = 0
    fetch_count = 0
    saved_count = len(existing_docs)
    active_names = ", ".join(r["name"] for r in source_rules)
    mode_label = "Reproduksi (corpus_urls.txt)" if reproduce_mode else f"Discovery ({active_names})"

    update_ui(
        f"Memulai crawler ({mode_label}) | Antrian: {len(known_queue)} URL",
        f"Target: {target_docs} | Delay: {crawl_delay}s | Max fetch: {max_fetches}",
        saved=saved_count,
    )

    interrupted = False
    try:
        with open(config.PATH_CORPUS, "a", encoding="utf-8") as corpus_file:
            while known_queue and saved_count < target_docs and fetch_count < max_fetches:
                if stop_event is not None and stop_event.is_set():
                    interrupted = True
                    update_ui(
                        "Crawling dihentikan oleh pengguna. Menyimpan state URL...",
                        f"Tersimpan sejauh ini: {saved_count}/{target_docs} artikel | Fetch: {fetch_count}",
                        saved=saved_count,
                        bar_style="warning",
                    )
                    break

                url = known_queue.popleft()
                known_set.discard(url)
                rp = _get_robots_for_url(url, robots_cache, session, user_agent, request_timeout)
                if url in visited_urls or not _can_fetch_url(url, rp, user_agent):
                    continue
                visited_urls.add(url)
                fetch_count += 1

                update_ui(
                    f"[Fetch {fetch_count}/{max_fetches}] Mengunduh: {url}",
                    f"Mode: {mode_label} | Antrian: {len(known_queue)} URL | Error: {consecutive_errors}/{max_consecutive_errors}",
                    saved=saved_count,
                )

                try:
                    resp = session.get(url, timeout=request_timeout)
                    if resp.status_code == 429:
                        update_ui(
                            "HTTP 429 (Rate limit) \u2014 menunggu 60 detik sebelum melanjutkan...",
                            f"URL: {url} | Tersimpan: {saved_count}/{target_docs}",
                            saved=saved_count,
                            bar_style="warning",
                        )
                        if _sleep_with_stop(60, stop_event):
                            interrupted = True
                            break
                        consecutive_errors += 1
                        continue
                    if resp.status_code != 200:
                        consecutive_errors += 1
                        if consecutive_errors >= max_consecutive_errors:
                            update_ui(
                                f"Berhenti: {consecutive_errors} error beruntun (HTTP {resp.status_code}).",
                                f"URL terakhir: {url}",
                                saved=saved_count,
                                bar_style="danger",
                            )
                            break
                        update_ui(
                            f"HTTP {resp.status_code} dilewati (jeda {crawl_delay}s): {url}",
                            f"Antrian: {len(known_queue)} URL | Error: {consecutive_errors}/{max_consecutive_errors}",
                            saved=saved_count,
                        )
                        if _sleep_with_stop(crawl_delay, stop_event):
                            interrupted = True
                            break
                        continue

                    consecutive_errors = 0
                    html_content = resp.text

                    if not reproduce_mode:
                        update_ui(
                            f"[Fetch {fetch_count}] Memindai tautan artikel baru di halaman...",
                            f"Antrian: {len(known_queue)} URL",
                            saved=saved_count,
                        )
                        soup = BeautifulSoup(html_content, "html.parser")
                        for a_tag in soup.find_all("a", href=True):
                            href = a_tag["href"]
                            full_u = urllib.parse.urljoin(url, href).split("#")[0]
                            if _matches_source_rules(full_u, source_rules):
                                link_rp = _get_robots_for_url(full_u, robots_cache, session, user_agent, request_timeout)
                                if _can_fetch_url(full_u, link_rp, user_agent) and full_u not in visited_urls and full_u not in known_set:
                                    known_set.add(full_u)
                                    if "ihsg" in full_u.lower():
                                        known_queue.appendleft(full_u)
                                    else:
                                        known_queue.append(full_u)

                    update_ui(
                        f"[Fetch {fetch_count}] Mengekstrak & memvalidasi konten artikel...",
                        url,
                        saved=saved_count,
                    )
                    doc = extract_article(html_content, url, min_text_len=min_text_len, require_ihsg=require_ihsg)
                    if doc:
                        corpus_file.write(json.dumps(doc, ensure_ascii=False) + "\n")
                        corpus_file.flush()
                        saved_count += 1
                        update_ui(
                            f"Tersimpan ({saved_count}/{target_docs}): {doc['title']}",
                            f"Mode: {mode_label} | Fetch: {fetch_count} | Antrian: {len(known_queue)} URL | Jeda {crawl_delay}s",
                            saved=saved_count,
                            bar_style="info",
                        )
                    else:
                        update_ui(
                            f"Dilewati (tidak lolos filter panjang/topik): {url}",
                            f"Mode: {mode_label} | Fetch: {fetch_count} | Antrian: {len(known_queue)} URL | Jeda {crawl_delay}s",
                            saved=saved_count,
                        )

                    if _sleep_with_stop(crawl_delay, stop_event):
                        interrupted = True
                        break
                except Exception as e:
                    consecutive_errors += 1
                    if consecutive_errors >= max_consecutive_errors:
                        update_ui(
                            f"Berhenti: {consecutive_errors} error beruntun ({type(e).__name__}).",
                            str(e),
                            saved=saved_count,
                            bar_style="danger",
                        )
                        break
                    update_ui(
                        f"Error {type(e).__name__} \u2014 menunggu jeda {crawl_delay}s...",
                        f"Error: {consecutive_errors}/{max_consecutive_errors} | Antrian: {len(known_queue)} URL",
                        saved=saved_count,
                    )
                    if _sleep_with_stop(crawl_delay, stop_event):
                        interrupted = True
                        break
    except KeyboardInterrupt:
        interrupted = True
        update_ui(
            "Crawling dijeda pengguna. Menyimpan state URL ke disk...",
            f"Tersimpan sejauh ini: {saved_count}/{target_docs} artikel | Fetch: {fetch_count}",
            saved=saved_count,
            bar_style="warning",
        )

    if not interrupted:
        update_ui(
            "Menyimpan visited_urls.txt, known_urls.txt, dan corpus_urls.txt...",
            f"Fetch sesi ini: {fetch_count}",
            saved=saved_count,
        )

    with open(config.PATH_VISITED_URLS, "w", encoding="utf-8") as f:
        for u in visited_urls:
            f.write(u + "\n")
    with open(config.PATH_KNOWN_URLS, "w", encoding="utf-8") as f:
        for u in known_queue:
            f.write(u + "\n")

    all_corpus_urls = []
    if config.PATH_CORPUS.exists():
        with open(config.PATH_CORPUS, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    all_corpus_urls.append(json.loads(line)["url"])

    if update_corpus_urls and not (reproduce_mode and (interrupted or known_queue)):
        with open(config.PATH_CORPUS_URLS, "w", encoding="utf-8") as f:
            for u in all_corpus_urls:
                f.write(u + "\n")

    if interrupted:
        final_style = "warning"
        final_msg = f"Crawling dihentikan pengguna. Total korpus: {len(all_corpus_urls)}/{target_docs} artikel."
    elif len(all_corpus_urls) >= target_docs:
        final_style = "success"
        final_msg = f"Selesai! Korpus mencapai {len(all_corpus_urls)}/{target_docs} artikel."
    else:
        final_style = "warning"
        final_msg = f"Selesai (belum mencapai target): {len(all_corpus_urls)}/{target_docs} artikel."

    update_ui(
        final_msg,
        f"Total fetch sesi ini: {fetch_count} | Sisa antrian: {len(known_queue)} URL",
        saved=min(len(all_corpus_urls), target_docs),
        bar_style=final_style,
    )
