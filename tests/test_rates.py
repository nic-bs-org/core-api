import pytest

from app.schemas import RateQuoteRequest
from app.services.rates import quote, shipping_zone


@pytest.mark.parametrize(
    ("origin", "dest", "zone"),
    [("10001", "10010", 1), ("10001", "30301", 3), ("10001", "94105", 8)],
)
def test_shipping_zone(origin, dest, zone):
    assert shipping_zone(origin, dest) == zone


def test_quotes_sorted_cheapest_first():
    quotes = quote(RateQuoteRequest(origin_zip="10001", destination_zip="94105", weight_oz=32))
    amounts = [q.amount for q in quotes]
    assert amounts == sorted(amounts)
    assert quotes[0].carrier == "usps"


def test_rate_endpoint_validates_zip(client):
    resp = client.post(
        "/v1/rates/quote", json={"origin_zip": "1000", "destination_zip": "94105", "weight_oz": 8}
    )
    assert resp.status_code == 422
