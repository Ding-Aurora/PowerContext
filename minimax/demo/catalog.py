"""Small product catalog with category and status filtering."""


def list_products(products, category=None, status=None):
    if status is not None and status not in ("active", "archived"):
        raise ValueError("status must be None, 'active', or 'archived'")

    return [
        dict(item)
        for item in products
        if (category is None or item["category"] == category)
        and (status is None or item.get("status") == status)
    ]
