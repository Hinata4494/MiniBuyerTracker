from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DiffResult:
    new: list
    existing: list


def diff_products(fetched: list, existing_tcins: set[str]) -> DiffResult:
    """Partition freshly fetched products into new vs. already-known.

    Pure function, no I/O — `fetched` items must expose a `.tcin` attribute.
    """
    new = []
    existing = []
    for product in fetched:
        if product.tcin in existing_tcins:
            existing.append(product)
        else:
            new.append(product)
    return DiffResult(new=new, existing=existing)
