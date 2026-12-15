from fastapi import APIRouter

from app.schemas import RateQuote, RateQuoteRequest
from app.services.rates import quote

router = APIRouter(prefix="/v1/rates", tags=["rates"])


@router.post("/quote", response_model=list[RateQuote])
def rate_quote(payload: RateQuoteRequest) -> list[RateQuote]:
    return quote(payload)
