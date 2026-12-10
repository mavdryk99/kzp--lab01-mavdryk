"""Тести моделі: інваріанти, рядкові представлення, рівність, підтипи."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kzp_lab07 import Booking, PremiumBooking, StandardBooking
from kzp_lab07.analysis import chronological, total_revenue
from kzp_lab07.models import Priced, ReportSummary

D1, D2 = date(2026, 12, 8), date(2026, 12, 12)


def make(room=101, guest="Олег", rate=1200.0, cls=StandardBooking):
    return cls(room, guest, D1, D2, rate)


def test_nights_is_derived_from_dates() -> None:
    assert make().nights == 4


def test_guest_is_stripped() -> None:
    assert make(guest="  Олег  ").guest == "Олег"


@pytest.mark.parametrize("guest", ["", "   "])
def test_blank_guest_rejected(guest) -> None:
    with pytest.raises(ValueError):
        make(guest=guest)


def test_negative_room_rejected() -> None:
    with pytest.raises(ValueError):
        make(room=-1)


@pytest.mark.parametrize("rate", [-0.01, float("nan"), float("inf")])
def test_bad_rate_rejected(rate) -> None:
    with pytest.raises(ValueError):
        make(rate=rate)


def test_checkout_must_be_after_checkin() -> None:
    with pytest.raises(ValueError):
        StandardBooking(1, "Олег", D2, D1, 1.0)
    with pytest.raises(ValueError):
        StandardBooking(1, "Олег", D1, D1, 1.0)


def test_setters_validate_after_creation() -> None:
    booking = make()
    booking.rate = 900
    assert booking.rate == 900.0
    with pytest.raises(ValueError):
        booking.rate = -5
    assert booking.rate == 900.0


def test_dates_are_read_only() -> None:
    with pytest.raises(AttributeError):
        make().check_in = D2  # type: ignore[misc]


def test_is_active_boundaries() -> None:
    booking = make()
    assert booking.is_active(D1)
    assert not booking.is_active(D2)


def test_str_and_repr() -> None:
    booking = make()
    assert str(booking) == "Кімната 101, Олег, 2026-12-08 — 2026-12-12, 1200.00"
    assert repr(booking).startswith("StandardBooking(room=101, guest='Олег'")


def test_equality_same_state_same_type() -> None:
    assert make() == make()
    assert make() != make(room=102)


def test_equality_different_type_not_equal() -> None:
    assert make(cls=StandardBooking) != make(cls=PremiumBooking)


def test_equality_with_foreign_object() -> None:
    assert make() != "бронювання"
    assert make().__eq__(42) is NotImplemented


def test_mutable_booking_is_unhashable() -> None:
    with pytest.raises(TypeError):
        hash(make())


def test_base_total_price_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        Booking(1, "Олег", D1, D2, 1.0).total_price()


def test_total_price_of_subtypes() -> None:
    assert make(rate=1000.0).total_price() == 4000.0
    assert make(rate=2000.0, cls=PremiumBooking).total_price() == pytest.approx(8800.0)


def test_total_revenue_accepts_any_priced_object() -> None:
    class Fixed:
        def total_price(self) -> float:
            return 10.0

    priced: list[Priced] = [make(rate=1000.0), Fixed()]
    assert total_revenue(priced) == 4010.0


def test_chronological_orders_by_checkin_then_room() -> None:
    a = StandardBooking(5, "А", date(2026, 12, 9), date(2026, 12, 10), 1.0)
    b = StandardBooking(3, "Б", date(2026, 12, 9), date(2026, 12, 10), 1.0)
    c = StandardBooking(9, "В", date(2026, 12, 1), date(2026, 12, 2), 1.0)
    assert chronological([a, b, c]) == [c, b, a]


def test_summary_is_frozen() -> None:
    summary = ReportSummary(D1, 0, 0, 0, 0, 0, 0.0, None, (), (), 0.0)
    with pytest.raises(FrozenInstanceError):
        summary.count = 5  # type: ignore[misc]
