"""Who may read or change an order."""


def can_view(user, order):
    return user.is_staff or order.customer_id == user.customer_id


def can_modify(user, order):
    return user.is_staff or order.customer_id == user.customer_id
