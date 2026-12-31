from dataclasses import dataclass
from datetime import datetime


@dataclass
class Customer:
    """One row of the customers table."""

    customer_id: int
    full_name: str
    email: str
    contact_number: str
    delivery_address: str
    created_date: datetime
