from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class Size(Enum):
    small = "small"
    medium = "medium"
    big = "big"


class Status(Enum):
    created = "created"
    progress = "progress"
    cancelled = "cancelled"
    dispatched = "dispatched"
    delivered = "delivered"


class OrderItemSchema(BaseModel):
    product: str
    size: Size
    quantity: int = Field(default=1, ge=1)

    model_config = {"extra": "forbid"}

    @field_validator("quantity")
    def quantity_non_nullable(cls, value):
        assert value is not None, "quantity may not be None"
        return value


class CreateOrderSchema(BaseModel):
    order: list[OrderItemSchema]

    model_config = {"extra": "forbid"}


class GetOrderSchema(CreateOrderSchema):
    id: UUID
    created: datetime
    status: Status

    model_config = {"from_attributes": True}


class GetOrdersSchema(BaseModel):
    orders: list[GetOrderSchema]

    model_config = {"from_attributes": True}
