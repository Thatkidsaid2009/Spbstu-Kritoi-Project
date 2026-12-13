import os
import psycopg2
from psycopg2 import errors, sql
from datetime import date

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
        return psycopg2.connect(host=self.host, port=self.port, dbname=self.dbname, user=self.user, password=self.password)

    def add_book(self, title: str, inv_number: str, category: str, received_date: date, location: str) -> int:
        query = "INSERT INTO books (title, inv_number, category, received_date, location) VALUES (%s, %s, %s, %s, %s) RETURNING id;"
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (title, inv_number, category, received_date, location))
                    book_id = cur.fetchone()[0]
                    conn.commit()
                    return book_id
        except errors.UniqueViolation:
            raise ValueError(f"Книга с номером «{inv_number}» уже существует.")
        except psycopg2.OperationalError as e:
            raise RuntimeError(f"Не удалось подключиться к базе данных: {e}")

    def get_all(self) -> list[dict]:
        query = "SELECT id, title, inv_number, category, received_date, location FROM books ORDER BY id;"
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                rows = cur.fetchall()
                return self._rows_to_dicts(cur, rows)

    def search(self, query: str) -> list[dict]:
        sql_query = "SELECT id, title, inv_number, category, received_date, location FROM books WHERE title ILIKE %s OR inv_number ILIKE %s OR category ILIKE %s ORDER BY id;"
        pattern = f"%{query}%"
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_query, (pattern, pattern, pattern))
                rows = cur.fetchall()
                return self._rows_to_dicts(cur, rows)

    def get_by_id(self, book_id: int) -> dict | None:
        query = "SELECT id, title, inv_number, category, received_date, location FROM books WHERE id = %s;"
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (book_id,))
                row = cur.fetchone()
                return self._row_to_dict(cur, row) if row else None

    def update_book(self, book_id: int, **fields) -> bool:
        allowed = {"title", "inv_number", "category", "received_date", "location"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if not updates: return False
        set_clause = sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(k)) for k in updates)
        query = sql.SQL("UPDATE books SET {} WHERE id = %s;").format(set_clause)
        params = list(updates.values()) + [book_id]
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, params)
                    conn.commit()
                    return cur.rowcount > 0
        except errors.UniqueViolation:
            raise ValueError("Номер книги уже занят другой записью.")

    def move_book(self, book_id: int, new_location: str) -> bool:
        return self.update_book(book_id, location=new_location)

    def delete_book(self, book_id: int) -> bool:
        query = "DELETE FROM books WHERE id = %s;"
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (book_id,))
                conn.commit()
                return cur.rowcount > 0

    @staticmethod
    def _row_to_dict(cur, row) -> dict:
        columns = [desc[0] for desc in cur.description]
        return dict(zip(columns, row))

    def _rows_to_dicts(self, cur, rows) -> list[dict]:
        return [self._row_to_dict(cur, row) for row in rows]