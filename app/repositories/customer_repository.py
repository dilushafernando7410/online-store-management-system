from psycopg import Connection
from psycopg.rows import class_row

from app.models.customer import Customer


class CustomerRepository:
    """Raw SQL for the customers table."""

    def create(
        self,
        conn: Connection,
        full_name: str,
        email: str,
        contact_number: str,
        delivery_address: str,
    ) -> Customer:
        with conn.cursor(row_factory=class_row(Customer)) as cur:
            cur.execute(
                """
                INSERT INTO customers (full_name, email, contact_number, delivery_address)
                VALUES (%s, %s, %s, %s)
                RETURNING customer_id, full_name, email, contact_number,
                          delivery_address, created_date
                """,
                (full_name, email, contact_number, delivery_address),
            )
            return cur.fetchone()

    def get_all(self, conn: Connection) -> list[Customer]:
        with conn.cursor(row_factory=class_row(Customer)) as cur:
            cur.execute(
                """
                SELECT customer_id, full_name, email, contact_number,
                       delivery_address, created_date
                FROM customers
                ORDER BY customer_id
                """
            )
            return cur.fetchall()

    def get_by_id(self, conn: Connection, customer_id: int) -> Customer | None:
        with conn.cursor(row_factory=class_row(Customer)) as cur:
            cur.execute(
                """
                SELECT customer_id, full_name, email, contact_number,
                       delivery_address, created_date
                FROM customers
                WHERE customer_id = %s
                """,
                (customer_id,),
            )
            return cur.fetchone()

    def get_by_email(self, conn: Connection, email: str) -> Customer | None:
        with conn.cursor(row_factory=class_row(Customer)) as cur:
            cur.execute(
                """
                SELECT customer_id, full_name, email, contact_number,
                       delivery_address, created_date
                FROM customers
                WHERE email = %s
                """,
                (email,),
            )
            return cur.fetchone()

    def update(
        self,
        conn: Connection,
        customer_id: int,
        full_name: str,
        email: str,
        contact_number: str,
        delivery_address: str,
    ) -> Customer | None:
        with conn.cursor(row_factory=class_row(Customer)) as cur:
            cur.execute(
                """
                UPDATE customers
                SET full_name = %s, email = %s, contact_number = %s, delivery_address = %s
                WHERE customer_id = %s
                RETURNING customer_id, full_name, email, contact_number,
                          delivery_address, created_date
                """,
                (full_name, email, contact_number, delivery_address, customer_id),
            )
            return cur.fetchone()

    def delete(self, conn: Connection, customer_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
            return cur.rowcount > 0

    def has_orders(self, conn: Connection, customer_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM orders WHERE customer_id = %s)",
                (customer_id,),
            )
            return cur.fetchone()[0]
