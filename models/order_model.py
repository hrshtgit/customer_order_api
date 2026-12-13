from sqlalchemy import Column, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from config.database import Base


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, autoincrement=True)
    order_reference = Column(String(150), nullable=False)
    order_amount = Column(Numeric(12, 2), nullable=False)
    payment_method = Column(String(100), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    status = Column(String(20), nullable=False, default="Active")

    # Many orders -> one customer
    customer = relationship("Customer", back_populates="orders")
