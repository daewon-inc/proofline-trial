import unittest

from orders.client import OrdersClient


class RecordedTransport:
    """Replays recorded response bodies in order and keeps the requests it received."""

    def __init__(self, bodies):
        self._bodies = list(bodies)
        self.requests = []

    def get(self, path, params):
        self.requests.append((path, dict(params)))
        return self._bodies.pop(0)


class OrdersClientTest(unittest.TestCase):
    def test_iter_orders_follows_next_cursor_until_it_is_null(self):
        transport = RecordedTransport([
            {"items": [{"id": 100}, {"id": 101}], "next_cursor": "Mg=="},
            {"items": [{"id": 102}], "next_cursor": None},
        ])
        orders = list(OrdersClient(transport).iter_orders(page_size=2))
        self.assertEqual([order["id"] for order in orders], [100, 101, 102])
        self.assertEqual(transport.requests[1], ("/orders", {"cursor": "Mg==", "size": 2}))

    def test_iter_customers_follows_next_cursor_until_it_is_null(self):
        transport = RecordedTransport([
            {"items": [{"id": 1}], "next_cursor": "MQ=="},
            {"items": [{"id": 2}], "next_cursor": None},
        ])
        customers = list(OrdersClient(transport).iter_customers(page_size=1))
        self.assertEqual([customer["id"] for customer in customers], [1, 2])
