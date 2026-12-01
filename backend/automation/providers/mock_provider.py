from decimal import Decimal
from datetime import datetime, timezone

from automation.models import RetailerListing
from automation.providers.base import RetailerProvider


class MockProvider(RetailerProvider):

    def collect(self):
        now = datetime.now(timezone.utc)

        return [
            RetailerListing(
                manual_id=1004,
                retailer="Test Retailer A",
                price=Decimal("12.99"),
                availability="In-stock",
                product_url="https://example.com/test-kit",
                verified_at=now
            ),
            RetailerListing(
                manual_id=1004,
                retailer="Test Retailer B",
                price=Decimal("11.99"),
                availability="Out-of-stock",
                product_url="https://example.com/test-kit",
                verified_at=now,
                stock=0
            )
        ]
