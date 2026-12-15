"""Carrier rate quoting.

Real carrier APIs are called by the rates worker; this module holds the
fallback table used when a carrier times out, plus the zone calculation.
"""

from decimal import ROUND_HALF_UP, Decimal

from app.schemas import RateQuote, RateQuoteRequest

# (carrier, service, base, per_lb, per_zone, days)
_RATE_TABLE: list[tuple[str, str, str, str, str, int]] = [
    ("usps", "ground_advantage", "4.75", "0.42", "0.31", 5),
    ("usps", "priority", "8.10", "0.65", "0.48", 3),
    ("ups", "ground", "9.20", "0.58", "0.52", 4),
    ("ups", "2nd_day_air", "18.40", "1.25", "0.95", 2),
    ("fedex", "home_delivery", "9.05", "0.61", "0.50", 4),
    ("fedex", "express_saver", "16.90", "1.10", "0.88", 3),
]


def shipping_zone(origin_zip: str, destination_zip: str) -> int:
    """Approximate USPS zone (1-8) from the 3-digit ZIP prefixes."""
    distance = abs(int(origin_zip[:3]) - int(destination_zip[:3]))
    return min(8, max(1, distance // 100 + 1))


def quote(req: RateQuoteRequest) -> list[RateQuote]:
    zone = shipping_zone(req.origin_zip, req.destination_zip)
    pounds = Decimal(str(req.weight_oz)) / Decimal(16)
    quotes = []
    for carrier, service, base, per_lb, per_zone, days in _RATE_TABLE:
        amount = Decimal(base) + Decimal(per_lb) * pounds + Decimal(per_zone) * zone
        quotes.append(
            RateQuote(
                carrier=carrier,
                service=service,
                amount=amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                estimated_days=days + (1 if zone >= 7 else 0),
            )
        )
    return sorted(quotes, key=lambda q: q.amount)
