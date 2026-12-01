from automation import config
from automation.safety import (
    AutomationDisabledError,
    require_external_collection,
    require_production_write,
    require_scheduler
)


def expect_blocked(name, action):

    try:
        action()

    except AutomationDisabledError as error:
        print(f"PASS: {name} blocked - {error}")

    else:
        raise AssertionError(f"FAIL: {name} was not blocked.")


def run_tests():

    expect_blocked(
        "External collection",
        lambda: require_external_collection("Newtype")
    )

    expect_blocked(
        "Production database write",
        require_production_write
    )

    expect_blocked(
        "Scheduler",
        require_scheduler
    )


if __name__ == "__main__":

    print("TEST 1: Default configuration")
    run_tests()

    print("\nTEST 2: Accidental activation")

    config.AUTOMATION_ENABLED = True
    config.EXTERNAL_COLLECTION_ENABLED = True
    config.AUTOMATIC_DATABASE_WRITES = True
    config.SCHEDULER_ENABLED = True
    config.TEST_MODE = False
    config.DRY_RUN = False
    config.RETAILER_COLLECTION_ENABLED["Newtype"] = True

    run_tests()

    print("\nAll safety tests passed.")
