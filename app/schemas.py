from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import OrderStatus, ShipmentStatus


class OrderCreate(BaseModel):
    customer_email: EmailStr
    total: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_email: str
    status: OrderStatus
    total: Decimal
    currency: str
    created_at: datetime


class ShipmentCreate(BaseModel):
    order_id: int
    carrier: str


class ShipmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    carrier: str
    tracking_number: str
    status: ShipmentStatus
    created_at: datetime


class RateQuoteRequest(BaseModel):
    origin_zip: str = Field(pattern=r"^\d{5}$")
    destination_zip: str = Field(pattern=r"^\d{5}$")
    weight_oz: float = Field(gt=0, le=2400)


class RateQuote(BaseModel):
    carrier: str
    service: str
    amount: Decimal
    estimated_days: int
