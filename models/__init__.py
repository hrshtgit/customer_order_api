# Importing both models here makes sure SQLAlchemy knows about both tables
# before it builds the relationship between them.
from models.customer_model import Customer
from models.order_model import Order

__all__ = ["Customer", "Order"]
