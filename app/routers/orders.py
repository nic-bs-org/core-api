from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Order, OrderStatus
from app.schemas import OrderCreate, OrderOut

router = APIRouter(prefix="/v1/orders", tags=["orders"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, session: SessionDep) -> Order:
    order = Order(**payload.model_dump())
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(session: SessionDep, limit: int = 50) -> list[Order]:
    stmt = select(Order).order_by(Order.created_at.desc()).limit(min(limit, 200))
    return list(session.scalars(stmt))


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, session: SessionDep) -> Order:
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    return order


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, session: SessionDep) -> Order:
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    if order.status == OrderStatus.FULFILLED:
        raise HTTPException(status_code=409, detail="fulfilled orders cannot be cancelled")
    order.status = OrderStatus.CANCELLED
    session.commit()
    return order
