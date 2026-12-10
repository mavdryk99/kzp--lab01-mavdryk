"""Модель предметної області: бронювання готелю, його підтипи та підсумок звіту."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date
from typing import Protocol

PREMIUM_RATE = 2000.0
PREMIUM_SURCHARGE = 0.10


class Priced(Protocol):
    """Протокол: усе, що вміє повернути повну вартість проживання."""

    def total_price(self) -> float: ...


class Booking:
    """Бронювання номера. Інваріанти перевіряються під час створення та зміни полів."""

    def __init__(self, room: int, guest: str, check_in: date, check_out: date, rate: float):
        self.room = room
        self.guest = guest
        self.rate = rate
        if check_out <= check_in:
            raise ValueError("check_out має бути пізніше за check_in")
        self._check_in = check_in
        self._check_out = check_out

    @property
    def room(self) -> int:
        return self._room

    @room.setter
    def room(self, value: int) -> None:
        if value < 0:
            raise ValueError("room не може бути від'ємним")
        self._room = value

    @property
    def guest(self) -> str:
        return self._guest

    @guest.setter
    def guest(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("guest не може бути порожнім")
        self._guest = value.strip()

    @property
    def rate(self) -> float:
        return self._rate

    @rate.setter
    def rate(self, value: float) -> None:
        if not math.isfinite(value):
            raise ValueError("rate має бути скінченним числом")
        if value < 0:
            raise ValueError("rate не може бути від'ємним")
        self._rate = float(value)

    @property
    def check_in(self) -> date:
        return self._check_in

    @property
    def check_out(self) -> date:
        return self._check_out

    @property
    def nights(self) -> int:
        """Кількість ночей обчислюється з дат, тому не може розійтися з ними."""
        return (self._check_out - self._check_in).days

    def is_active(self, reference_date: date) -> bool:
        """Ніч опорної дати входить у проживання; день виїзду вже вільний."""
        return self._check_in <= reference_date < self._check_out

    def total_price(self) -> float:
        """Спільна операція підтипів; у базовому класі не реалізована."""
        raise NotImplementedError

    def _state(self) -> tuple:
        return (self._room, self._guest, self._check_in, self._check_out, self._rate)

    def __str__(self) -> str:
        return (
            f"Кімната {self._room}, {self._guest}, "
            f"{self._check_in.isoformat()} — {self._check_out.isoformat()}, {self._rate:.2f}"
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(room={self._room!r}, guest={self._guest!r}, "
            f"check_in={self._check_in!r}, check_out={self._check_out!r}, rate={self._rate!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Booking):
            return NotImplemented
        return type(self) is type(other) and self._state() == other._state()

    # Об'єкт змінюваний (є setter-и), тому хешувати його не можна.
    __hash__ = None  # type: ignore[assignment]


class StandardBooking(Booking):
    """Звичайне бронювання: ночі помножені на тариф."""

    def total_price(self) -> float:
        return self.nights * self.rate


class PremiumBooking(Booking):
    """Преміальне бронювання: звичайна вартість плюс надбавка 10 %."""

    def total_price(self) -> float:
        return self.nights * self.rate * (1 + PREMIUM_SURCHARGE)


@dataclass(frozen=True)
class ReportSummary:
    """Незмінний підсумок для звіту."""

    reference_date: date
    count: int
    active_count: int
    total_nights: int
    busy_rooms: int
    total_rooms: int
    occupancy_percent: float
    longest: Booking | None
    rate_counts: tuple[tuple[float, int], ...]
    guests: tuple[str, ...]
    total_revenue: float
