from psycopg import Connection

from app.database.connection import get_connection
from app.exceptions import ConflictError, NotFoundError
from app.models.product import Product
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self) -> None:
        self.products = ProductRepository()
        self.categories = CategoryRepository()

    def create(self, data: ProductCreate) -> Product:
        with get_connection() as conn:
            self._check_category_exists(conn, data.category_id)
            return self.products.create(
                conn,
                data.product_name,
                data.description,
                data.price,
                data.stock_quantity,
                data.category_id,
            )

    def get_all(self, category_id: int | None = None) -> list[Product]:
        """Return all products, or only the products of one category."""
        with get_connection() as conn:
            if category_id is None:
                return self.products.get_all(conn)
            self._check_category_exists(conn, category_id)
            return self.products.get_by_category(conn, category_id)

    def get_by_id(self, product_id: int) -> Product:
        with get_connection() as conn:
            product = self.products.get_by_id(conn, product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")
        return product

    def update(self, product_id: int, data: ProductUpdate) -> Product:
        with get_connection() as conn:
            self._check_category_exists(conn, data.category_id)
            product = self.products.update(
                conn,
                product_id,
                data.product_name,
                data.description,
                data.price,
                data.stock_quantity,
                data.category_id,
            )
            if product is None:
                raise NotFoundError(f"Product {product_id} not found")
            return product

    def delete(self, product_id: int) -> None:
        with get_connection() as conn:
            if self.products.has_orders(conn, product_id):
                raise ConflictError(
                    f"Product {product_id} cannot be deleted because it appears in orders"
                )
            if not self.products.delete(conn, product_id):
                raise NotFoundError(f"Product {product_id} not found")

    def _check_category_exists(self, conn: Connection, category_id: int) -> None:
        if self.categories.get_by_id(conn, category_id) is None:
            raise NotFoundError(f"Category {category_id} not found")
