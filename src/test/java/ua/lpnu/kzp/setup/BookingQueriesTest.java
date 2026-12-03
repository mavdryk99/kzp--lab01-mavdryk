package ua.lpnu.kzp.setup;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** Перевіряє потокові запити до списку бронювань. */
class BookingQueriesTest {
    private static final List<String> LINES = List.of(
            "101;Іваненко Олег;3;1200.00;Стандарт",
            "205;Петренко Марія;5;2100.50;Люкс",
            "310;Коваль Ігор;2;1500.00;Напівлюкс",
            "101;Мельник Ірина;3;1300.00;Стандарт",
            "150;Шевчук Андрій;3;1100.00;Напівлюкс",
            "330;Гринюк Олена;7;2500.00;Люкс",
            "118;Савчук Дмитро;1;900.00;Стандарт");

    private static List<Booking> sample() {
        return LINES.stream().map(Booking::fromCsv).toList();
    }

    @Test
    void longStaysIncludesBoundaryValue() {
        List<Booking> result = BookingQueries.longStays(sample());
        assertEquals(List.of(101, 205, 101, 150, 330), BookingQueries.roomNumbers(result));
    }

    @Test
    void roomNumbersMapsEveryBooking() {
        assertEquals(List.of(101, 205, 310, 101, 150, 330, 118),
                BookingQueries.roomNumbers(sample()));
    }

    @Test
    void countByKindGroupsByCategory() {
        Map<RoomKind, Long> expected = Map.of(
                RoomKind.STANDARD, 3L, RoomKind.SEMI_LUX, 2L, RoomKind.LUX, 2L);
        assertEquals(expected, BookingQueries.countByKind(sample()));
    }

    @Test
    void nightsStatisticsAreCorrect() {
        var statistics = BookingQueries.nightsStatistics(sample());
        assertEquals(7, statistics.getCount());
        assertEquals(1, statistics.getMin());
        assertEquals(7, statistics.getMax());
        assertEquals(24, statistics.getSum());
    }

    @Test
    void topLongestSortsByNightsThenRoom() {
        List<Booking> top = BookingQueries.topLongest(sample(), BookingQueries.TOP_N);
        assertEquals(List.of(330, 205, 101, 101, 150), BookingQueries.roomNumbers(top));
        assertEquals("Іваненко Олег", top.get(2).getGuest());
    }

    @Test
    void topLongestHandlesZeroAndLargeLimit() {
        assertTrue(BookingQueries.topLongest(sample(), 0).isEmpty());
        assertEquals(7, BookingQueries.topLongest(sample(), 99).size());
    }

    @Test
    void topLongestRejectsNegativeLimit() {
        assertThrows(IllegalArgumentException.class,
                () -> BookingQueries.topLongest(sample(), -1));
    }

    @Test
    void findByRoomReturnsFirstMatchOrEmpty() {
        assertEquals("Іваненко Олег",
                BookingQueries.findByRoom(sample(), 101).orElseThrow().getGuest());
        assertTrue(BookingQueries.findByRoom(sample(), 999).isEmpty());
    }

    @Test
    void emptyInputGivesEmptyResults() {
        List<Booking> empty = List.of();
        assertTrue(BookingQueries.longStays(empty).isEmpty());
        assertTrue(BookingQueries.roomNumbers(empty).isEmpty());
        assertTrue(BookingQueries.countByKind(empty).isEmpty());
        assertEquals(0, BookingQueries.nightsStatistics(empty).getCount());
        assertTrue(BookingQueries.topLongest(empty, 5).isEmpty());
        assertTrue(BookingQueries.findByRoom(empty, 101).isEmpty());
    }

    @Test
    void queriesDoNotModifyInput() {
        List<Booking> data = sample();
        List<Booking> before = List.copyOf(data);
        BookingQueries.topLongest(data, 5);
        BookingQueries.longStays(data);
        assertEquals(before, data);
    }
}