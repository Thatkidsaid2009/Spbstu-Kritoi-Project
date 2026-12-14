import os
import psycopg2
from psycopg2 import errors, sql
from modules.models import Book

class Database:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "5432")
        self.dbname = os.getenv("DB_NAME")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        if not all([self.dbname, self.user, self.password]):
            raise RuntimeError("Не заданы переменные окружения DB_NAME, DB_USER или DB_PASSWORD.")

    def _connect(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password
        )

    @staticmethod
    def _row_to_book(row) -> Book:
        return Book(
            book_id=row[0],
            title=row[1],
            inv_number=row[2],
            category=row[3],
            received_date=row[4],
            location=row[5]
        )

    def add_book(self, book: Book) -> Book:
        query = """
            INSERT INTO books (title, inv_number, category, received_date, location)
            VALUES (%s, %s, %s, %s, %s) RETURNING id;
        """
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (
                        book.title,
                        book.inv_number,
                        book.category,
                        book.received_date,
                        book.location
                    ))
                    book.id = cur.fetchone()[0]
                    conn.commit()
                    return book
        except errors.UniqueViolation:
            raise ValueError(f"Книга с номером «{book.inv_number}» уже существует.")
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def get_all(self) -> list[Book]:
        query = "SELECT id, title, inv_number, category, received_date, location FROM books ORDER BY id;"
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query)
                    return [self._row_to_book(row) for row in cur.fetchall()]
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def search(self, field: str, value: str) -> list[Book]:
        allowed = {"title", "inv_number", "category"}
        if field not in allowed:
            raise ValueError(f"Недопустимое поле поиска: {field}")

        query = sql.SQL(
            "SELECT id, title, inv_number, category, received_date, location "
            "FROM books WHERE {} ILIKE %s ORDER BY id;"
        ).format(sql.Identifier(field))

        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (f"%{value}%",))
                    return [self._row_to_book(row) for row in cur.fetchall()]
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def update_book(self, book: Book) -> None:
        query = """
            UPDATE books
            SET title = %s, inv_number = %s, category = %s, received_date = %s, location = %s
            WHERE id = %s;
        """
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (
                        book.title,
                        book.inv_number,
                        book.category,
                        book.received_date,
                        book.location,
                        book.id
                    ))
                    conn.commit()
        except errors.UniqueViolation:
            raise ValueError("Номер книги уже занят другой записью.")
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def move_book(self, book_id: int, new_location: str) -> None:
        query = "UPDATE books SET location = %s WHERE id = %s;"
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (new_location, book_id))
                    conn.commit()
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def delete_book(self, book_id: int) -> None:
        query = "DELETE FROM books WHERE id = %s;"
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (book_id,))
                    conn.commit()
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")
