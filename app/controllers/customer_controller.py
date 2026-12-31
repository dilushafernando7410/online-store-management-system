from fastapi import APIRouter, status

from app.schemas.common_schema import ERROR_RESPONSES, MessageResponse, PathId
from app.schemas.customer_schema import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.customer_service import CustomerService

router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
    responses=ERROR_RESPONSES,
)
service = CustomerService()


@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def register_customer(data: CustomerCreate):
    """Register a customer. The email address must be unique."""
    return service.register(data)


@router.get("/", response_model=list[CustomerResponse])
def get_customers():
    """Retrieve all customers."""
    return service.get_all()


@router.get("/{id}", response_model=CustomerResponse)
def get_customer(id: PathId):
    """Retrieve one customer by ID."""
    return service.get_by_id(id)


@router.put("/{id}", response_model=CustomerResponse)
def update_customer(id: PathId, data: CustomerUpdate):
    """Replace the details of a customer."""
    return service.update(id, data)


@router.delete("/{id}", response_model=MessageResponse)
def delete_customer(id: PathId):
    """Delete a customer."""
    service.delete(id)
    return MessageResponse(message=f"Customer {id} deleted successfully")
