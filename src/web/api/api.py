from uuid import UUID

from fastapi import Depends, HTTPException
from starlette import status
from starlette.responses import Response

from orders_service.exceptions import OrderNotFoundError
from orders_service.orders_service import OrdersService
from repository.orders_repository import OrdersRepository
from repository.unit_of_work import UnitOfWork
from web.api.schemas import CreateOrderSchema, GetOrderSchema, GetOrdersSchema
from web.app import app


def get_unit_of_work():
    with UnitOfWork() as uow:
        yield uow


def get_orders_service(uow: UnitOfWork = Depends(get_unit_of_work)):
    repo = OrdersRepository(uow.session)
    yield OrdersService(repo, uow)


@app.get("/orders", response_model=GetOrdersSchema)
def get_orders(
    cancelled: bool | None = None,
    limit: int | None = None,
    orders_service: OrdersService = Depends(get_orders_service),
):
    results = orders_service.list_orders(limit=limit, cancelled=cancelled)
    return {"orders": results}


@app.post(
    "/orders",
    status_code=status.HTTP_201_CREATED,
    response_model=GetOrderSchema,
)
def create_order(
    payload: CreateOrderSchema,
    orders_service: OrdersService = Depends(get_orders_service),
):
    order_items = [item.model_dump() for item in payload.order]
    order = orders_service.place_order(order_items)
    orders_service.commit()
    return order


@app.get("/orders/{order_id}", response_model=GetOrderSchema)
def get_order(order_id: UUID, orders_service: OrdersService = Depends(get_orders_service)):
    try:
        return orders_service.get_order(order_id=order_id)
    except OrderNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found",
        ) from err


@app.put("/orders/{order_id}", response_model=GetOrderSchema)
def update_order(
    order_id: UUID,
    order_details: CreateOrderSchema,
    orders_service: OrdersService = Depends(get_orders_service),
):
    try:
        order_items = [item.model_dump() for item in order_details.order]
        order = orders_service.update_order(order_id=order_id, items=order_items)
        orders_service.commit()
        return order
    except OrderNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found",
        ) from err


@app.delete(
    "/orders/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_order(order_id: UUID, orders_service: OrdersService = Depends(get_orders_service)):
    try:
        orders_service.delete_order(order_id=order_id)
        orders_service.commit()
    except OrderNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found",
        ) from err


@app.post("/orders/{order_id}/cancel", response_model=GetOrderSchema)
async def cancel_order(
    order_id: UUID, orders_service: OrdersService = Depends(get_orders_service)
):
    try:
        order = await orders_service.cancel_order(order_id=order_id)
        orders_service.commit()
        return order
    except OrderNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found",
        ) from err


@app.post("/orders/{order_id}/pay", response_model=GetOrderSchema)
async def pay_order(
    order_id: UUID, orders_service: OrdersService = Depends(get_orders_service)
):
    try:
        order = await orders_service.pay_order(order_id=order_id)
        orders_service.commit()
        return order
    except OrderNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found",
        ) from err
