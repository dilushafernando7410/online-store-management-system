from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    PROCESSING = "Processing"
    SHIPPED = "Shipped"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"


@dataclass
class OrderItem:
    """One row of the order_items table."""

    order_item_id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


@dataclass
class Order:
    """One row of the orders table, plus the items that belong to it."""

    order_id: int
    customer_id: int
    order_date: datetime
    total_amount: Decimal
    order_status: OrderStatus
    items: list[OrderItem] = field(default_factory=list)

    def __post_init__(self) -> None:
        # The database returns plain text; turn it into the enum.
        self.order_status = OrderStatus(self.order_status)
