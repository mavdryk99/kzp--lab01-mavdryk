## Лабораторна робота № 4: потокова обробка даних (Stream API)

### Призначення

Основні обчислення над списком бронювань готелю замінено на потокові запити.
Окремий клас `BookingQueries` містить запити, `Main` лише читає файл і формує звіт.

### Запити (клас `BookingQueries`)

| Метод | Що робить | Результат |
|---|---|---|
| `longStays` | відбирає довгі проживання (від 3 ночей), `filter` | `List<Booking>` |
| `roomNumbers` | перетворює бронювання на номери кімнат, `map` | `List<Integer>` |
| `countByKind` | кількість бронювань за категорією, `groupingBy` | `Map<RoomKind, Long>` |
| `nightsStatistics` | зведена статистика за ночами, `summarizingInt` | `IntSummaryStatistics` |
| `topLongest` | N найдовших: ночі за спаданням, потім номер, `sorted` і `limit` | `List<Booking>` |
| `findByRoom` | пошук за номером кімнати, `findFirst` | `Optional<Booking>` |

Метод `summarize` у `Main` теж переписано на потоки (`mapToInt`, `mapToDouble`).
Формат CSV і формат звіту не змінилися.

### Тести

```text
.\mvnw.cmd test
```

На macOS та Ubuntu: `./mvnw test`. Тести лежать у `src/test/java` (JUnit 5).

### Збірка та запуск

```text
.\mvnw.cmd clean compile
java -cp target/classes ua.lpnu.kzp.setup.Main
```

Аргументи `--help`, `--input <файл>`, `--output <файл>` працюють як раніше.

### Приклад виводу

```text
Коректних записів: 7
Сумарна кількість ночей: 24
Загальний виторг: 46102.50
Найдовше проживання: 7
Помилок: 3
Рядок 4: Числове поле має помилковий формат
Рядок 5: Ім'я гостя не може бути порожнім
Рядок 6: Невідома категорія номера: Президентський
```