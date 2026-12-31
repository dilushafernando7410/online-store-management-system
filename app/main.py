"""Application entry point: creates the FastAPI app, routes and error handlers."""

import logging
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

from app.controllers import (
    category_controller,
    customer_controller,
    order_controller,
    product_controller,
)
from app.database.connection import pool
from app.exceptions import ConflictError, NotFoundError

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Open the connection pool at startup and close it at shutdown."""
    pool.open(wait=True, timeout=10)
    yield
    pool.close()


app = FastAPI(
    title="Online Store Management System",
    description="REST API for products, categories, customers and orders.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(product_controller.router)
app.include_router(category_controller.router)
app.include_router(customer_controller.router)
app.include_router(order_controller.router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


# --- Invalid request data ---


@app.exception_handler(RequestValidationError)
def handle_validation_error(request: Request, exc: RequestValidationError):
    """Return which field is wrong and why, without repeating the bad input.

    FastAPI's default handler repeats the input and fails with a 500 error
    when that input is a value such as NaN, which JSON cannot represent.
    """
    errors = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


# --- Business errors raised by the services ---


@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
def handle_conflict(request: Request, exc: ConflictError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


# --- Database errors ---
# The services check the rules first. These handlers cover what is left, for
# example two requests that register the same email at the same moment.


@app.exception_handler(psycopg.IntegrityError)
def handle_integrity_error(request: Request, exc: psycopg.IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "The request conflicts with existing data"},
    )


@app.exception_handler(psycopg.DataError)
def handle_data_error(request: Request, exc: psycopg.DataError):
    return JSONResponse(
        status_code=400,
        content={"detail": "The request contains a value the database cannot store"},
    )


@app.exception_handler(psycopg.OperationalError)
def handle_operational_error(request: Request, exc: psycopg.OperationalError):
    logger.error("Database error: %s", exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "The database is not available. Please try again later"},
    )
