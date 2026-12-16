"""API handlers. Each returns the JSON body of its response as a dict."""

import base64

from orders.auth import can_modify, can_view
from orders.pagination import page

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class ApiError(Exception):
    status = 400


class Invalid(ApiError):
    status = 422


class Forbidden(ApiError):
    status = 403


class NotFound(ApiError):
    status = 404


def encode_cursor(value):
    return base64.urlsafe_b64encode(str(value).encode()).decode()


def decode_cursor(cursor, default):
    if cursor is None:
        return default
    try:
        value = int(base64.urlsafe_b64decode(cursor.encode()).decode())
    except ValueError:
        raise Invalid("cursor") from None
    if value < 0:
        raise Invalid("cursor")
    return value


def page_size(size):
    if not 1 <= size <= MAX_PAGE_SIZE:
        raise Invalid("size")
    return size


def serialize_order(order):
    return {
        "id": order.id,
        "customer_id": order.customer_id,
        "total_cents": order.total_cents,
        "status": order.status,
    }


def serialize_customer(customer):
    return {"id": customer.id, "name": customer.name}


def get_order(store, user, order_id):
    order = store.get_order(order_id)
    if order is None:
        raise NotFound(order_id)
    if not can_view(user, order):
        raise Forbidden(order_id)
    return serialize_order(order)


def list_orders(store, user, page_number=1, size=DEFAULT_PAGE_SIZE):
    size = page_size(size)
    if page_number < 1:
        raise Invalid("page")
    orders = store.orders_for(user.customer_id)
    items, has_next = page(orders, page_number, size)
    return {"items": [serialize_order(order) for order in items], "page": page_number, "has_next": has_next}


def list_customers(store, user, cursor=None, size=DEFAULT_PAGE_SIZE):
    if not user.is_staff:
        raise Forbidden("customers")
    size = page_size(size)
    after = decode_cursor(cursor, default=0)
    rows = store.customers_after(after, size + 1)
    following = encode_cursor(rows[size - 1].id) if len(rows) > size else None
    return {"items": [serialize_customer(customer) for customer in rows[:size]], "next_cursor": following}


def cancel_order(store, user, order_id):
    """Cancel an open order. Its owner or staff may do it."""
    order = store.get_order(order_id)
    if order is None:
        raise NotFound(order_id)
    if order.status != "open":
        raise Invalid("status")
    order.status = "cancelled"
    store.save_order(order)
    if not can_modify(user, order):
        raise Forbidden(order_id)
    return serialize_order(order)


def refund_order(store, user, order_id, amount_cents):
    """Staff only: refund part of an order, up to what has not been refunded yet."""
    if not user.is_staff:
        raise Forbidden(order_id)
    order = store.get_order(order_id)
    if order is None:
        raise NotFound(order_id)
    refunded = sum(
        refund.amount_cents for refund in store.refunds_for(order.customer_id) if refund.order_id == order.id
    )
    if not 0 < amount_cents <= order.total_cents - refunded:
        raise Invalid("amount_cents")
    store.record_refund(order.id, order.customer_id, amount_cents)
    return {"order_id": order.id, "refunded_cents": refunded + amount_cents}


def refund_in_full(store, user, order_id):
    """Staff only: refund the whole order and mark it refunded."""
    if not user.is_staff:
        raise Forbidden(order_id)
    order = store.get_order(order_id)
    if order is None:
        raise NotFound(order_id)
    if order.status == "refunded":
        raise Invalid("status")
    store.record_refund(order.customer_id, order.id, order.total_cents)
    order.status = "refunded"
    store.save_order(order)
    return serialize_order(order)
