from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.order_schema import OrderResponse


class CustomerCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class CustomerUpdate(BaseModel):
    """Every field is optional: send only what you want to change."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    status: Optional[Literal["Active", "Inactive"]] = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    customer_name: str
    description: Optional[str] = None
    status: str


class CustomerWithOrders(CustomerResponse):
    """GET /customers/{id} -> the customer plus all of its orders."""

    orders: List[OrderResponse] = []


class OrderWithCustomer(OrderResponse):
    """GET /orders/{id} -> the order plus its customer.

    Kept in this file (not in order_schema.py) so the two schema files
    don't import each other, which would cause a circular import.
    """

    customer: CustomerResponse
