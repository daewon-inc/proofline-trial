import unittest

from orders import api
from tests.helpers import ALICE, BOB, STAFF, store_with


class ListOrdersTest(unittest.TestCase):
    def test_walks_pages_by_number(self):
        store = store_with(orders_for_alice=25)
        first = api.list_orders(store, ALICE, size=10)
        self.assertEqual(len(first["items"]), 10)
        self.assertTrue(first["has_next"])
        third = api.list_orders(store, ALICE, page_number=3, size=10)
        self.assertEqual(len(third["items"]), 5)
        self.assertEqual(third["page"], 3)
        self.assertFalse(third["has_next"])

    def test_refuses_a_page_before_the_first(self):
        with self.assertRaises(api.Invalid):
            api.list_orders(store_with(), ALICE, page_number=0)

    def test_lists_only_the_callers_orders(self):
        store = store_with(orders_for_alice=3)
        self.assertEqual([item["id"] for item in api.list_orders(store, BOB)["items"]], [900])

    def test_refuses_an_out_of_range_size(self):
        with self.assertRaises(api.Invalid):
            api.list_orders(store_with(), ALICE, size=0)


class ListCustomersTest(unittest.TestCase):
    def test_walks_customers_by_id(self):
        store = store_with(customers=5)
        first = api.list_customers(store, STAFF, size=2)
        self.assertEqual([item["id"] for item in first["items"]], [1, 2])
        second = api.list_customers(store, STAFF, cursor=first["next_cursor"], size=2)
        third = api.list_customers(store, STAFF, cursor=second["next_cursor"], size=2)
        self.assertEqual([item["id"] for item in third["items"]], [5])
        self.assertIsNone(third["next_cursor"])

    def test_is_staff_only(self):
        with self.assertRaises(api.Forbidden):
            api.list_customers(store_with(), ALICE)

    def test_refuses_a_cursor_it_did_not_issue(self):
        for cursor in ("not-a-cursor", api.encode_cursor(-1), api.encode_cursor("x")):
            with self.assertRaises(api.Invalid):
                api.list_customers(store_with(), STAFF, cursor=cursor)


class OrderTest(unittest.TestCase):
    def test_get_order_refuses_another_customers_order(self):
        with self.assertRaises(api.Forbidden):
            api.get_order(store_with(), ALICE, 900)

    def test_cancel_order_marks_an_open_order_cancelled(self):
        store = store_with(orders_for_alice=1)
        self.assertEqual(api.cancel_order(store, ALICE, 100)["status"], "cancelled")
        with self.assertRaises(api.Invalid):
            api.cancel_order(store, ALICE, 100)

    def test_cancel_order_refuses_another_customers_order(self):
        with self.assertRaises(api.Forbidden):
            api.cancel_order(store_with(), ALICE, 900)

    def test_refund_order_refunds_part_of_an_order(self):
        body = api.refund_order(store_with(), STAFF, 900, 1500)
        self.assertEqual(body, {"order_id": 900, "refunded_cents": 1500})

    def test_refund_order_refuses_more_than_the_total_and_non_staff(self):
        with self.assertRaises(api.Invalid):
            api.refund_order(store_with(), STAFF, 900, 5001)
        with self.assertRaises(api.Forbidden):
            api.refund_order(store_with(), BOB, 900, 100)

    def test_refund_in_full_records_the_refund(self):
        store = store_with()
        body = api.refund_in_full(store, STAFF, 900)
        self.assertEqual(body["status"], "refunded")
        self.assertEqual([refund.amount_cents for refund in store.refunds_for(2)], [5000])
