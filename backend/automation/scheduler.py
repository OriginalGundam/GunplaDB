from datetime import datetime, timezone

from automation import config
from automation.safety import require_scheduler


def next_update_time(now=None):

    if now is None:
        now = datetime.now(timezone.utc)

    if now.utcoffset() is None:
        raise ValueError("Timezone-aware datetime required.")

    now = now.astimezone(timezone.utc)

    if config.UPDATE_FREQUENCY != "monthly":
        raise ValueError("Unsupported update frequency.")

    if config.UPDATE_TIMEZONE != "UTC":
        raise ValueError("Only UTC scheduling is supported.")

    if not 1 <= config.UPDATE_DAY <= 28:
        raise ValueError("Update day must be between 1 and 28.")

    if not 0 <= config.UPDATE_HOUR <= 23:
        raise ValueError("Invalid update hour.")

    candidate = datetime(
        now.year,
        now.month,
        config.UPDATE_DAY,
        config.UPDATE_HOUR,
        tzinfo=timezone.utc
    )

    if candidate <= now:

        year = now.year
        month = now.month + 1

        if month == 13:
            month = 1
            year += 1

        candidate = datetime(
            year,
            month,
            config.UPDATE_DAY,
            config.UPDATE_HOUR,
            tzinfo=timezone.utc
        )

    return candidate


def start_scheduler():
    require_scheduler()
