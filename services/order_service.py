from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import get_logger
from models.order_model import Order
from models.customer_model import Customer
from schemas.order_schema import OrderCreate, OrderUpdate

logger = get_logger(__name__)


def check_customer_is_usable(db: Session, customer_id: int) -> None:
    """Business rules: the customer must exist and must be Active."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
    if customer.status != "Active":
        raise HTTPException(
            status_code=400,
            detail=f"Cannot assign order to inactive customer {customer_id}",
        )


def get_order_or_404(db: Session, order_id: int) -> Order:
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if order is None:
        logger.warning("Order %s not found", order_id)
        raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")
    return order


def create_order(db: Session, data: OrderCreate) -> Order:
    check_customer_is_usable(db, data.customer_id)

    order = Order(**data.model_dump())
    try:
        db.add(order)
        db.commit()
        db.refresh(order)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error creating order: %s", e.orig)
        raise HTTPException(status_code=400, detail="Order violates a database constraint")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error creating order: %s", e)
        raise HTTPException(status_code=500, detail="Database error while creating order")

    logger.info("Created order %s for customer %s", order.order_id, order.customer_id)
    return order


def get_all_orders(db: Session) -> list[Order]:
    return db.query(Order).order_by(Order.order_id).all()


def update_order(db: Session, order_id: int, data: OrderUpdate) -> Order:
    order = get_order_or_404(db, order_id)
    updates = data.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    # Moving the order to a different customer? Same rules as creating one.
    new_parent_id = updates.get("customer_id")
    if new_parent_id is not None and new_parent_id != order.customer_id:
        check_customer_is_usable(db, new_parent_id)

    for field, value in updates.items():
        setattr(order, field, value)

    try:
        db.commit()
        db.refresh(order)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error updating order %s: %s", order_id, e.orig)
        raise HTTPException(status_code=400, detail="Order violates a database constraint")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error updating order %s: %s", order_id, e)
        raise HTTPException(status_code=500, detail="Database error while updating order")

    logger.info("Updated order %s", order_id)
    return order


def delete_order(db: Session, order_id: int) -> dict:
    order = get_order_or_404(db, order_id)
    try:
        db.delete(order)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error deleting order %s: %s", order_id, e)
        raise HTTPException(status_code=500, detail="Database error while deleting order")

    logger.info("Deleted order %s", order_id)
    return {"message": f"Order {order_id} deleted successfully"}
