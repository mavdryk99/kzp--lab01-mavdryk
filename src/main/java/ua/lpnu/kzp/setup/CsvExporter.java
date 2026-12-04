package ua.lpnu.kzp.setup;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;

/** Універсальний експортер: записує в CSV поля, позначені анотацією CsvColumn. */
public final class CsvExporter {

    /* Забороняє створення екземплярів службового класу. */
    private CsvExporter() {
    }

    /**
     * Записує анотовані поля об'єктів у CSV з UTF-8.
     *
     * @param <T> тип записів
     * @param path шлях до CSV-файла
     * @param type клас записів (потрібен для заголовка навіть без жодного запису)
     * @param records записи для експорту
     * @throws DataStorageException якщо поля неможливо прочитати або файл записати
     */
    public static <T> void write(Path path, Class<T> type, List<? extends T> records)
            throws DataStorageException {
        List<Field> fields = annotatedFields(type);

        StringBuilder csv = new StringBuilder();
        csv.append(fields.stream()
                        .map(field -> escape(field.getAnnotation(CsvColumn.class).value()))
                        .collect(Collectors.joining(",")))
                .append(System.lineSeparator());

        for (T record : records) {
            List<String> values = new ArrayList<>();
            for (Field field : fields) {
                try {
                    values.add(escape(String.valueOf(field.get(record))));
                } catch (IllegalAccessException exception) {
                    throw new DataStorageException(
                            "Не вдалося прочитати поле %s".formatted(field.getName()), exception);
                }
            }
            csv.append(String.join(",", values)).append(System.lineSeparator());
        }

        try {
            Path parent = path.getParent();
            if (parent != null) {
                Files.createDirectories(parent);
            }
            Files.writeString(path, csv.toString(), StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING,
                    StandardOpenOption.WRITE);
        } catch (IOException exception) {
            throw new DataStorageException("Не вдалося записати CSV: %s".formatted(path), exception);
        }
    }

    /* Збирає анотовані поля класу й усіх його предків; порядок визначається іменем поля. */
    private static List<Field> annotatedFields(Class<?> type) throws DataStorageException {
        List<Field> fields = new ArrayList<>();
        for (Class<?> current = type; current != null && current != Object.class;
                current = current.getSuperclass()) {
            for (Field field : current.getDeclaredFields()) {
                if (field.isAnnotationPresent(CsvColumn.class)) {
                    if (!field.trySetAccessible()) {
                        throw new DataStorageException(
                                "Немає доступу до поля %s".formatted(field.getName()));
                    }
                    fields.add(field);
                }
            }
        }
        if (fields.isEmpty()) {
            throw new DataStorageException(
                    "Клас %s не має полів з @CsvColumn".formatted(type.getName()));
        }
        fields.sort(Comparator.comparing(Field::getName));
        return fields;
    }

    /* Оточує поле лапками, якщо воно містить кому, лапку або перенесення рядка; лапки подвоює. */
    private static String escape(String value) {
        boolean needsQuotes = value.contains(",") || value.contains("\"")
                || value.contains("\n") || value.contains("\r");
        if (!needsQuotes) {
            return value;
        }
        return "\"%s\"".formatted(value.replace("\"", "\"\""));
    }
}