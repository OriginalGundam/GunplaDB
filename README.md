# GunplaDB

GunplaDB is a free, non-commercial Gunpla price comparison
website developed as a university software engineering project
for CS4800.

## Live Website

https://gunpladb.vercel.app/

## Project Overview

Finding affordable Gunpla kits can require checking multiple
retailers individually, comparing prices, shipping costs,
and product availability.

GunplaDB aims to simplify this process by consolidating
retailer listings into a searchable comparison platform.

## Current Features

- Search for Gunpla kits by name.
- Filter kits by grade: EG, HG, RG, MG, and PG.
- Compare prices across supported retailers.
- Display estimated shipping costs and total prices.
- Prioritize available products.
- Provide direct links to retailer listings.
- Maintain historical pricing records.
- Track website usage through Vercel Analytics.

## Current Catalogue

| Grade | Catalogue Entries |
|-------|------------------:|
| EG    | 10                |
| HG    | 1003              |
| RG    | 83                |
| MG    | 397               |
| PG    | 29                |
| Total | 1522              |

The current public release features an initial selection
of 20 kits and 40 current retailer listings.

The remaining catalogue entries are not publicly displayed
until suitable retailer information is available.

## Supported Retailers

- Newtype
- Gundam Planet

Pricing and availability are currently maintained manually.
Estimated totals include single-kit shipping costs but
exclude taxes.

Prices and availability may differ from current retailer
listings or promotional offers.

## Technology Stack

### Frontend

- HTML
- CSS
- JavaScript

### Backend

- Python
- Flask
- PostgreSQL
- psycopg2

### Infrastructure

- Vercel: Web application hosting
- Neon: PostgreSQL database hosting
- GitHub: Source code management
- Vercel Analytics: Website usage tracking

## System Architecture

```text
User
  |
  v
HTML / CSS / JavaScript
  |
  v
Flask Backend
  |
  v
PostgreSQL Database (Neon)
```

The database maintains separate records for Gunpla kits,
retailers, and historical pricing information.

## Automation Prototype

The automation prototype was developed in response to
user feedback regarding the sustainability of manually
maintaining retailer prices.

Internally named Operation Beam Rifle, the prototype
provides a modular foundation for future authorized
retailer data integration.

Implemented components include:

- Standardized retailer listing model
- Provider interface
- Simulated data provider
- CSV data provider
- Data validation
- Duplicate prevention
- Historical price update logic
- Transaction rollback
- Monthly scheduling calculations
- Safety restrictions
- Isolated database testing

### Automation Architecture

```text
Mock Provider / CSV Provider
             |
             v
Standardized Listing Model
             |
             v
Validation and Deduplication
             |
             v
Database Updater
             |
             v
In-Memory SQLite Test Database
```

The prototype does not perform web scraping, contact
retailer websites, or modify the production database.

External collection, production database updates,
and scheduled execution remain disabled.

The automation directory is excluded from Vercel
deployments.

## Automation Testing

From the backend directory, run:

```bash
python -m automation.tests.simulate_updates
python -m automation.tests.test_safety
python -m automation.tests.test_scheduler
python -m automation.tests.test_integration
```

Testing covers:

- Initial listing insertion
- Price changes
- Product restocks
- Duplicate collection
- Outdated information
- Invalid prices and stock quantities
- Unknown kits and retailers
- Conflicting listings
- Transaction rollback
- Database isolation
- Safety restrictions
- Monthly scheduling calculations

The prototype passed its planned initial testing scenarios.

## Local Development

Python and PostgreSQL are required to run the web application.

Install the dependencies:

```bash
cd backend
python -m pip install -r requirements.txt
```

Configure a separate development database using environment
variables or a local .env file.

Supported configuration variables:

```text
DATABASE_URL
DATABASE_NAME
DATABASE_USER
DATABASE_PASSWORD
DATABASE_HOST
DATABASE_PORT
```

Database credentials must never be committed to GitHub.

After configuring a development database, the database
schema can be initialized using:

```bash
python createtables.py
```

Start the application:

```bash
python app.py
```

The complete production catalogue and retailer datasets
are not distributed with this repository. A fresh local
database will therefore not reproduce the full live
website without additional data.

The offline automation tests do not require PostgreSQL
or production database credentials.

## Current Limitations

- Only 20 kits are currently publicly available.
- Only two retailers are currently displayed.
- Prices and availability are manually maintained.
- Shipping estimates do not account for every possible
  destination or combined order.
- Authorized external data connectors are not implemented.
- Production PostgreSQL automation is not implemented.
- Actual scheduled execution is not implemented.
- Last-verification tracking requires further development.
- Unchanged observations do not currently advance the
  verification timestamp in the automation prototype.

## Future Development

- Expand the publicly available Gunpla catalogue.
- Add additional retailers where permitted.
- Integrate authorized retailer APIs or product data feeds.
- Implement automated monthly updates.
- Improve shipping calculations.
- Implement data freshness indicators.
- Expand automated testing.

## Disclaimer

GunplaDB is an independent, non-commercial educational
project.

It is not affiliated with Bandai, Bandai Namco, or any
listed retailer.

Retailer listings are provided for informational purposes.
Users should verify current prices, shipping costs, and
availability directly with the retailer before purchasing.

Gunpla and Gundam-related trademarks belong to their
respective owners.
