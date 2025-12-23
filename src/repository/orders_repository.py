from sqlalchemy import select

from orders_service.orders import Order
from repository.models import OrderItemModel, OrderModel


class OrdersRepository:
    def __init__(self, session):
        self.session = session

    def add(self, items):
        record = OrderModel(items=[OrderItemModel(**item) for item in items])
        return Order.model_validate(record)

    def _get(self, id_):
        return self.session.execute(
            select(OrderModel).where(OrderModel.id == str(id_))
        ).scalar_one_or_none()

    def get(self, id_):
        order = self._get(id_)
        if order is not None:
            return Order.model_validate(order)

    def list(self, limit=None, **filters):
        query = select(OrderModel)
        if "cancelled" in filters:
            cancelled = filters.pop("cancelled")
            if cancelled:
                query = query.where(OrderModel.status == "cancelled")
            else:
                query = query.where(OrderModel.status != "cancelled")
        records = self.session.execute(query.filter_by(**filters).limit(limit)).scalars().all()
        return [Order.model_validate(record) for record in records]

    def update(self, id_, items=None, status=None, schedule_id=None):
        record = self._get(id_)
        if items is not None:
            for item in record.items:
                self.session.delete(item)
            record.items = [OrderItemModel(**item) for item in items]
        if status is not None:
            record.status = status
        if schedule_id is not None:
            record.schedule_id = schedule_id
        return Order.model_validate(record)

    def delete(self, id_):
        record = self._get(id_)
        if record:
            self.session.delete(record)
