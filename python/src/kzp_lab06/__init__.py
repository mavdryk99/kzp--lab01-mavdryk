"""Пакет обробки CSV-даних готелю (КЗП, лабораторна робота № 6)."""

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import format_report, write_report
from kzp_lab06.analysis import make_summary

__all__ = ["DataError", "format_report", "load_records", "make_summary", "write_report"]
__version__ = "0.1.0"
