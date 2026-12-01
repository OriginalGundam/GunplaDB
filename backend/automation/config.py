# GunplaDB Automation Configuration

# Master switch
AUTOMATION_ENABLED = False

# External retailer data collection
EXTERNAL_COLLECTION_ENABLED = False

# Automatic production database updates
AUTOMATIC_DATABASE_WRITES = False

# Scheduled execution
SCHEDULER_ENABLED = False

# Monthly update schedule
UPDATE_FREQUENCY = "monthly"
UPDATE_DAY = 1
UPDATE_HOUR = 3
UPDATE_TIMEZONE = "UTC"

# Testing configuration
TEST_MODE = True
DRY_RUN = True

# Retailer collection permissions
RETAILER_COLLECTION_ENABLED = {
    "Newtype": False,
    "Gundam Planet": False,
    "USA Gundam Store": False,
    "Toy Arena": False,
    "BigBadToyStore": False,
    "P-Bandai US": False,
}
