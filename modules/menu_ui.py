# modules/menu_ui.py
import os
from datetime import datetime

from modules.models import ValidationError


class MenuUI:
    """Консольное меню. Вся логика — в LibraryService."""

    def __init__(self, service):
        self.service = service

    def run(self):
        print("=== Библиотека ===")
        while True:
            self._show_menu()
            try:
                choice = input("Пункт: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nВыход.")
                return

            if choice == "0":
                print("До свидания.")
                return

            action = self._actions().get(choice)
            if action is None:
                print("Неверный пункт меню.")
                continue

            try:
                action()
            except KeyboardInterrupt:
                print("\nПрервано.")
            except ValidationError as e:
                print(f"[Ошибка валидации] {e}")
            except FileNotFoundError as e:
                print(f"[Ошибка файла] {e}")
            except ValueError as e:
                print(f"[Ошибка данных] {e}")
            except Exception as e:  # на всякий случай, чтобы меню не падало
                print(f"[Ошибка] {e}")

    @staticmethod
    def _show_menu():
        print("\n1. Добавить книгу")
        print("2. Список книг")
        print("3. Поиск")
        print("4. Изменить книгу")
        print("5. Удалить книгу")
        print("6. Переместить книгу")
        print("7. Импорт из CSV")
        print("8. Экспорт в CSV")
        print("9. Отчёт")
        print("0. Выход")

    def _actions(self):
        return {
            "1": self._add_book,
            "2": self._list_books,
            "3": self._find,
            "4": self._update_book,
            "5": self._delete_book,
            "6": self._move_book,
            "7": self._import_csv,
            "8": self._export_books,
            "9": self._report,
        }

    # ---------- пункты меню ----------
    def _add_book(self):
        data = {
            "title": input("Название: ").strip(),
            "inv_number": input("Инв. номер: ").strip(),
            "category": input("Категория: ").strip(),
            "received_date": input("Дата (ГГГГ-ММ-ДД): ").strip(),
            "location": input("Корпус/место: ").strip(),
        }
        book = self.service.add_book(data)
        print(f"OK: добавлена {book}")

    def _list_books(self):
        books = self.service.list_books()
        if not books:
            print("Список пуст.")
            return
        for b in books:
            print(b)

    def _find(self):
        print("Искать по: 1) названию  2) инв. номеру  3) категории")
        field_map = {"1": "title", "2": "inv_number", "3": "category"}
        choice = input("Поле: ").strip()
        if choice not in field_map:
            print("Неверный выбор.")
            return
        value = input("Строка поиска: ").strip()
        results = self.service.find(field_map[choice], value)
        if not results:
            print("Ничего не найдено.")
            return
        for b in results:
            print(b)

    def _update_book(self):
        inv = input("Инв. номер книги: ").strip()
        changes = {}
        for key, label in (
            ("title", "Название"),
            ("category", "Категория"),
            ("location", "Корпус/место"),
        ):
            v = input(f"{label} (Enter — не менять): ").strip()
            if v:
                changes[key] = v
        if not changes:
            print("Изменений нет.")
            return
        book = self.service.update_book(inv, changes)
        print(f"OK: обновлено → {book}")

    def _delete_book(self):
        inv = input("Инв. номер для удаления: ").strip()
        confirm = input(f"Удалить {inv}? (y/N): ").strip().lower()
        if confirm != "y":
            print("Отменено.")
            return
        self.service.delete_book(inv)
        print("OK: удалено.")

    def _move_book(self):
        inv = input("Инв. номер: ").strip()
        new_loc = input("Новый корпус/место: ").strip()
        self.service.move_book(inv, new_loc)
        print("OK: перемещено.")

    def _import_csv(self):
        path = input("Путь к CSV: ").strip()
        added, errors = self.service.import_from_csv(path)
        print(f"Импортировано: {added}, ошибок: {len(errors)}")
        for e in errors:
            print(f"  - {e}")

    def _export_books(self):
        books = self.service.list_books()
        if not books:
            print("Нет данных для экспорта.")
            return
        path = input("Куда сохранить CSV (например, data/export.csv): ").strip()
        self.service.export_books(books, path)
        print(f"OK: сохранено → {path}")

    def _report(self):
        os.makedirs("reports", exist_ok=True)
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        path = os.path.join("reports", filename)
        self.service.save_report(path)
        print(f"OK: отчёт сохранён → {path}")