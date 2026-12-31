from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class CustomerCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "full_name": "Nimal Perera",
                "email": "nimal@example.com",
                "contact_number": "+94 77 123 4567",
                "delivery_address": "12 Galle Road, Colombo 03",
            }
        },
    )

    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr = Field(max_length=255)
    # Optional "+", then 7 to 19 digits, spaces or hyphens.
    contact_number: str = Field(max_length=20, pattern=r"^\+?[0-9][0-9 \-]{6,18}$")
    delivery_address: str = Field(min_length=1, max_length=500)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        """Store emails in lower case so A@x.com and a@x.com count as the same."""
        return value.lower()


class CustomerUpdate(CustomerCreate):
    """PUT replaces the whole record, so it needs the same fields as create."""


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    full_name: str
    email: str
    contact_number: str
    delivery_address: str
    created_date: datetime
