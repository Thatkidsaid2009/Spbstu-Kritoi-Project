# scripts/check_ui.py
"""Ручная проверка UI без PostgreSQL: FakeDB вместо Database."""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.models import Book
from modules.service import LibraryService
from modules.file_manager import FileManager
from modules.menu_ui import MenuUI


class FakeDB:
    """In-memory замена Database — только для локальной проверки UI."""

    def __init__(self):
        self._rows = []
        self._next_id = 1

    def add_book(self, book: Book) -> Book:
        book.id = self._next_id
        self._next_id += 1
        self._rows.append(book)
        return book

    def get_all(self):
        return list(self._rows)

    def search(self, field, value):
        v = value.lower()
        return [b for b in self._rows if v in str(getattr(b, field)).lower()]

    def update_book(self, book: Book):
        for i, b in enumerate(self._rows):
            if b.id == book.id:
                self._rows[i] = book
                return

    def delete_book(self, book_id: int):
        self._rows = [b for b in self._rows if b.id != book_id]

    def move_book(self, book_id: int, new_location: str):
        for b in self._rows:
            if b.id == book_id:
                b.location = new_location
                return


if __name__ == "__main__":
    service = LibraryService(FakeDB(), FileManager())
    MenuUI(service).run()