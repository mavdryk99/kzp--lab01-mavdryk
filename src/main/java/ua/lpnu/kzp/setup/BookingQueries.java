package ua.lpnu.kzp.setup;

import java.util.Comparator;
import java.util.EnumMap;
import java.util.IntSummaryStatistics;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

/** Потокові запити до списку бронювань; без ручних циклів і без if за підтипом. */
public final class BookingQueries {
    /** Мінімальна кількість ночей, з якої проживання вважається довгим. */
    public static final int LONG_STAY_NIGHTS = 3;

    /** Кількість записів у рейтингу найдовших проживань. */
    public static final int TOP_N = 5;

    /* Забороняє створення екземплярів службового класу. */
    private BookingQueries() {
    }

    /**
     * Відбирає довгі проживання (від LONG_STAY_NIGHTS ночей).
     *
     * @param bookings усі бронювання
     * @return новий список довгих проживань у початковому порядку
     */
    public static List<Booking> longStays(List<Booking> bookings) {
        return bookings.stream()
                .filter(booking -> booking.getNights() >= LONG_STAY_NIGHTS)
                .toList();
    }

    /**
     * Перетворює бронювання на номери кімнат.
     *
     * @param bookings бронювання
     * @return номери кімнат у тому самому порядку
     */
    public static List<Integer> roomNumbers(List<Booking> bookings) {
        return bookings.stream()
                .map(Booking::getRoom)
                .toList();
    }

    /**
     * Групує бронювання за категорією номера й рахує їх кількість.
     *
     * @param bookings бронювання
     * @return карта «категорія → кількість» у порядку констант enum
     */
    public static Map<RoomKind, Long> countByKind(List<Booking> bookings) {
        return bookings.stream()
                .collect(Collectors.groupingBy(
                        Booking::getKind,
                        () -> new EnumMap<>(RoomKind.class),
                        Collectors.counting()));
    }

    /**
     * Обчислює зведену статистику за кількістю ночей.
     *
     * @param bookings бронювання
     * @return кількість, мінімум, максимум, сума й середнє
     */
    public static IntSummaryStatistics nightsStatistics(List<Booking> bookings) {
        return bookings.stream()
                .collect(Collectors.summarizingInt(Booking::getNights));
    }

    /**
     * Повертає пер ші N найдовших проживань: ночі за спаданням, потім номер кімнати за зростанням.
     *
     * @param bookings бронювання
     * @param limit кількість записів; 0 дає порожній результат
     * @return не більше limit записів
     * @throws IllegalArgumentException якщо limit від'ємний
     */
    public static List<Booking> topLongest(List<Booking> bookings, int limit) {
        if (limit < 0) {
            throw new IllegalArgumentException("N не може бути від'ємним");
        }
        Comparator<Booking> byNightsThenRoom = Comparator
                .comparingInt(Booking::getNights).reversed()
                .thenComparingInt(Booking::getRoom);
        return bookings.stream()
                .sorted(byNightsThenRoom)
                .limit(limit)
                .toList();
    }

    /**
     * Шукає перше бронювання за номером кімнати.
     *
     * @param bookings бронювання
     * @param room номер кімнати
     * @return перше знайдене бронювання або порожній Optional
     */
    public static Optional<Booking> findByRoom(List<Booking> bookings, int room) {
        return bookings.stream()
                .filter(booking -> booking.getRoom() == room)
                .findFirst();
    }
}