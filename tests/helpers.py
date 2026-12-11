from orders.models import Customer, Order, User
from orders.store import Store

ALICE = User(customer_id=1)
BOB = User(customer_id=2)
STAFF = User(customer_id=0, is_staff=True)


def store_with(orders_for_alice=0, customers=2):
    """A store with `customers` customers; customer 1 owns `orders_for_alice` orders and customer 2 owns one."""
    store = Store()
    for customer_id in range(1, customers + 1):
        store.add_customer(Customer(customer_id, f"Customer {customer_id}", f"c{customer_id}@example.test"))
    for index in range(orders_for_alice):
        store.add_order(Order(id=100 + index, customer_id=1, total_cents=1000 + index))
    store.add_order(Order(id=900, customer_id=2, total_cents=5000))
    return store
