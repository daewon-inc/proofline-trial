"""Records the service stores and the caller it authorizes."""

from dataclasses import dataclass


@dataclass
class Customer:
    id: int
    name: str
    email: str


@dataclass
class Order:
    id: int
    customer_id: int
    total_cents: int
    status: str = "open"


@dataclass(frozen=True)
class Refund:
    customer_id: int
    order_id: int
    amount_cents: int


@dataclass(frozen=True)
class User:
    """The authenticated caller. Staff may read and change every order."""

    customer_id: int
    is_staff: bool = False
