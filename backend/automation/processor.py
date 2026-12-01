from decimal import Decimal
from urllib.parse import urlparse
from dataclasses import replace

from automation.models import RetailerListing


VALID_AVAILABILITY = {
    "In-stock",
    "Pre-order",
    "Out-of-stock",
    "Discontinued"
}


def validate_listing(listing: RetailerListing):

    if type(listing.manual_id) is not int or listing.manual_id <= 0:
        raise ValueError("Invalid manual ID.")

    if not listing.retailer.strip():
        raise ValueError("Missing retailer name.")

    if not isinstance(listing.price, Decimal):
        raise ValueError("Price must be a Decimal.")

    if not listing.price.is_finite() or listing.price < 0:
        raise ValueError("Invalid price.")

    if listing.price > Decimal("99999999.99"):
        raise ValueError("Price exceeds database limits.")

    if listing.price != listing.price.quantize(Decimal("0.01")):
        raise ValueError("Price has too many decimal places.")

    if listing.availability not in VALID_AVAILABILITY:
        raise ValueError("Invalid availability status.")

    url = urlparse(listing.product_url)

    if url.scheme not in ("http", "https") or not url.hostname:
        raise ValueError("Invalid product URL.")

    if listing.verified_at.utcoffset() is None:
        raise ValueError("Missing timestamp timezone.")

    if listing.stock is not None:
        if type(listing.stock) is not int or listing.stock < 0:
            raise ValueError("Invalid stock quantity.")

    if listing.availability == "In-stock" and listing.stock == 0:
        raise ValueError("In-stock listing cannot have zero stock.")

    if listing.availability in ("Out-of-stock", "Discontinued"):
        if listing.stock not in (None, 0):
            raise ValueError("Unavailable listing has positive stock.")

        listing = replace(listing, stock=0)

    return replace(listing, retailer=listing.retailer.strip())


def process_listings(listings):

    processed = {}

    for listing in listings:
        listing = validate_listing(listing)

        key = (
            listing.manual_id,
            listing.retailer.casefold()
        )

        existing = processed.get(key)

        if existing is None or listing.verified_at > existing.verified_at:
            processed[key] = listing

        elif listing.verified_at == existing.verified_at:
            if listing != existing:
                raise ValueError("Conflicting duplicate listings.")

    return list(processed.values())
