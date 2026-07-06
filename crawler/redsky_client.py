"""Fetches MGA's Miniverse product listings from Target's internal
"Redsky" JSON API (plp_search_v2), using a real headless browser
(Playwright) rather than plain HTTP requests.

Target's redsky.target.com endpoints sit behind PerimeterX bot detection.
Testing showed plain `requests` calls AND a full real headless Chromium
request both get a 403 + captcha response from cloud/datacenter IPs. A
real browser session, run from a normal residential network, is the most
reliable way to get past this. If bot detection still triggers, this
module raises BlockedError with a clear message rather than returning an
empty/misleading result.
"""

from __future__ import annotations

import html
import json
import time
import urllib.parse
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

from crawler import config


class BlockedError(RuntimeError):
    """Raised when Target's bot detection blocks a request."""


@dataclass
class Product:
    tcin: str
    title: str
    url: str
    price: float | None
    image_url: str | None


def _is_captcha_response(status: int, body: dict[str, Any]) -> bool:
    return status == 403 or "captchaRelativeURL" in body


def _extract_product(item: dict[str, Any]) -> Product | None:
    tcin = item.get("tcin")
    if not tcin:
        return None

    inner_item = item.get("item", {})
    enrichment = inner_item.get("enrichment", {})

    title = inner_item.get("product_description", {}).get("title")
    if title:
        title = html.unescape(title)

    relative_url = enrichment.get("buy_url")
    if relative_url and relative_url.startswith("http"):
        url = relative_url
    elif relative_url:
        url = f"https://www.target.com{relative_url}"
    else:
        url = f"https://www.target.com/p/-/A-{tcin}"

    price = (
        item.get("price", {}).get("current_retail")
        or item.get("price", {}).get("formatted_current_price")
    )
    if isinstance(price, str):
        price = price.replace("$", "").strip()
    try:
        price = float(price) if price is not None else None
    except (TypeError, ValueError):
        price = None

    image_url = enrichment.get("image_info", {}).get("primary_image", {}).get("url")

    if not title:
        return None

    return Product(tcin=str(tcin), title=title, url=url, price=price, image_url=image_url)


def _parse_products(payload: dict[str, Any]) -> list[dict[str, Any]]:
    search = payload.get("data", {}).get("search", {})
    return search.get("products", [])


def fetch_miniverse_products(debug_dump_path: Path | None = None) -> list[Product]:
    """Fetch every MGA's Miniverse product currently listed on Target.

    Raises BlockedError if Target's bot detection blocks the request.
    """
    products: list[Product] = []
    seen_tcins: set[str] = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            context = browser.new_context(user_agent=config.USER_AGENT)
            Stealth().apply_stealth_sync(context)
            page = context.new_page()

            captured: list[Any] = []
            page.on(
                "response",
                lambda resp: captured.append(resp) if "plp_search_v2" in resp.url else None,
            )

            page.goto(config.BRAND_PAGE_URL, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(1000)

            if not captured:
                raise BlockedError(
                    "Target never made a plp_search_v2 request while loading the "
                    "brand page — the page layout may have changed."
                )

            # The page can fire more than one plp_search_v2 request (e.g. a
            # duplicated/aborted prefetch); use the first one that actually
            # succeeded rather than assuming captured[0] is it.
            first_response = None
            body: dict[str, Any] = {}
            last_status = None
            for resp in captured:
                last_status = resp.status
                try:
                    candidate_body = resp.json()
                except Exception:
                    continue
                if not _is_captcha_response(resp.status, candidate_body):
                    first_response = resp
                    body = candidate_body
                    break

            if first_response is None:
                raise BlockedError(
                    f"Target blocked this request with a captcha challenge (status {last_status}). "
                    "This usually means bot detection flagged the request (IP reputation or "
                    "browser fingerprinting). Try running the crawler from a normal home "
                    "network, and make sure playwright-stealth is installed."
                )

            base_params = dict(
                urllib.parse.parse_qsl(urllib.parse.urlparse(first_response.url).query)
            )

            offset = 0
            for page_num in range(config.MAX_PAGES):
                if page_num == 0:
                    payload = body
                else:
                    params = {**base_params, "offset": str(offset), "count": str(config.PAGE_SIZE)}
                    url = f"{config.PLP_SEARCH_ENDPOINT}?{urllib.parse.urlencode(params)}"
                    resp = page.goto(url, timeout=30000)
                    try:
                        payload = resp.json()
                    except Exception:
                        payload = {}
                    if _is_captcha_response(resp.status, payload):
                        raise BlockedError(
                            f"Target blocked a paginated request with a captcha challenge "
                            f"(status {resp.status}, offset {offset})."
                        )
                    time.sleep(config.REQUEST_DELAY_SECONDS)

                items = _parse_products(payload)
                if debug_dump_path and page_num == 0:
                    debug_dump_path.write_text(json.dumps(payload, indent=2))

                if not items:
                    break

                for item in items:
                    product = _extract_product(item)
                    if product and product.tcin not in seen_tcins:
                        seen_tcins.add(product.tcin)
                        products.append(product)

                if len(items) < config.PAGE_SIZE:
                    break
                offset += config.PAGE_SIZE
        finally:
            browser.close()

    return products
