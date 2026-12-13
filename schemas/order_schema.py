from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class OrderCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    order_reference: str = Field(..., min_length=2, max_length=150)
    order_amount: float = Field(..., gt=0)
    payment_method: Literal["Card", "UPI"]
    customer_id: int = Field(..., gt=0)
    status: Literal["Active", "Inactive"] = "Active"


class OrderUpdate(BaseModel):
    """Every field is optional: send only what you want to change."""

    model_config = ConfigDict(str_strip_whitespace=True)

    order_reference: Optional[str] = Field(None, min_length=2, max_length=150)
    order_amount: Optional[float] = Field(None, gt=0)
    payment_method: Optional[Literal["Card", "UPI"]] = None
    customer_id: Optional[int] = Field(None, gt=0)
    status: Optional[Literal["Active", "Inactive"]] = None


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    order_reference: str
    order_amount: float
    payment_method: str
    customer_id: int
    status: str
