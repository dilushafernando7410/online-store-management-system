from decimal import Decimal

from psycopg import Connection

from app.database.connection import get_connection
from app.exceptions import ConflictError, NotFoundError
from app.models.order import Order, OrderStatus
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order_schema import OrderCreate

# An order moves forward one step at a time.
NEXT_STATUS = {
    OrderStatus.PENDING: OrderStatus.CONFIRMED,
    OrderStatus.CONFIRMED: OrderStatus.PROCESSING,
    OrderStatus.PROCESSING: OrderStatus.SHIPPED,
    OrderStatus.SHIPPED: OrderStatus.DELIVERED,
}

# An order can be cancelled only before it is shipped.
CANCELLABLE = {OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PROCESSING}


class OrderService:
    def __init__(self) -> None:
        self.orders = OrderRepository()
        self.products = ProductRepository()
        self.customers = CustomerRepository()

    def create(self, data: OrderCreate) -> Order:
        """Create an order and reduce the stock in one transaction.

        If any step raises an exception, get_connection() rolls everything back.
        """
        # If the same product is listed twice, add the quantities together.
        quantities: dict[int, int] = {}
        for item in data.items:
            quantities[item.product_id] = quantities.get(item.product_id, 0) + item.quantity

        with get_connection() as conn:
            if self.customers.get_by_id(conn, data.customer_id) is None:
                raise NotFoundError(f"Customer {data.customer_id} not found")

            # Lock the products so that nobody else can change their stock now.
            products = self.products.get_many_for_update(conn, list(quantities))

            missing = sorted(set(quantities) - {product.product_id for product in products})
            if missing:
                raise NotFoundError(f"Products not found: {', '.join(map(str, missing))}")

            for product in products:
                requested = quantities[product.product_id]
                if requested > product.stock_quantity:
                    raise ConflictError(
                        f"Insufficient stock for '{product.product_name}' "
                        f"(product {product.product_id}): requested {requested}, "
                        f"available {product.stock_quantity}"
                    )

            # The total uses the prices in the database, never the client's.
            total = sum(
                (product.price * quantities[product.product_id] for product in products),
                Decimal("0"),
            )

            order = self.orders.create(conn, data.customer_id, total)
            for product in products:
                quantity = quantities[product.product_id]
                item = self.orders.create_item(
                    conn,
                    order.order_id,
                    product.product_id,
                    quantity,
                    product.price,
                    product.price * quantity,
                )
                order.items.append(item)
                self.products.change_stock(conn, product.product_id, -quantity)
            return order

    def get_all(self) -> list[Order]:
        with get_connection() as conn:
            return self.orders.get_all(conn)

    def get_by_id(self, order_id: int) -> Order:
        with get_connection() as conn:
            order = self.orders.get_by_id(conn, order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order

    def get_by_customer(self, customer_id: int) -> list[Order]:
        with get_connection() as conn:
            if self.customers.get_by_id(conn, customer_id) is None:
                raise NotFoundError(f"Customer {customer_id} not found")
            return self.orders.get_by_customer(conn, customer_id)

    def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        # Cancelling must also restore stock, so it always uses the cancel logic.
        if new_status == OrderStatus.CANCELLED:
            return self.cancel(order_id)

        with get_connection() as conn:
            order = self._get_locked_order(conn, order_id)
            allowed = NEXT_STATUS.get(order.order_status)
            if allowed is None:
                raise ConflictError(
                    f"Order {order_id} is {order.order_status.value} "
                    "and its status can no longer change"
                )
            if new_status != allowed:
                raise ConflictError(
                    f"Order {order_id} cannot change from {order.order_status.value} "
                    f"to {new_status.value}. The next status is {allowed.value}"
                )
            self.orders.update_status(conn, order_id, new_status)
            order.order_status = new_status
            return order

    def cancel(self, order_id: int) -> Order:
        """Cancel an order and put its products back in stock, in one transaction."""
        with get_connection() as conn:
            order = self._get_locked_order(conn, order_id)
            if order.order_status not in CANCELLABLE:
                raise ConflictError(
                    f"Order {order_id} is {order.order_status.value} and cannot be cancelled"
                )
            # Items are sorted by product_id, the same lock order as in create().
            for item in order.items:
                self.products.change_stock(conn, item.product_id, item.quantity)
            self.orders.update_status(conn, order_id, OrderStatus.CANCELLED)
            order.order_status = OrderStatus.CANCELLED
            return order

    def _get_locked_order(self, conn: Connection, order_id: int) -> Order:
        order = self.orders.get_by_id_for_update(conn, order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order
