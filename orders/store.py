"""In-memory store. The service keeps one per process; tests build their own."""

from orders.models import Refund


class Store:
    def __init__(self):
        self._customers = {}
        self._orders = {}
        self._refunds = []

    def add_customer(self, customer):
        self._customers[customer.id] = customer

    def add_order(self, order):
        self._orders[order.id] = order

    def get_order(self, order_id):
        return self._orders.get(order_id)

    def save_order(self, order):
        self._orders[order.id] = order

    def orders_for(self, customer_id):
        """A customer's orders, oldest first."""
        return [order for _, order in sorted(self._orders.items()) if order.customer_id == customer_id]

    def customers_after(self, after_id, limit):
        """Up to `limit` customers whose id is greater than `after_id`, by id."""
        ids = sorted(customer_id for customer_id in self._customers if customer_id > after_id)
        return [self._customers[customer_id] for customer_id in ids[:limit]]

    def record_refund(self, customer_id, order_id, amount_cents):
        self._refunds.append(Refund(customer_id, order_id, amount_cents))

    def refunds_for(self, customer_id):
        return [refund for refund in self._refunds if refund.customer_id == customer_id]
