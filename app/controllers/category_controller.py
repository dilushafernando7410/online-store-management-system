from fastapi import APIRouter, status

from app.schemas.common_schema import ERROR_RESPONSES, MessageResponse, PathId
from app.schemas.category_schema import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services.category_service import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
    responses=ERROR_RESPONSES,
)
service = CategoryService()


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(data: CategoryCreate):
    """Create a category."""
    return service.create(data)


@router.get("/", response_model=list[CategoryResponse])
def get_categories():
    """Retrieve all categories."""
    return service.get_all()


@router.get("/{id}", response_model=CategoryResponse)
def get_category(id: PathId):
    """Retrieve one category by ID."""
    return service.get_by_id(id)


@router.put("/{id}", response_model=CategoryResponse)
def update_category(id: PathId, data: CategoryUpdate):
    """Replace the details of a category."""
    return service.update(id, data)


@router.delete("/{id}", response_model=MessageResponse)
def delete_category(id: PathId):
    """Delete a category."""
    service.delete(id)
    return MessageResponse(message=f"Category {id} deleted successfully")
