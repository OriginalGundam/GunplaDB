from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class RetailerListing:
    manual_id: int
    retailer: str
    price: Decimal
    availability: str
    product_url: str
    verified_at: datetime
    stock: Optional[int] = None
