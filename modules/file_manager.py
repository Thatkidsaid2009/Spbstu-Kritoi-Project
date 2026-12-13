# modules/file_manager.py
import csv
import os

CSV_FIELDS = ["title", "inv_number", "category", "received_date", "location"]


class FileManager:
    """Чтение/запись CSV и текстовых отчётов. Никакой бизнес-логики."""

    def read_csv(self, path: str) -> list[dict]:
        """Читает CSV, возвращает список словарей (строки, без преобразования типов).

        Бросает FileNotFoundError / ValueError при структурных проблемах файла.
        Построчные ошибки (пустое поле, плохая дата) — забота сервиса.
        """
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Файл не найден: {path}")

        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("Файл пуст или отсутствует строка заголовка")

            missing = [c for c in CSV_FIELDS if c not in reader.fieldnames]
            if missing:
                raise ValueError(
                    f"В файле нет обязательных колонок: {', '.join(missing)}"
                )

            rows = []
            for raw in reader:
                # пропускаем полностью пустые строки
                if not any((v or "").strip() for v in raw.values()):
                    continue
                rows.append({
                    key: (raw.get(key) or "").strip()
                    for key in CSV_FIELDS
                })
        return rows

    def write_csv(self, path: str, rows: list[dict]) -> None:
        """Пишет список словарей в CSV с фиксированным порядком колонок."""
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in CSV_FIELDS})

    def write_text(self, path: str, text: str) -> None:
        """Пишет текст (отчёт) в файл, создавая родительские папки."""
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)