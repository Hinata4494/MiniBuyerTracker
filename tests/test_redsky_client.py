from crawler.redsky_client import _extract_product, _parse_products

# Shape confirmed against a real plp_search_v2 response.
SAMPLE_ITEM = {
    "tcin": "91315189",
    "item": {
        "product_description": {"title": "MGA&#39;s Miniverse Make It Mini Food Favorites"},
        "enrichment": {
            "buy_url": "https://www.target.com/p/mga-39-s-miniverse-make-it-mini-food-favorites/-/A-91315189",
            "image_info": {
                "primary_image": {"url": "https://target.scene7.com/is/image/Target/GUEST_example"}
            },
        },
    },
    "price": {"current_retail": 9.99, "formatted_current_price": "$9.99"},
}

SAMPLE_PAYLOAD = {"data": {"search": {"products": [SAMPLE_ITEM]}}}


def test_extract_product_parses_known_fields():
    product = _extract_product(SAMPLE_ITEM)
    assert product is not None
    assert product.tcin == "91315189"
    assert product.title == "MGA's Miniverse Make It Mini Food Favorites"  # HTML-unescaped
    assert product.url == "https://www.target.com/p/mga-39-s-miniverse-make-it-mini-food-favorites/-/A-91315189"
    assert product.price == 9.99
    assert product.image_url == "https://target.scene7.com/is/image/Target/GUEST_example"


def test_extract_product_returns_none_without_tcin():
    assert _extract_product({"item": {"product_description": {"title": "No tcin"}}}) is None


def test_extract_product_returns_none_without_title():
    assert _extract_product({"tcin": "123", "item": {}}) is None


def test_parse_products_reads_search_products():
    assert _parse_products(SAMPLE_PAYLOAD) == [SAMPLE_ITEM]


def test_parse_products_handles_missing_shape():
    assert _parse_products({}) == []
