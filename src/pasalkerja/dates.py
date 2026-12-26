"""Decide which day's law a question is about."""

from datetime import date, datetime, timedelta, timezone

NEW_LAW_FROM = "2026-10-28"  # Law 27/2026, Article 313
FUTURE = "Tanggalnya belum tiba. Aturan di bawah masih bisa berubah sebelum hari itu."
UNCERTAIN = (
    "Belum pasti: kejadiannya dimulai sebelum UU 27/2026 berlaku dan masih berjalan. "
    "UU 27/2026 tidak mengatur peralihannya, jadi aturan pada kedua tanggal ditampilkan."
)


def valid_day(text: str) -> str:
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise ValueError(f"{text!r} is not a date like 2025-03-31") from None


def today() -> str:
    """Return the date in Western Indonesia, also on a server that runs on UTC."""
    return datetime.now(timezone(timedelta(hours=7))).date().isoformat()


def days_to_show(day: str | None, ongoing: bool) -> tuple[list[str], str]:
    """Return the dates whose rules matter, and what the reader must know about them."""
    now = today()
    if day is None:
        return [now], f"Tanpa tanggal kejadian, dipakai aturan hari ini ({now})."
    if day > now:
        return [day], FUTURE
    if ongoing and day < NEW_LAW_FROM <= now:
        return [day, now], UNCERTAIN
    return [day], ""
