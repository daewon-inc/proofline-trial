"""The client shipped to partner integrations. It walks the listing endpoints page by page."""


class OrdersClient:
    def __init__(self, transport):
        """`transport.get(path, params)` sends one request and returns the decoded JSON body."""
        self._transport = transport

    def iter_orders(self, page_size=20):
        """Yield every order of the signed-in customer, oldest first."""
        cursor = None
        while True:
            body = self._transport.get("/orders", {"cursor": cursor, "size": page_size})
            yield from body["items"]
            cursor = body.get("next_cursor")
            if cursor is None:
                return

    def iter_customers(self, page_size=20):
        """Yield every customer. Staff credentials only."""
        cursor = None
        while True:
            body = self._transport.get("/customers", {"cursor": cursor, "size": page_size})
            yield from body["items"]
            cursor = body.get("next_cursor")
            if cursor is None:
                return
