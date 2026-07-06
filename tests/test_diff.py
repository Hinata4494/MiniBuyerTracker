from crawler.diff import diff_products
from crawler.redsky_client import Product


def make_product(tcin: str) -> Product:
    return Product(tcin=tcin, title=f"Product {tcin}", url=f"https://www.target.com/p/-/A-{tcin}", price=9.99, image_url=None)


def test_all_new_when_no_existing_tcins():
    fetched = [make_product("1"), make_product("2")]
    result = diff_products(fetched, existing_tcins=set())
    assert {p.tcin for p in result.new} == {"1", "2"}
    assert result.existing == []


def test_all_existing_when_all_tcins_known():
    fetched = [make_product("1"), make_product("2")]
    result = diff_products(fetched, existing_tcins={"1", "2"})
    assert result.new == []
    assert {p.tcin for p in result.existing} == {"1", "2"}


def test_mixed_new_and_existing():
    fetched = [make_product("1"), make_product("2"), make_product("3")]
    result = diff_products(fetched, existing_tcins={"2"})
    assert {p.tcin for p in result.new} == {"1", "3"}
    assert {p.tcin for p in result.existing} == {"2"}


def test_empty_fetched_list():
    result = diff_products([], existing_tcins={"1"})
    assert result.new == []
    assert result.existing == []
