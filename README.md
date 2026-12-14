# Система учета библиотечного фонда

Консольное приложение на Python для управления книжным фондом с хранением данных в PostgreSQL, импортом/экспортом CSV и генерацией отчетов.

## Структура проекта
* `main.py` — точка входа в приложение.
* `schema.sql` — SQL-скрипт для создания таблицы `books`.
* `modules/database.py` — слой работы с PostgreSQL (CRUD-операции, поиск, перемещение).
* `modules/models.py` — предметная модель `Book` и исключения валидации.
* `modules/service.py` — бизнес-логика, проверка данных и генерация отчетов.
* `modules/file_manager.py` — импорт/экспорт CSV и сохранение отчетов.
* `modules/menu_ui.py` — консольный интерфейс пользователя.
* `data/` — тестовые CSV-файлы (корректные и с ошибками для проверки).
* `reports/` — директория для сохранения текстовых отчетов.

## Установка и настройка

### 1. Клонирование и установка зависимостей
```bash
git clone https://github.com/Thatkidsaid2009/Spbstu-Kritoi-Project.git
cd Spbstu-Kritoi-Project

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Настройка PostgreSQL
1. Создайте базу данных `library_db` (через pgAdmin или `psql`).
2. Выполните SQL-скрипт из файла `schema.sql` внутри созданной базы для создания таблицы `books`.

### 3. Переменные окружения
Скопируйте `.env.example` в `.env` и заполните данные для подключения к вашей БД:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=library_db
DB_USER=postgres
DB_PASSWORD=ваш_пароль
```

## Запуск
```bash
python main.py
```
