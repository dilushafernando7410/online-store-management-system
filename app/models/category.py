from dataclasses import dataclass
from datetime import datetime


@dataclass
class Category:
    """One row of the categories table."""

    category_id: int
    category_name: str
    description: str | None
    created_date: datetime
