import unittest

from orders import api, routes
from tests.helpers import ALICE, STAFF, store_with


class RoutesTest(unittest.TestCase):
    def test_get_orders_reads_size_from_the_query(self):
        body = routes.handle(store_with(orders_for_alice=3), ALICE, "GET", "/orders", {"size": "2"})
        self.assertEqual(len(body["items"]), 2)

    def test_post_refund_reaches_refund_in_full(self):
        body = routes.handle(store_with(), STAFF, "POST", "/orders/900/refund", {})
        self.assertEqual(body["status"], "refunded")

    def test_unknown_path_is_not_found(self):
        with self.assertRaises(api.NotFound):
            routes.handle(store_with(), ALICE, "GET", "/nothing", {})
