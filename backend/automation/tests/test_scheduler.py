from datetime import datetime, timezone

from automation.scheduler import next_update_time


cases = [
    (
        "Before monthly update",
        "2026-12-01T01:00:00+00:00",
        "2026-12-01T03:00:00+00:00"
    ),
    (
        "After monthly update",
        "2026-11-15T12:00:00+00:00",
        "2026-12-01T03:00:00+00:00"
    ),
    (
        "Year rollover",
        "2026-12-15T12:00:00+00:00",
        "2027-01-01T03:00:00+00:00"
    ),
    (
        "Leap year",
        "2028-02-29T12:00:00+00:00",
        "2028-03-01T03:00:00+00:00"
    ),
    (
        "Exact scheduled time",
        "2026-12-01T03:00:00+00:00",
        "2027-01-01T03:00:00+00:00"
    )
]


for name, current, expected in cases:

    result = next_update_time(
        datetime.fromisoformat(current)
    )

    assert result == datetime.fromisoformat(expected), (
        f"FAIL: {name}: {result}"
    )

    print(f"PASS: {name} - {result.isoformat()}")


print("\nAll scheduler tests passed.")

print(
    "Next theoretical update:",
    next_update_time().isoformat()
)
