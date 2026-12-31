from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus
from app.schemas.common_schema import RecordId


class OrderItemCreate(BaseModel):
    # extra="forbid": a client that sends its own unit_price gets a 422 error.
    model_config = ConfigDict(extra="forbid")

    product_id: RecordId
    quantity: int = Field(gt=0, le=1_000_000)


class OrderCreate(BaseModel):
    # extra="forbid": a client that sends its own total_amount gets a 422 error.
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "customer_id": 1,
                "items": [
                    {"product_id": 1, "quantity": 2},
                    {"product_id": 2, "quantity": 1},
                ],
            }
        },
    )

    customer_id: RecordId
    items: list[OrderItemCreate] = Field(min_length=1, max_length=100)


class OrderStatusUpdate(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {"order_status": "Confirmed"}})

    order_status: OrderStatus


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_item_id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    customer_id: int
    order_date: datetime
    total_amount: Decimal
    order_status: OrderStatus
    items: list[OrderItemResponse]
