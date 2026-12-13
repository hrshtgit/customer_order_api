from typing import List

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from config.database import Base, engine, get_db
from config.logger import get_logger
import models  # noqa: F401  (registers both tables with SQLAlchemy)
from schemas.order_schema import OrderCreate, OrderResponse, OrderUpdate
from schemas.customer_schema import (
    OrderWithCustomer,
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
    CustomerWithOrders,
)
from services import order_service, customer_service

logger = get_logger("main")

# Creates the tables in MySQL if they don't exist yet (the database itself must exist).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer and Order Management System",
    description="Manage customers and their orders. Each customer can have many orders.",
    version="1.0.0",
)


# ---------- Global exception handlers ----------

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error("Database error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(status_code=500, content={"detail": "Internal database error"})


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception("Unexpected error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/", tags=["Health"])
def home():
    return {"message": "Customer and Order Management System is running. Open /docs for Swagger UI."}


# ---------- Customer endpoints (1-5) ----------

@app.post("/customers", response_model=CustomerResponse, status_code=201, tags=["Customers"])
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    return customer_service.create_customer(db, data)


@app.get("/customers", response_model=List[CustomerResponse], tags=["Customers"])
def get_all_customers(db: Session = Depends(get_db)):
    return customer_service.get_all_customers(db)


@app.get("/customers/{customer_id}", response_model=CustomerWithOrders, tags=["Customers"])
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.get_customer_or_404(db, customer_id)


@app.put("/customers/{customer_id}", response_model=CustomerResponse, tags=["Customers"])
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    return customer_service.update_customer(db, customer_id, data)


@app.delete("/customers/{customer_id}", tags=["Customers"])
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.delete_customer(db, customer_id)


# ---------- Order endpoints (6-10) ----------

@app.post("/orders", response_model=OrderResponse, status_code=201, tags=["Orders"])
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    return order_service.create_order(db, data)


@app.get("/orders", response_model=List[OrderResponse], tags=["Orders"])
def get_all_orders(db: Session = Depends(get_db)):
    return order_service.get_all_orders(db)


@app.get("/orders/{order_id}", response_model=OrderWithCustomer, tags=["Orders"])
def get_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.get_order_or_404(db, order_id)


@app.put("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def update_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db)):
    return order_service.update_order(db, order_id, data)


@app.delete("/orders/{order_id}", tags=["Orders"])
def delete_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.delete_order(db, order_id)
