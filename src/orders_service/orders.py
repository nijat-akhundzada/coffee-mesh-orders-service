from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OrderItem(BaseModel):
    id: UUID
    product: str
    quantity: int
    size: str


class Order(BaseModel):
    id: UUID
    created: datetime
    items: list[OrderItem]
    status: str
    schedule_id: UUID | None = None
    delivery_id: UUID | None = None

    model_config = ConfigDict(from_attributes=True)
