import httpx

from config import settings
from orders_service.exceptions import (
    APIIntegrationError,
    InvalidActionError,
    OrderNotFoundError,
)


class OrdersService:
    def __init__(self, orders_repository, unit_of_work):
        self.orders_repository = orders_repository
        self.unit_of_work = unit_of_work

    def place_order(self, items):
        return self.orders_repository.add(items)

    def get_order(self, order_id):
        order = self.orders_repository.get(order_id)
        if order is not None:
            return order
        raise OrderNotFoundError(f"Order with id {order_id} not found")

    def update_order(self, order_id, items):
        order = self.orders_repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order with id {order_id} not found")
        return self.orders_repository.update(order_id, items=items)

    def list_orders(self, **filters):
        limit = filters.pop("limit", None)
        return self.orders_repository.list(limit, **filters)

    async def pay_order(self, order_id):
        order = self.orders_repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order with id {order_id} not found")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.payments_service_url, json={"order_id": str(order.id)}
            )
            if response.status_code != 201:
                raise APIIntegrationError(
                    f"Could not process payment for order with id {order.id}"
                )

            response = await client.post(
                f"{settings.kitchen_service_url}/schedules",
                json={"order": [item.model_dump() for item in order.items]},
            )
            if response.status_code != 201:
                raise APIIntegrationError(f"Could not schedule order with id {order.id}")

            schedule_id = response.json()["id"]

        return self.orders_repository.update(
            order_id, status="scheduled", schedule_id=schedule_id
        )

    async def cancel_order(self, order_id):
        order = self.orders_repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order with id {order_id} not found")

        if order.status == "progress":
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{settings.kitchen_service_url}/schedules/{order.schedule_id}/cancel",
                    json={"order": [item.model_dump() for item in order.items]},
                )
            if response.status_code != 200:
                raise APIIntegrationError(f"Cannot cancel order with id {order.id}")

        if order.status == "delivery":
            raise InvalidActionError(f"Cannot cancel order with id {order.id}")

        return self.orders_repository.update(order_id, status="cancelled")

    def delete_order(self, order_id):
        self.orders_repository.delete(order_id)

    def commit(self):
        self.unit_of_work.commit()
