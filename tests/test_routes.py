import unittest

from orders import api, routes
from tests.helpers import ALICE, STAFF, store_with


class RoutesTest(unittest.TestCase):
    def test_get_orders_reads_page_and_size_from_the_query(self):
        body = routes.handle(store_with(orders_for_alice=3), ALICE, "GET", "/orders", {"page": "2", "size": "2"})
        self.assertEqual([item["id"] for item in body["items"]], [102])
        self.assertFalse(body["has_next"])

    def test_post_refund_reaches_refund_in_full(self):
        body = routes.handle(store_with(), STAFF, "POST", "/orders/900/refund", {})
        self.assertEqual(body["status"], "refunded")

    def test_post_refund_with_an_amount_reaches_refund_order(self):
        body = routes.handle(store_with(), STAFF, "POST", "/orders/900/refund", {"amount_cents": "250"})
        self.assertEqual(body["refunded_cents"], 250)

    def test_post_cancel_reaches_cancel_order(self):
        body = routes.handle(store_with(orders_for_alice=1), ALICE, "POST", "/orders/100/cancel", {})
        self.assertEqual(body["status"], "cancelled")

    def test_unknown_path_is_not_found(self):
        with self.assertRaises(api.NotFound):
            routes.handle(store_with(), ALICE, "GET", "/nothing", {})
