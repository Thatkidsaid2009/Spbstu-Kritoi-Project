# modules/service.py
from collections import Counter

from modules.models import Book, ValidationError


class LibraryService:
    """Бизнес-логика: связывает Database и FileManager.

    Ожидаемый интерфейс Database (согласовать с коллегой):
      add_book(book) -> Book (с заполненным id)
      get_all() -> list[Book]
      search(field, value) -> list[Book]   # field: title | inv_number | category
      update_book(book) -> None
      delete_book(book_id) -> None
      move_book(book_id, new_location) -> None

    Ожидаемый интерфейс FileManager:
      read_csv(path) -> list[dict]
      write_csv(path, rows: list[dict]) -> None
      write_text(path, text: str) -> None
    """

    def __init__(self, db, file_manager):
        self.db = db
        self.fm = file_manager

    # ---------- вспомогательное ----------
    def _get_by_number(self, inv_number: str) -> Book | None:
        """Точное совпадение номера (search может искать по части строки)."""
        for b in self.db.search("inv_number", inv_number.strip()):
            if b.inv_number == inv_number.strip():
                return b
        return None

    # ---------- проверки ----------
    def validate(self, book: Book, check_unique: bool = True) -> None:
        if not book.title:
            raise ValidationError("Название обязательно")
        if not book.inv_number:
            raise ValidationError("Номер обязателен")
        if not book.category:
            raise ValidationError("Категория обязательна")
        if not book.location:
            raise ValidationError("Место хранения обязательно")
        if check_unique and self._get_by_number(book.inv_number):
            raise ValidationError(f"Номер {book.inv_number} уже существует")

    # ---------- операции с книгами ----------
    def add_book(self, data: dict) -> Book:
        book = Book.from_dict(data)
        self.validate(book)
        return self.db.add_book(book)

    def list_books(self) -> list[Book]:
        return self.db.get_all()

    def find(self, field: str, value: str) -> list[Book]:
        if field not in ("title", "inv_number", "category"):
            raise ValidationError("Поиск возможен по названию, номеру или категории")
        if not value.strip():
            raise ValidationError("Введите строку для поиска")
        return self.db.search(field, value.strip())

    def update_book(self, inv_number: str, new_data: dict) -> Book:
        book = self._get_by_number(inv_number)
        if not book:
            raise ValidationError(f"Книга с номером {inv_number} не найдена")
        for key in ("title", "category", "location"):
            if new_data.get(key):
                setattr(book, key, new_data[key].strip())
        self.validate(book, check_unique=False)
        self.db.update_book(book)
        return book

    def move_book(self, inv_number: str, new_location: str) -> None:
        if not new_location.strip():
            raise ValidationError("Новое место хранения обязательно")
        book = self._get_by_number(inv_number)
        if not book:
            raise ValidationError(f"Книга с номером {inv_number} не найдена")
        self.db.move_book(book.id, new_location.strip())

    def delete_book(self, inv_number: str) -> None:
        book = self._get_by_number(inv_number)
        if not book:
            raise ValidationError(f"Книга с номером {inv_number} не найдена")
        self.db.delete_book(book.id)

    # ---------- файлы ----------
    def import_from_csv(self, path: str) -> tuple[int, list[str]]:
        """Возвращает (сколько добавлено, список ошибок по строкам)."""
        rows = self.fm.read_csv(path)
        added, errors = 0, []
        for i, row in enumerate(rows, start=2):  # строка 1 — заголовок
            try:
                self.add_book(row)
                added += 1
            except ValidationError as e:
                errors.append(f"Строка {i}: {e}")
        return added, errors

    def export_books(self, books: list[Book], path: str) -> None:
        self.fm.write_csv(path, [b.to_dict() for b in books])

    # ---------- отчёт ----------
    def build_report(self) -> str:
        books = self.db.get_all()
        by_cat = Counter(b.category for b in books)
        by_loc = Counter(b.location for b in books)
        lines = [f"ОТЧЁТ ПО КАТАЛОГУ (всего книг: {len(books)})", "",
                 "По категориям:"]
        lines += [f"  {c}: {n}" for c, n in sorted(by_cat.items())]
        lines += ["", "По местам хранения:"]
        lines += [f"  {l}: {n}" for l, n in sorted(by_loc.items())]
        return "\n".join(lines)

    def save_report(self, path: str) -> None:
        self.fm.write_text(path, self.build_report())
