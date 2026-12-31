from fastapi import APIRouter, status

from app.schemas.common_schema import ERROR_RESPONSES, MessageResponse, PathId, RecordId
from app.schemas.product_schema import ProductCreate, ProductResponse, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    responses=ERROR_RESPONSES,
)
service = ProductService()


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate):
    """Create a product in an existing category."""
    return service.create(data)


@router.get("/", response_model=list[ProductResponse])
def get_products(category_id: RecordId | None = None):
    """Retrieve all products, or only one category's products with ?category_id=1."""
    return service.get_all(category_id)


@router.get("/{id}", response_model=ProductResponse)
def get_product(id: PathId):
    """Retrieve one product by ID."""
    return service.get_by_id(id)


@router.put("/{id}", response_model=ProductResponse)
def update_product(id: PathId, data: ProductUpdate):
    """Replace the details of a product."""
    return service.update(id, data)


@router.delete("/{id}", response_model=MessageResponse)
def delete_product(id: PathId):
    """Delete a product."""
    service.delete(id)
    return MessageResponse(message=f"Product {id} deleted successfully")
