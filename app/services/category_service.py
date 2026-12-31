from app.database.connection import get_connection
from app.exceptions import ConflictError, NotFoundError
from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category_schema import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self) -> None:
        self.categories = CategoryRepository()

    def create(self, data: CategoryCreate) -> Category:
        with get_connection() as conn:
            if self.categories.get_by_name(conn, data.category_name):
                raise ConflictError(f"Category '{data.category_name}' already exists")
            return self.categories.create(conn, data.category_name, data.description)

    def get_all(self) -> list[Category]:
        with get_connection() as conn:
            return self.categories.get_all(conn)

    def get_by_id(self, category_id: int) -> Category:
        with get_connection() as conn:
            category = self.categories.get_by_id(conn, category_id)
        if category is None:
            raise NotFoundError(f"Category {category_id} not found")
        return category

    def update(self, category_id: int, data: CategoryUpdate) -> Category:
        with get_connection() as conn:
            same_name = self.categories.get_by_name(conn, data.category_name)
            if same_name and same_name.category_id != category_id:
                raise ConflictError(f"Category '{data.category_name}' already exists")
            category = self.categories.update(
                conn, category_id, data.category_name, data.description
            )
            if category is None:
                raise NotFoundError(f"Category {category_id} not found")
            return category

    def delete(self, category_id: int) -> None:
        with get_connection() as conn:
            if self.categories.has_products(conn, category_id):
                raise ConflictError(
                    f"Category {category_id} cannot be deleted because it contains products"
                )
            if not self.categories.delete(conn, category_id):
                raise NotFoundError(f"Category {category_id} not found")
