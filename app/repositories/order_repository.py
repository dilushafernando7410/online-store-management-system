from decimal import Decimal

from psycopg import Connection
from psycopg.rows import class_row

from app.models.order import Order, OrderItem, OrderStatus


class OrderRepository:
    """Raw SQL for the orders and order_items tables."""

    def create(self, conn: Connection, customer_id: int, total_amount: Decimal) -> Order:
        """Insert the order row. The status defaults to 'Pending' in the database."""
        with conn.cursor(row_factory=class_row(Order)) as cur:
            cur.execute(
                """
                INSERT INTO orders (customer_id, total_amount)
                VALUES (%s, %s)
                RETURNING order_id, customer_id, order_date, total_amount, order_status
                """,
                (customer_id, total_amount),
            )
            return cur.fetchone()

    def create_item(
        self,
        conn: Connection,
        order_id: int,
        product_id: int,
        quantity: int,
        unit_price: Decimal,
        subtotal: Decimal,
    ) -> OrderItem:
        with conn.cursor(row_factory=class_row(OrderItem)) as cur:
            cur.execute(
                """
                INSERT INTO order_items
                    (order_id, product_id, quantity, unit_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING order_item_id, order_id, product_id, quantity,
                          unit_price, subtotal
                """,
                (order_id, product_id, quantity, unit_price, subtotal),
            )
            return cur.fetchone()

    def get_all(self, conn: Connection) -> list[Order]:
        with conn.cursor(row_factory=class_row(Order)) as cur:
            cur.execute(
                """
                SELECT order_id, customer_id, order_date, total_amount, order_status
                FROM orders
                ORDER BY order_id
                """
            )
            orders = cur.fetchall()
        return self._attach_items(conn, orders)

    def get_by_customer(self, conn: Connection, customer_id: int) -> list[Order]:
        with conn.cursor(row_factory=class_row(Order)) as cur:
            cur.execute(
                """
                SELECT order_id, customer_id, order_date, total_amount, order_status
                FROM orders
                WHERE customer_id = %s
                ORDER BY order_id
                """,
                (customer_id,),
            )
            orders = cur.fetchall()
        return self._attach_items(conn, orders)

    def get_by_id(self, conn: Connection, order_id: int) -> Order | None:
        with conn.cursor(row_factory=class_row(Order)) as cur:
            cur.execute(
                """
                SELECT order_id, customer_id, order_date, total_amount, order_status
                FROM orders
                WHERE order_id = %s
                """,
                (order_id,),
            )
            order = cur.fetchone()
        if order is not None:
            self._attach_items(conn, [order])
        return order

    def get_by_id_for_update(self, conn: Connection, order_id: int) -> Order | None:
        """Read an order and lock its row until the transaction ends.

        This stops two requests from cancelling the same order at the same
        time, which would restore the stock twice.
        """
        with conn.cursor(row_factory=class_row(Order)) as cur:
            cur.execute(
                """
                SELECT order_id, customer_id, order_date, total_amount, order_status
                FROM orders
                WHERE order_id = %s
                FOR UPDATE
                """,
                (order_id,),
            )
            order = cur.fetchone()
        if order is not None:
            self._attach_items(conn, [order])
        return order

    def update_status(self, conn: Connection, order_id: int, status: OrderStatus) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE orders SET order_status = %s WHERE order_id = %s",
                (status.value, order_id),
            )

    def _attach_items(self, conn: Connection, orders: list[Order]) -> list[Order]:
        """Load the items of all given orders with one query and add them to the orders."""
        orders_by_id = {order.order_id: order for order in orders}
        with conn.cursor(row_factory=class_row(OrderItem)) as cur:
            cur.execute(
                """
                SELECT order_item_id, order_id, product_id, quantity, unit_price, subtotal
                FROM order_items
                WHERE order_id = ANY(%s)
                ORDER BY product_id
                """,
                (list(orders_by_id),),
            )
            for item in cur.fetchall():
                orders_by_id[item.order_id].items.append(item)
        return orders
