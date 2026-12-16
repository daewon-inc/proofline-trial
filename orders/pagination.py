"""Page-number pagination for in-memory sequences."""


def page(items, number, size):
    """Return page `number` of `items`, counted from 1, and whether a later page exists."""
    start = (number - 1) * size
    end = start + size
    has_next = end <= len(items)
    return items[start:end], has_next
