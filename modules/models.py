# modules/models.py
from datetime import date, datetime

DATE_FORMAT = "%Y-%m-%d"


class ValidationError(Exception):
    """Ошибка проверки данных книги."""


class Book:
    """Предметная сущность: учебник/пособие в библиотеке."""

    def __init__(self, title: str, inv_number: str, category: str,
                 received_date: date, location: str, book_id: int | None = None):
        self.id = book_id
        self.title = title
        self.inv_number = inv_number
        self.category = category
        self.received_date = received_date
        self.location = location

    def to_dict(self) -> dict:
        """Словарь для записи в CSV/JSON."""
        return {
            "title": self.title,
            "inv_number": self.inv_number,
            "category": self.category,
            "received_date": self.received_date.strftime(DATE_FORMAT),
            "location": self.location,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        """Создаёт Book из словаря (строка CSV). Бросает ValidationError."""
        try:
            received = datetime.strptime(
                str(data.get("received_date", "")).strip(), DATE_FORMAT
            ).date()
        except ValueError:
            raise ValidationError("Дата должна быть в формате ГГГГ-ММ-ДД")
        return cls(
            title=str(data.get("title", "")).strip(),
            inv_number=str(data.get("inv_number", "")).strip(),
            category=str(data.get("category", "")).strip(),
            received_date=received,
            location=str(data.get("location", "")).strip(),
            book_id=data.get("id"),
        )

    def __str__(self) -> str:
        return (f"[{self.inv_number}] {self.title} | {self.category} | "
                f"{self.received_date.strftime(DATE_FORMAT)} | {self.location}")
