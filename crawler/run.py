from __future__ import annotations

import sys

from crawler import config, db
from crawler.diff import diff_products
from crawler.redsky_client import BlockedError, fetch_miniverse_products


def main() -> None:
    debug_dump_path = config.REPO_ROOT / "data" / "last_raw_response.json"

    try:
        products = fetch_miniverse_products(debug_dump_path=debug_dump_path)
    except BlockedError as e:
        print(f"FAILED: {e}", file=sys.stderr)
        sys.exit(1)

    with db.get_connection() as conn:
        db.init_schema(conn)
        run_id = db.start_run(conn)

        existing_tcins = db.get_existing_tcins(conn)
        result = diff_products(products, existing_tcins)

        for product in result.new:
            db.upsert_product(conn, product, run_id, is_new=True)
        for product in result.existing:
            db.upsert_product(conn, product, run_id, is_new=False)

        db.finish_run(
            conn,
            run_id,
            products_seen=len(products),
            new_products_count=len(result.new),
        )

    print(f"Run #{run_id}: saw {len(products)} products, {len(result.new)} new.")
    if result.new:
        print("New products:")
        for product in result.new:
            print(f"  - {product.title} ({product.url})")


if __name__ == "__main__":
    main()
