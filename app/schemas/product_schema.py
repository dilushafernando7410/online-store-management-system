from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_schema import RecordId


class ProductCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "product_name": "Wireless Mouse",
                "description": "2.4 GHz optical mouse",
                "price": 2500.00,
                "stock_quantity": 20,
                "category_id": 1,
            }
        },
    )

    product_name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock_quantity: int = Field(ge=0, le=1_000_000)
    category_id: RecordId


class ProductUpdate(ProductCreate):
    """PUT replaces the whole record, so it needs the same fields as create."""


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    description: str | None
    price: Decimal
    stock_quantity: int
    category_id: int
    created_date: datetime
