from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.db import Base, engine
from app.routers import health, orders, rates, shipments


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Parcelwise core-api", version=__version__, lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(orders.router)
    app.include_router(shipments.router)
    app.include_router(rates.router)
    return app


app = create_app()
