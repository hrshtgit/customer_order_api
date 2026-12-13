from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import get_logger
from models.order_model import Order
from models.customer_model import Customer
from schemas.customer_schema import CustomerCreate, CustomerUpdate

logger = get_logger(__name__)


def get_customer_or_404(db: Session, customer_id: int) -> Customer:
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        logger.warning("Customer %s not found", customer_id)
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
    return customer


def create_customer(db: Session, data: CustomerCreate) -> Customer:
    duplicate = db.query(Customer).filter(Customer.customer_name == data.customer_name).first()
    if duplicate:
        raise HTTPException(status_code=409, detail=f"Customer name '{data.customer_name}' already exists")

    customer = Customer(**data.model_dump())
    try:
        db.add(customer)
        db.commit()
        db.refresh(customer)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error creating customer: %s", e.orig)
        raise HTTPException(status_code=409, detail="Customer name already exists")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error creating customer: %s", e)
        raise HTTPException(status_code=500, detail="Database error while creating customer")

    logger.info("Created customer %s", customer.customer_id)
    return customer


def get_all_customers(db: Session) -> list[Customer]:
    return db.query(Customer).order_by(Customer.customer_id).all()


def update_customer(db: Session, customer_id: int, data: CustomerUpdate) -> Customer:
    customer = get_customer_or_404(db, customer_id)
    updates = data.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    new_name = updates.get("customer_name")
    if new_name and new_name != customer.customer_name:
        duplicate = db.query(Customer).filter(Customer.customer_name == new_name).first()
        if duplicate:
            raise HTTPException(status_code=409, detail=f"Customer name '{new_name}' already exists")

    for field, value in updates.items():
        setattr(customer, field, value)

    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error updating customer %s: %s", customer_id, e.orig)
        raise HTTPException(status_code=409, detail="Customer name already exists")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error updating customer %s: %s", customer_id, e)
        raise HTTPException(status_code=500, detail="Database error while updating customer")

    logger.info("Updated customer %s", customer_id)
    return customer


def delete_customer(db: Session, customer_id: int) -> dict:
    customer = get_customer_or_404(db, customer_id)

    child_count = db.query(Order).filter(Order.customer_id == customer_id).count()
    if child_count > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete customer {customer_id}: it still has {child_count} order(s)",
        )

    try:
        db.delete(customer)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error deleting customer %s: %s", customer_id, e)
        raise HTTPException(status_code=500, detail="Database error while deleting customer")

    logger.info("Deleted customer %s", customer_id)
    return {"message": f"Customer {customer_id} deleted successfully"}
