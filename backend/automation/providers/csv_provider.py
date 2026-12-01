import csv
from decimal import Decimal
from datetime import datetime

from automation.models import RetailerListing
from automation.providers.base import RetailerProvider


class CSVProvider(RetailerProvider):

    def __init__(self, filepath):
        self.filepath = filepath

    def collect(self):

        listings = []

        required_fields = {
            "manual_id",
            "retailer",
            "price",
            "availability",
            "product_url",
            "verified_at",
            "stock"
        }

        with open(self.filepath, encoding="utf-8-sig", newline="") as file:

            reader = csv.DictReader(file)

            if not required_fields.issubset(reader.fieldnames or []):
                raise ValueError("Missing required CSV columns.")

            for row in reader:

                try:
                    stock = row["stock"].strip()

                    listing = RetailerListing(
                        manual_id=int(row["manual_id"]),
                        retailer=row["retailer"].strip(),
                        price=Decimal(row["price"]),
                        availability=row["availability"].strip(),
                        product_url=row["product_url"].strip(),
                        verified_at=datetime.fromisoformat(
                            row["verified_at"].replace("Z", "+00:00")
                        ),
                        stock=int(stock) if stock else None
                    )

                    listings.append(listing)

                except (ValueError, ArithmeticError, TypeError, AttributeError) as error:
                    raise ValueError(
                        f"Invalid CSV data on line {reader.line_num}: {error}"
                    ) from error

        return listings
