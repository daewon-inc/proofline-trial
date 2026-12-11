"""Page-number pagination for in-memory sequences."""


def page(items, number, size):
    """Return page `number` of `items`, counted from 1."""
    start = (number - 1) * size
    return items[start:start + size]
