from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from config.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="Active")

    # One customer -> many orders
    orders = relationship("Order", back_populates="customer")
