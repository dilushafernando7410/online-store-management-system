from psycopg import Connection
from psycopg.rows import class_row

from app.models.category import Category


class CategoryRepository:
    """Raw SQL for the categories table."""

    def create(self, conn: Connection, name: str, description: str | None) -> Category:
        with conn.cursor(row_factory=class_row(Category)) as cur:
            cur.execute(
                """
                INSERT INTO categories (category_name, description)
                VALUES (%s, %s)
                RETURNING category_id, category_name, description, created_date
                """,
                (name, description),
            )
            return cur.fetchone()

    def get_all(self, conn: Connection) -> list[Category]:
        with conn.cursor(row_factory=class_row(Category)) as cur:
            cur.execute(
                """
                SELECT category_id, category_name, description, created_date
                FROM categories
                ORDER BY category_id
                """
            )
            return cur.fetchall()

    def get_by_id(self, conn: Connection, category_id: int) -> Category | None:
        with conn.cursor(row_factory=class_row(Category)) as cur:
            cur.execute(
                """
                SELECT category_id, category_name, description, created_date
                FROM categories
                WHERE category_id = %s
                """,
                (category_id,),
            )
            return cur.fetchone()

    def get_by_name(self, conn: Connection, name: str) -> Category | None:
        with conn.cursor(row_factory=class_row(Category)) as cur:
            cur.execute(
                """
                SELECT category_id, category_name, description, created_date
                FROM categories
                WHERE category_name = %s
                """,
                (name,),
            )
            return cur.fetchone()

    def update(
        self, conn: Connection, category_id: int, name: str, description: str | None
    ) -> Category | None:
        with conn.cursor(row_factory=class_row(Category)) as cur:
            cur.execute(
                """
                UPDATE categories
                SET category_name = %s, description = %s
                WHERE category_id = %s
                RETURNING category_id, category_name, description, created_date
                """,
                (name, description, category_id),
            )
            return cur.fetchone()

    def delete(self, conn: Connection, category_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM categories WHERE category_id = %s", (category_id,))
            return cur.rowcount > 0

    def has_products(self, conn: Connection, category_id: int) -> bool:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM products WHERE category_id = %s)",
                (category_id,),
            )
            return cur.fetchone()[0]
