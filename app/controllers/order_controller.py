from fastapi import APIRouter, status

from app.schemas.common_schema import ERROR_RESPONSES, PathId
from app.schemas.order_schema import OrderCreate, OrderResponse, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
    responses=ERROR_RESPONSES,
)
service = OrderService()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreate):
    """Create an order. The backend calculates the total and reduces the stock."""
    return service.create(data)


@router.get("/", response_model=list[OrderResponse])
def get_orders():
    """Retrieve all orders."""
    return service.get_all()


@router.get("/customer/{customer_id}", response_model=list[OrderResponse])
def get_customer_orders(customer_id: PathId):
    """Retrieve all orders of one customer."""
    return service.get_by_customer(customer_id)


@router.get("/{id}", response_model=OrderResponse)
def get_order(id: PathId):
    """Retrieve one order by ID."""
    return service.get_by_id(id)


@router.patch("/{id}/status", response_model=OrderResponse)
def update_order_status(id: PathId, data: OrderStatusUpdate):
    """Move an order to its next status."""
    return service.update_status(id, data.order_status)


@router.patch("/{id}/cancel", response_model=OrderResponse)
def cancel_order(id: PathId):
    """Cancel an order that is not shipped yet and restore its stock."""
    return service.cancel(id)
