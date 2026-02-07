#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen


DEFAULT_SOURCES_PATH = "oilfield_sources.json"
DEFAULT_OUTPUT_PATH = "oilfield_compliance.jsonl"
USER_AGENT = "Mozilla/5.0 (compatible; OilfieldComplianceBot/1.0; +https://example.com)"


class SimpleHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.in_script = False
        self.in_style = False
        self.title = ""
        self.meta_description = ""
        self.links = []
        self.text_parts = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "script":
            self.in_script = True
        elif tag == "style":
            self.in_style = True
        elif tag == "a":
            href = attrs_dict.get("href")
            if href:
                self.links.append(href)
        elif tag == "meta":
            if attrs_dict.get("name", "").lower() == "description":
                self.meta_description = attrs_dict.get("content", "").strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "script":
            self.in_script = False
        elif tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif not self.in_script and not self.in_style:
            text = data.strip()
            if text:
                self.text_parts.append(text)


def fetch_url(url, timeout=30):
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        content_type = resp.headers.get("Content-Type", "")
        data = resp.read()
        return content_type, data


def parse_html(html_bytes):
    parser = SimpleHTML()
    parser.feed(html_bytes.decode("utf-8", errors="ignore"))
    return parser


DATE_PATTERNS = [
    # 2025-07-07
    re.compile(r"(?P<y>20\d{2})[-/\.](?P<m>\d{1,2})[-/\.](?P<d>\d{1,2})"),
    # 07-07-2025 or 07/07/2025
    re.compile(r"(?P<d>\d{1,2})[-/\.](?P<m>\d{1,2})[-/\.](?P<y>20\d{2})"),
    # 7 July 2025
    re.compile(
        r"(?P<d>\d{1,2})\s+(?P<mon>jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\s+(?P<y>20\d{2})",
        re.IGNORECASE,
    ),
]

MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "sept": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def normalize_date(text):
    if not text:
        return None
    for pattern in DATE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        gd = match.groupdict()
        y = int(gd["y"])
        if "mon" in gd and gd.get("mon"):
            m = MONTHS.get(gd["mon"].lower()[:4], 0)
        else:
            m = int(gd["m"])
        d = int(gd["d"])
        if 1 <= m <= 12 and 1 <= d <= 31:
            return f"{d:02d}-{m:02d}-{y}"
    return None


def clean_text(parts, max_chars=6000):
    text = " ".join(parts)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        return text[:max_chars].rstrip() + "…"
    return text


def sha1_id(value):
    return hashlib.sha1(value.encode("utf-8")).hexdigest()


def filter_links(base_url, links, include_patterns, exclude_patterns):
    filtered = []
    for href in links:
        full = urljoin(base_url, href)
        if not full.startswith("http"):
            continue
        if exclude_patterns and any(p in full for p in exclude_patterns):
            continue
        if include_patterns and not any(p in full for p in include_patterns):
            continue
        filtered.append(full)
    return filtered


def same_domain(url, base_url):
    return urlparse(url).netloc == urlparse(base_url).netloc


def extract_doc(url, orgao, source_id):
    try:
        content_type, data = fetch_url(url)
    except Exception:
        return None
    if "text/html" not in content_type:
        return None
    parsed = parse_html(data)
    title = parsed.title.strip()
    content = clean_text(parsed.text_parts)
    ementa = parsed.meta_description or (content[:240] + "…" if content else "")
    date = normalize_date(content) or normalize_date(title)
    pdf_links = [urljoin(url, link) for link in parsed.links if link.lower().endswith(".pdf")]
    record = {
        "_id": sha1_id(url),
        "href": url,
        "title": title or url,
        "ementa": ementa,
        "date": date or "",
        "orgao": orgao,
        "content": content,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "source": source_id,
        "pdf_count": len(pdf_links),
        "related_pdf_links": pdf_links,
    }
    return record


def discover_sitemaps(base_url):
    parsed = urlparse(base_url)
    if not parsed.scheme:
        return []
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        content_type, data = fetch_url(robots_url)
    except Exception:
        return []
    text = data.decode("utf-8", errors="ignore").splitlines()
    sitemaps = []
    for line in text:
        if line.lower().startswith("sitemap:"):
            sitemap = line.split(":", 1)[1].strip()
            if sitemap:
                sitemaps.append(sitemap)
    return sitemaps


def parse_sitemap_xml(data):
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return []
    locs = []
    for elem in root.iter():
        tag = elem.tag.lower()
        if tag.endswith("loc") and elem.text:
            locs.append(elem.text.strip())
    return locs


