from datetime import UTC, datetime, tzinfo

import pytest

from pasalkerja import dates


@pytest.mark.parametrize(
    ("utc", "day"),
    [
        (datetime(2026, 10, 27, 16, 59, tzinfo=UTC), "2026-10-27"),
        (datetime(2026, 10, 27, 17, 0, tzinfo=UTC), "2026-10-28"),
    ],
)
def test_today_follows_indonesian_time(
    monkeypatch: pytest.MonkeyPatch, utc: datetime, day: str
) -> None:
    class Now(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> datetime:  # type: ignore[override]
            return utc.astimezone(tz)

    monkeypatch.setattr(dates, "datetime", Now)
    assert dates.today() == day


@pytest.mark.parametrize(
    ("day", "ongoing", "days", "note"),
    [
        (None, False, ["2026-12-26"], "Tanpa tanggal"),
        ("2025-03-03", False, ["2025-03-03"], ""),
        ("2025-03-03", True, ["2025-03-03", "2026-12-26"], "Belum pasti"),
        ("2026-11-01", True, ["2026-11-01"], ""),
        ("2027-01-01", True, ["2027-01-01"], "Tanggalnya belum tiba"),
    ],
)
def test_days_to_show(
    monkeypatch: pytest.MonkeyPatch, day: str | None, ongoing: bool, days: list[str], note: str
) -> None:
    monkeypatch.setattr(dates, "today", lambda: "2026-12-26")
    shown, said = dates.days_to_show(day, ongoing)
    assert shown == days
    assert said.startswith(note) and bool(said) == bool(note)
