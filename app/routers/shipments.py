import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Order, OrderStatus, Shipment
from app.schemas import ShipmentCreate, ShipmentOut

router = APIRouter(prefix="/v1/shipments", tags=["shipments"])
SessionDep = Annotated[Session, Depends(get_session)]

SUPPORTED_CARRIERS = {"usps", "ups", "fedex"}


def _tracking_number(carrier: str) -> str:
    return f"PW{carrier[:2].upper()}{secrets.token_hex(8).upper()}"


@router.post("", response_model=ShipmentOut, status_code=status.HTTP_201_CREATED)
def create_shipment(payload: ShipmentCreate, session: SessionDep) -> Shipment:
    if payload.carrier not in SUPPORTED_CARRIERS:
        raise HTTPException(status_code=422, detail=f"unsupported carrier: {payload.carrier}")
    order = session.get(Order, payload.order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    if order.status == OrderStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="order is cancelled")

    shipment = Shipment(
        order_id=order.id,
        carrier=payload.carrier,
        tracking_number=_tracking_number(payload.carrier),
    )
    order.status = OrderStatus.FULFILLED
    session.add(shipment)
    session.commit()
    session.refresh(shipment)
    return shipment


@router.get("/{shipment_id}", response_model=ShipmentOut)
def get_shipment(shipment_id: int, session: SessionDep) -> Shipment:
    shipment = session.get(Shipment, shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="shipment not found")
    return shipment
