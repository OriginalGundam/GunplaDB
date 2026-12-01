from automation import config


class AutomationDisabledError(RuntimeError):
    pass


def require_external_collection(retailer):

    if not config.AUTOMATION_ENABLED:
        raise AutomationDisabledError(
            "Automation is disabled."
        )

    if config.TEST_MODE or config.DRY_RUN:
        raise AutomationDisabledError(
            "External collection is blocked in test or dry-run mode."
        )

    if not config.EXTERNAL_COLLECTION_ENABLED:
        raise AutomationDisabledError(
            "External collection is disabled."
        )

    if not config.RETAILER_COLLECTION_ENABLED.get(retailer, False):
        raise AutomationDisabledError(
            f"External collection is not authorized for {retailer}."
        )

    raise AutomationDisabledError(
        "External collection is not implemented."
    )


def require_production_write():

    if not config.AUTOMATION_ENABLED:
        raise AutomationDisabledError(
            "Automation is disabled."
        )

    if config.TEST_MODE or config.DRY_RUN:
        raise AutomationDisabledError(
            "Production writes are blocked in test or dry-run mode."
        )

    if not config.AUTOMATIC_DATABASE_WRITES:
        raise AutomationDisabledError(
            "Production database writes are disabled."
        )

    raise AutomationDisabledError(
        "Production database updater is not implemented."
    )


def require_scheduler():

    if not config.AUTOMATION_ENABLED:
        raise AutomationDisabledError(
            "Automation is disabled."
        )

    if not config.SCHEDULER_ENABLED:
        raise AutomationDisabledError(
            "Scheduled execution is disabled."
        )

    raise AutomationDisabledError(
        "Scheduled execution is not implemented."
    )
