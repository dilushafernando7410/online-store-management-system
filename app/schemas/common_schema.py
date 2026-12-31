"""Small pieces shared by all schemas and controllers."""

from typing import Annotated

from fastapi import Path
from pydantic import BaseModel, Field

# Largest value of a PostgreSQL INTEGER column.
MAX_INTEGER = 2_147_483_647

# An ID in the URL, e.g. /products/5
PathId = Annotated[int, Path(gt=0, le=MAX_INTEGER)]

# An ID in the request body or query string
RecordId = Annotated[int, Field(gt=0, le=MAX_INTEGER)]


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    detail: str


# Shown in Swagger UI as the possible errors of every endpoint.
ERROR_RESPONSES = {
    404: {"model": ErrorResponse, "description": "Record not found"},
    409: {"model": ErrorResponse, "description": "Business rule broken"},
}
