import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


class OrderModel(Base):
    __tablename__ = "order"

    id = Column(String, primary_key=True, default=generate_uuid)
    items = relationship("OrderItemModel", backref="order", cascade="all, delete-orphan")
    created = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    status = Column(String, nullable=False, default="created")
    schedule_id = Column(String)
    delivery_id = Column(String)


class OrderItemModel(Base):
    __tablename__ = "order_item"

    id = Column(String, primary_key=True, default=generate_uuid)
    order_id = Column(String, ForeignKey("order.id"), nullable=False)
    product = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    size = Column(String, nullable=False)