def main():
    parser = argparse.ArgumentParser(description="Fetch oilfield compliance documents into JSONL.")
    parser.add_argument("--sources", default=DEFAULT_SOURCES_PATH)
    parser.add_argument("--output", default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--format", choices=["jsonl", "csv"], default="jsonl")
    parser.add_argument("--max-per-source", type=int, default=200)
    parser.add_argument("--sleep", type=float, default=0.2)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--crawl-depth", type=int, default=1)
    parser.add_argument("--max-pages-per-source", type=int, default=50)
    parser.add_argument("--discover-sitemaps", action="store_true", dest="discover_sitemaps")
    parser.add_argument("--no-discover-sitemaps", action="store_false", dest="discover_sitemaps")
    parser.set_defaults(discover_sitemaps=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    try:
        with open(args.sources, "r", encoding="utf-8") as f:
            sources = json.load(f)
    except Exception as exc:
        print(f"Failed to read sources file: {exc}", file=sys.stderr)
        return 2

    seen = set()
    if args.resume and args.format == "jsonl":
        try:
            with open(args.output, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        item = json.loads(line)
                        if "_id" in item:
                            seen.add(item["_id"])
                    except Exception:
                        continue
        except FileNotFoundError:
            pass
    elif args.resume and args.format == "csv":
        try:
            with open(args.output, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("_id"):
                        seen.add(row["_id"])
        except FileNotFoundError:
            pass

    if args.format == "jsonl":
        out = open(args.output, "a", encoding="utf-8")
        csv_writer = None
    else:
        out = open(args.output, "a", encoding="utf-8", newline="")
        csv_writer = csv.DictWriter(
            out,
            fieldnames=[
                "_id",
                "href",
                "title",
                "ementa",
                "date",
                "orgao",
                "content",
                "uploaded_at",
                "source",
                "pdf_count",
                "related_pdf_links",
            ],
        )
        if out.tell() == 0:
            csv_writer.writeheader()

    for source in sources:
        source_id = source["id"]
        orgao = source.get("orgao", source_id)
        include = source.get("include_patterns", [])
        exclude = source.get("exclude_patterns", [])
        seed_urls = source.get("seed_urls", [])
        sitemap_urls = list(source.get("sitemap_urls", []))
        if args.discover_sitemaps:
            for seed in seed_urls:
                sitemap_urls.extend(discover_sitemaps(seed))

        crawl_queue = []
        queued = set()
        def enqueue(url, depth):
            if url and url not in queued:
                queued.add(url)
                crawl_queue.append((url, depth))

        for url in seed_urls:
            enqueue(url, 0)
        for url in sitemap_urls:
            enqueue(url, 0)

        doc_urls = []
        visited_pages = set()

        def should_paginate(url):
            return any(
                token in url.lower()
                for token in ["page=", "/page/", "?page", "p="]
            )

        while crawl_queue and len(visited_pages) < args.max_pages_per_source:
            page_url, depth = crawl_queue.pop(0)
            if page_url in visited_pages:
                continue
            visited_pages.add(page_url)
            try:
                content_type, data = fetch_url(page_url)
            except Exception:
                continue
            content_type = (content_type or "").lower()
            if "xml" in content_type or page_url.lower().endswith(".xml"):
                doc_urls.extend(parse_sitemap_xml(data))
                continue
            if "text/html" not in content_type:
                continue
            parsed = parse_html(data)
            links = filter_links(page_url, parsed.links, include, exclude)
            links = [l for l in links if same_domain(l, page_url)]
            doc_urls.extend(links)

            if depth < args.crawl_depth:
                for link in links:
                    if should_paginate(link):
                        enqueue(link, depth + 1)

        # Deduplicate, keep deterministic order
        seen_urls = []
        for url in doc_urls:
            if url not in seen_urls:
                seen_urls.append(url)

        count = 0
        max_urls = seen_urls[: args.max_per_source]

        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
            futures = {executor.submit(extract_doc, url, orgao, source_id): url for url in max_urls}
            for future in as_completed(futures):
                record = future.result()
                if not record:
                    continue
                if record["_id"] in seen:
                    continue
                if args.format == "jsonl":
                    out.write(json.dumps(record, ensure_ascii=True) + "\n")
                else:
                    record["related_pdf_links"] = json.dumps(
                        record["related_pdf_links"], ensure_ascii=True
                    )
                    csv_writer.writerow(record)
                out.flush()
                seen.add(record["_id"])
                count += 1
                if args.sleep:
                    time.sleep(args.sleep)

    out.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
