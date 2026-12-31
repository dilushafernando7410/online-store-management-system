from app.database.connection import get_connection
from app.exceptions import ConflictError, NotFoundError
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer_schema import CustomerCreate, CustomerUpdate


class CustomerService:
    def __init__(self) -> None:
        self.customers = CustomerRepository()

    def register(self, data: CustomerCreate) -> Customer:
        with get_connection() as conn:
            if self.customers.get_by_email(conn, data.email):
                raise ConflictError(f"Email '{data.email}' is already registered")
            return self.customers.create(
                conn,
                data.full_name,
                data.email,
                data.contact_number,
                data.delivery_address,
            )

    def get_all(self) -> list[Customer]:
        with get_connection() as conn:
            return self.customers.get_all(conn)

    def get_by_id(self, customer_id: int) -> Customer:
        with get_connection() as conn:
            customer = self.customers.get_by_id(conn, customer_id)
        if customer is None:
            raise NotFoundError(f"Customer {customer_id} not found")
        return customer

    def update(self, customer_id: int, data: CustomerUpdate) -> Customer:
        with get_connection() as conn:
            same_email = self.customers.get_by_email(conn, data.email)
            if same_email and same_email.customer_id != customer_id:
                raise ConflictError(f"Email '{data.email}' is already registered")
            customer = self.customers.update(
                conn,
                customer_id,
                data.full_name,
                data.email,
                data.contact_number,
                data.delivery_address,
            )
            if customer is None:
                raise NotFoundError(f"Customer {customer_id} not found")
            return customer

    def delete(self, customer_id: int) -> None:
        with get_connection() as conn:
            if self.customers.has_orders(conn, customer_id):
                raise ConflictError(
                    f"Customer {customer_id} cannot be deleted because they have orders"
                )
            if not self.customers.delete(conn, customer_id):
                raise NotFoundError(f"Customer {customer_id} not found")
