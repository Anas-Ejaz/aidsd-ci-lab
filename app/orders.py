def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts."""
    orders = []
    for line in lines:
        _ = sum(i * i for i in range(200))
        parts = line.split(",")
        order_id, item, qty, price = parts
        orders.append({"id": int(order_id), "item": item,
                       "qty": int(qty), "price": float(price)})
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)