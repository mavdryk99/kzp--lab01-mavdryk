# КЗП: лабораторні роботи

## Лабораторна робота № 7: об'єктно-орієнтована обробка даних у Python

### Призначення

Python-пакет `kzp_lab07` (каталог `python/`) читає CSV-файл із бронюваннями готелю, перетворює
рядки на об'єкти `StandardBooking` і `PremiumBooking`, обчислює показники та записує текстовий
звіт. Це об'єктна версія лабораторної № 6: формат CSV і початок звіту не змінились.
Java-роботи (1-5) лишаються в корені репозиторію (теги `v1`-`v5`), Python-робота № 6 має тег `v6`.

### Модель (варіант 14)

| Клас | Призначення |
|---|---|
| `Booking` | базовий клас: `room`, `guest`, `rate` із перевіркою, дати лише для читання, `nights`, `is_active()` |
| `StandardBooking` | `total_price() = nights * rate` (тариф менше 2000) |
| `PremiumBooking` | `total_price() = nights * rate * 1.10` (тариф від 2000) |
| `ReportSummary` | `@dataclass(frozen=True)` із підсумком для звіту |
| `Priced` | `Protocol` з методом `total_price()` |

Спеціальні методи `Booking`: `__str__`, `__repr__`, `__eq__` (`__hash__` вимкнено, бо об'єкт змінюваний).
Впорядкування: функція `chronological` за ключем `(check_in, room)`.

### Формат CSV

```text
room,guest,check_in,check_out,rate
```

| Поле | Тип | Правило |
|---|---|---|
| `room` | ціле число | не від'ємне |
| `guest` | текст | не порожній; кома або лапки екрануються лапками CSV |
| `check_in` | дата `YYYY-MM-DD` | день заїзду |
| `check_out` | дата `YYYY-MM-DD` | пізніше за `check_in` |
| `rate` | дробове число | не від'ємне, скінченне |

Файл лише із заголовком дає звіт із нулями. Хибний рядок відхиляється `DataError` з номером рядка.

### Структура

```text
python/
├── pyproject.toml
├── data/input.csv
├── src/kzp_lab07/
│   ├── errors.py      # DataError
│   ├── models.py      # Booking, підтипи, Priced, ReportSummary
│   ├── loader.py      # CSV -> об'єкти, вибір підтипу
│   ├── analysis.py    # відбір, множини, summarize, total_revenue, make_summary
│   ├── reporting.py   # формат і запис звіту
│   └── cli.py         # аргументи й коди завершення
└── tests/             # pytest, 51 тест
```

### Запуск

Команди виконуються з каталогу `python/`.

Windows (PowerShell):

```text
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
kzp-report data\input.csv reports\summary.txt
```

macOS та Ubuntu:

```text
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
kzp-report data/input.csv reports/summary.txt
```

Якщо PowerShell забороняє активацію, використовуй `.venv\Scripts\python.exe -m ...`.
Аргумент `--date YYYY-MM-DD` задає опорну дату (за замовчуванням `2026-12-10`).

### Коди завершення

| Код | Значення |
|---|---|
| 0 | звіт записано |
| 1 | помилка даних або файла, повідомлення в stderr |
| 2 | неправильні аргументи |

### Перевірки

```text
python -m pytest
ruff check .
ruff format --check .
```

### Приклад звіту

```text
Опорна дата: 2026-12-10
Записів: 7
Активних бронювань: 3
Усього ночей: 28
Завантаження номерів: 3 з 6 (50.00%)
Найдовше проживання, ночей: 7 (кімната 150, Бойко, Андрій)
Кількість за тарифом:
  0.00: 1
  1100.00: 1
  1200.00: 2
  1500.00: 1
  2100.50: 1
  2500.00: 1
Унікальних гостей: 6
Гості: Іваненко Олег; Бойко, Андрій; Гринюк Олена; Коваль Ігор; Мельник Ірина; Петренко Марія
Загальна вартість проживань: 45652.75
```

Останній рядок нова версія додає до звіту лабораторної № 6; перші 13 рядків збігаються.