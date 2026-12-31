from decimal import Decimal

from psycopg import Connection
from psycopg.rows import class_row

from app.models.product import Product


class ProductRepository:
    """Raw SQL for the products table."""

    def create(
        self,
        conn: Connection,
        name: str,
        description: str | None,
        price: Decimal,
        stock_quantity: int,
        category_id: int,
    ) -> Product:
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                INSERT INTO products
                    (product_name, description, price, stock_quantity, category_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING product_id, product_name, description, price,
                          stock_quantity, category_id, created_date
                """,
                (name, description, price, stock_quantity, category_id),
            )
            return cur.fetchone()

    def get_all(self, conn: Connection) -> list[Product]:
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                SELECT product_id, product_name, description, price,
                       stock_quantity, category_id, created_date
                FROM products
                ORDER BY product_id
                """
            )
            return cur.fetchall()

    def get_by_category(self, conn: Connection, category_id: int) -> list[Product]:
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                SELECT product_id, product_name, description, price,
                       stock_quantity, category_id, created_date
                FROM products
                WHERE category_id = %s
                ORDER BY product_id
                """,
                (category_id,),
            )
            return cur.fetchall()

    def get_by_id(self, conn: Connection, product_id: int) -> Product | None:
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                SELECT product_id, product_name, description, price,
                       stock_quantity, category_id, created_date
                FROM products
                WHERE product_id = %s
                """,
                (product_id,),
            )
            return cur.fetchone()

    def get_many_for_update(self, conn: Connection, product_ids: list[int]) -> list[Product]:
        """Read products and lock their rows until the transaction ends.

        FOR UPDATE makes a second order for the same product wait, so two
        customers cannot both buy the last item. Locking in product_id order
        stops two orders from blocking each other forever (a deadlock).
        """
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                SELECT product_id, product_name, description, price,
                       stock_quantity, category_id, created_date
                FROM products
                WHERE product_id = ANY(%s)
                ORDER BY product_id
                FOR UPDATE
                """,
                (product_ids,),
            )
            return cur.fetchall()

    def update(
        self,
        conn: Connection,
        product_id: int,
        name: str,
        description: str | None,
        price: Decimal,
        stock_quantity: int,
        category_id: int,
    ) -> Product | None:
        with conn.cursor(row_factory=class_row(Product)) as cur:
            cur.execute(
                """
                UPDATE products
                SET product_name = %s, description = %s, price = %s,
                    stock_quantity = %s, category_id = %s
                WHERE product_id = %s
                RETURNING product_id, product_name, description, price,
                          stock_quantity, category_id, created_date
                """,
                (name, description, price, stock_quantity, category_id, product_id),
            )
            return cur.fetchone()

    def change_stock(self, conn: Connection, product_id: int, change: int) -> None:
        """Add to the stock (positive change) or take from it (negative change)."""
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE products
                SET stock_quantity = stock_quantity + %s
                WHERE product_id = %s
                """,
                (change, product_id),
            )

    def delete(self, conn: Connection, product_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            return cur.rowcount > 0

    def has_orders(self, conn: Connection, product_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM order_items WHERE product_id = %s)",
                (product_id,),
            )
            return cur.fetchone()[0]
