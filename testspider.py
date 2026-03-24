from urllib.parse import urlparse

import scrapy
from scrapy_playwright.page import PageMethod


class GenericVenueSpider(scrapy.Spider):
    name = "generic_venue"

    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 0.25,
        "AUTOTHROTTLE_ENABLED": True,
        "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "PLAYWRIGHT_BROWSER_TYPE": "chromium",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
    }

    def __init__(
        self,
        start_url=None,
        max_depth=2,
        max_pages=40,
        include_patterns=None,
        exclude_patterns=None,
        wait_ms=1500,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        if not start_url:
            raise ValueError("Pass -a start_url=https://example.com")

        parsed = urlparse(start_url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError("start_url must be a full URL, e.g. https://example.com")

        self.start_urls = [start_url]
        self.allowed_domains = [parsed.netloc]
        self.max_depth = int(max_depth)
        self.max_pages = int(max_pages)
        self.include_patterns = self._split_csv(include_patterns)
        self.exclude_patterns = self._split_csv(exclude_patterns)
        self.wait_ms = int(wait_ms)
        self.page_count = 0
        self.seen_urls = set()

    def start_requests(self):
        for url in self.start_urls:
            yield self._make_request(url, depth=0)

    def parse(self, response):
        current_depth = response.meta.get("depth", 0)

        if self.page_count >= self.max_pages:
            return

        self.seen_urls.add(response.url)
        self.page_count += 1

        yield {
            "url": response.url,
            "status": response.status,
            "title": self._clean_text(response.css("title::text").get()),
            "meta_description": self._clean_text(
                response.css('meta[name="description"]::attr(content)').get()
            ),
            "retrieved_at": response.headers.get("Date", b"").decode("utf-8", "ignore"),
            "depth": current_depth,
            "headings": self._extract_text_list(
                response.css("h1::text, h2::text, h3::text")
            ),
            "paragraphs": self._extract_text_list(response.css("main p::text, article p::text, p::text")),
            "list_items": self._extract_text_list(response.css("main li::text, article li::text, li::text")),
            "links": self._extract_links(response),
            "structured_text": self._build_structured_text(response),
        }

        if current_depth >= self.max_depth:
            return

        discovered_urls = []
        for href in response.css('a::attr(href)').getall():
            next_url = response.urljoin(href)
            if not self._should_follow(next_url):
                continue
            if next_url in self.seen_urls:
                continue

            discovered_urls.append(next_url)
            yield self._make_request(next_url, depth=current_depth + 1)

        if not discovered_urls and current_depth == 0:
            for next_url in self._guess_routes(response.url):
                if not self._should_follow(next_url):
                    continue
                if next_url in self.seen_urls:
                    continue
                yield self._make_request(next_url, depth=current_depth + 1)

    def _extract_links(self, response):
        seen = set()
        links = []

        for anchor in response.css("a"):
            href = anchor.attrib.get("href")
            if not href:
                continue

            url = response.urljoin(href)
            if url in seen:
                continue

            seen.add(url)
            text = self._clean_text(" ".join(anchor.css("::text").getall()))
            links.append({"text": text, "url": url})

        return links

    def _build_structured_text(self, response):
        blocks = [
            f"URL: {response.url}",
            f"TITLE: {self._clean_text(response.css('title::text').get())}",
        ]

        meta_description = self._clean_text(
            response.css('meta[name="description"]::attr(content)').get()
        )
        if meta_description:
            blocks.append(f"META: {meta_description}")

        for text in self._extract_text_list(response.css("h1::text")):
            blocks.append(f"H1: {text}")
        for text in self._extract_text_list(response.css("h2::text")):
            blocks.append(f"H2: {text}")
        for text in self._extract_text_list(response.css("h3::text")):
            blocks.append(f"H3: {text}")
        for text in self._extract_text_list(response.css("main p::text, article p::text, p::text")):
            blocks.append(f"P: {text}")
        for text in self._extract_text_list(response.css("main li::text, article li::text, li::text")):
            blocks.append(f"LI: {text}")

        for link in self._extract_links(response):
            if link["text"]:
                blocks.append(f"A: {link['text']} -> {link['url']}")

        return "\n".join(blocks)

    def _make_request(self, url, depth):
        return scrapy.Request(
            url,
            callback=self.parse,
            meta={
                "depth": depth,
                "playwright": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_load_state", "networkidle"),
                    PageMethod("wait_for_timeout", self.wait_ms),
                ],
            },
        )

    def _guess_routes(self, base_url):
        parsed = urlparse(base_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        candidates = [
            "/events",
            "/event",
            "/calendar",
            "/program",
            "/lineup",
            "/tickets",
            "/ticketshop",
            "/shop",
            "/about",
        ]
        return [origin + path for path in candidates]

    def _should_follow(self, url):
        parsed = urlparse(url)

        if parsed.scheme not in {"http", "https"}:
            return False
        if parsed.netloc not in self.allowed_domains:
            return False

        lowered = url.lower()

        if self.exclude_patterns and any(pattern in lowered for pattern in self.exclude_patterns):
            return False

        if self.include_patterns and not any(
            pattern in lowered for pattern in self.include_patterns
        ):
            return False

        return True

    def _extract_text_list(self, selector):
        values = []
        seen = set()

        for raw in selector.getall():
            text = self._clean_text(raw)
            if not text or text in seen:
                continue
            seen.add(text)
            values.append(text)

        return values

    def _clean_text(self, value):
        if not value:
            return None

        text = " ".join(value.split()).strip()
        return text or None

    def _split_csv(self, value):
        if not value:
            return []
        return [part.strip().lower() for part in value.split(",") if part.strip()]
