# Online Store Management System

A REST API for managing products, categories, customers and orders.
It is built with FastAPI, PostgreSQL and raw SQL (Psycopg 3, no ORM).

## Requirements

- Python 3.10 or newer
- PostgreSQL 13 or newer

## Setup

Run all commands from the `online_store` folder.

### 1. Create the PostgreSQL database

```bash
psql -U postgres -c "CREATE DATABASE online_store;"
```

If PostgreSQL was installed with Homebrew on a Mac, there is usually no `postgres` user.
Use your Mac username instead of `postgres` in every step below.

You can also create the database in pgAdmin: right-click **Databases** > **Create** > **Database**.

### 2. Run the schema script

```bash
psql -U postgres -d online_store -f sql/schema.sql
```

This creates the tables `categories`, `products`, `customers`, `orders` and `order_items`.
Run it once, on an empty database.

### 3. Configure the environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in your own values:

| Variable | Meaning | Usual value |
|---|---|---|
| `DB_HOST` | Database server address | `localhost` |
| `DB_PORT` | Database server port | `5432` |
| `DB_NAME` | Database name | `online_store` |
| `DB_USER` | PostgreSQL user | `postgres` |
| `DB_PASSWORD` | Password of that user | your password |

`.env` is listed in `.gitignore`, so the password is not uploaded to GitHub.

### 4. Install the dependencies

Mac or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

### 6. Open Swagger UI

Go to <http://127.0.0.1:8000/docs>. Choose an endpoint, press **Try it out**, then **Execute**.

## Architecture

```
HTTP request
  -> controllers/    API endpoints and HTTP status codes
  -> services/       business rules and transactions
  -> repositories/   raw SQL queries
  -> database/       connection pool
  -> PostgreSQL
```

- `schemas/` holds the Pydantic DTOs that validate requests and shape responses.
- `models/` holds plain dataclasses. Repositories turn database rows into these objects.
- `exceptions.py` holds the errors that services raise. `main.py` converts them to HTTP responses.

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/products/` | Create product |
| GET | `/products/` | Retrieve all products |
| GET | `/products/?category_id=1` | Retrieve products of one category |
| GET | `/products/{id}` | Retrieve product by ID |
| PUT | `/products/{id}` | Update product |
| DELETE | `/products/{id}` | Delete product |
| POST | `/categories/` | Create category |
| GET | `/categories/` | Retrieve all categories |
| GET | `/categories/{id}` | Retrieve category by ID |
| PUT | `/categories/{id}` | Update category |
| DELETE | `/categories/{id}` | Delete category |
| POST | `/customers/` | Register customer |
| GET | `/customers/` | Retrieve all customers |
| GET | `/customers/{id}` | Retrieve customer by ID |
| PUT | `/customers/{id}` | Update customer |
| DELETE | `/customers/{id}` | Delete customer |
| POST | `/orders/` | Create order |
| GET | `/orders/` | Retrieve all orders |
| GET | `/orders/{id}` | Retrieve order by ID |
| GET | `/orders/customer/{customer_id}` | Retrieve customer orders |
| PATCH | `/orders/{id}/status` | Update order status |
| PATCH | `/orders/{id}/cancel` | Cancel order |

## Business rules

- An order needs an existing customer and at least one product.
- The backend calculates the total from the prices in the database. A request that contains its own total is rejected.
- Creating an order and reducing the stock happen in one transaction. If any step fails, everything is rolled back.
- Product rows are locked with `SELECT ... FOR UPDATE` while an order is created, so two customers cannot buy the same last item.
- `unit_price` is saved with each order item, so later price changes do not affect old orders.
- The status moves one step at a time: Pending, Confirmed, Processing, Shipped, Delivered.
- An order can be cancelled while it is Pending, Confirmed or Processing. Cancelling restores the stock. Setting the status to `Cancelled` does the same.
- A category that contains products, or a product or customer that has orders, cannot be deleted.

## Status codes

| Code | When |
|---|---|
| 200 | Successful read, update, delete or cancel |
| 201 | Record created |
| 400 | A value that the database cannot store |
| 404 | The record does not exist |
| 409 | A business rule is broken, such as insufficient stock or a duplicate email |
| 422 | Invalid request data or an invalid ID format |
| 503 | The database is not available |

## Testing

The `testing` folder contains:

- `postman_collection.json`: 47 requests with automatic checks and the saved response of each request.
- `test_results.txt`: the output of a full run of that collection.

To run the tests, start the application, import the collection into Postman and choose **Run collection**.
Run the whole collection in order, because later requests use IDs from earlier ones.
