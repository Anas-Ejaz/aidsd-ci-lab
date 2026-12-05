"""Simple inventory functions. stock is a dict of {item: quantity}."""


def add_stock(stock, item, qty):
    """Add qty units of item and return the stock."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty units of item and return the stock."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"cannot remove {qty} {item}: only {held} in stock")
    stock[item] = held - qty
    return stock


def low_stock(stock, threshold):
    """Return the sorted names of items with quantity below threshold."""
    return sorted(item for item, qty in stock.items() if qty < threshold)