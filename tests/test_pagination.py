import unittest

from orders.pagination import page


class PageTest(unittest.TestCase):
    def test_pages_are_counted_from_one(self):
        items = list(range(25))
        self.assertEqual(page(items, 1, 10), (list(range(10)), True))
        self.assertEqual(page(items, 3, 10), ([20, 21, 22, 23, 24], False))

    def test_a_page_past_the_end_is_empty(self):
        self.assertEqual(page(list(range(25)), 4, 10), ([], False))
