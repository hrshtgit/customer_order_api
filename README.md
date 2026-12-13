# Customer and Order Management System

Manage customers and their orders. Each customer can have many orders.

REST API built with **FastAPI, SQLAlchemy ORM, MySQL and Pydantic**, with logging, validation and exception handling.

## Folder structure

```
config/     database.py (engine + session), settings.py (.env values), logger.py
models/     SQLAlchemy tables + the one-to-many relationship
schemas/    Pydantic request / response models
services/   business rules and CRUD logic
logs/       application.log
main.py     FastAPI app with all 10 endpoints
```

## Endpoints

| # | Method | Endpoint | Description |
|---|---|---|---|
| 1 | POST | `/customers` | Create a customer |
| 2 | GET | `/customers` | Get all customers |
| 3 | GET | `/customers/{customer_id}` | Get a customer with its orders |
| 4 | PUT | `/customers/{customer_id}` | Update a customer |
| 5 | DELETE | `/customers/{customer_id}` | Delete a customer (blocked if it has orders) |
| 6 | POST | `/orders` | Create a order |
| 7 | GET | `/orders` | Get all orders |
| 8 | GET | `/orders/{order_id}` | Get a order with its customer |
| 9 | PUT | `/orders/{order_id}` | Update a order |
| 10 | DELETE | `/orders/{order_id}` | Delete a order |

Status codes: 200 OK, 201 created, 400 business rule failed, 404 not found, 409 duplicate or delete conflict, 422 validation failed, 500 database error.

## Run it

1. Create the database in MySQL:
   ```sql
   CREATE DATABASE sales_db;
   ```
2. Put your MySQL password in `.env`.
3. Install and start:
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
4. Open http://127.0.0.1:8000/docs and try the endpoints. Create customers before orders.
