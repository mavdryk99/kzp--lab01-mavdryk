"""Пакет обробки CSV-даних готелю (КЗП, лабораторна робота № 7)."""

from kzp_lab07.analysis import make_summary
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_bookings
from kzp_lab07.models import Booking, PremiumBooking, ReportSummary, StandardBooking
from kzp_lab07.reporting import format_report, write_report

__all__ = [
    "Booking",
    "DataError",
    "PremiumBooking",
    "ReportSummary",
    "StandardBooking",
    "format_report",
    "load_bookings",
    "make_summary",
    "write_report",
]
__version__ = "0.2.0"
