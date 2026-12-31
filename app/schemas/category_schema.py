from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "category_name": "Electronics",
                "description": "Phones, laptops and accessories",
            }
        },
    )

    category_name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class CategoryUpdate(CategoryCreate):
    """PUT replaces the whole record, so it needs the same fields as create."""


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_name: str
    description: str | None
    created_date: datetime
