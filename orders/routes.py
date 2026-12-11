"""Maps a request to its handler. `params` holds the query string or the JSON body."""

import re

from orders import api

ORDER = re.compile(r"/orders/(\d+)")
ORDER_REFUND = re.compile(r"/orders/(\d+)/refund")


def handle(store, user, method, path, params):
    if (method, path) == ("GET", "/orders"):
        return api.list_orders(
            store, user, page_number=int(params.get("page", 1)), size=int(params.get("size", api.DEFAULT_PAGE_SIZE))
        )
    if (method, path) == ("GET", "/customers"):
        return api.list_customers(
            store, user, cursor=params.get("cursor"), size=int(params.get("size", api.DEFAULT_PAGE_SIZE))
        )
    if method == "GET" and (match := ORDER.fullmatch(path)):
        return api.get_order(store, user, int(match[1]))
    if method == "POST" and (match := ORDER_REFUND.fullmatch(path)):
        return api.refund_in_full(store, user, int(match[1]))
    raise api.NotFound(path)
