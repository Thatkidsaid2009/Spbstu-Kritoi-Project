import sys
from dotenv import load_dotenv

from modules.database import Database
from modules.file_manager import FileManager
from modules.service import LibraryService
from modules.menu_ui import MenuUI

def main():
    load_dotenv()

    try:
        db = Database()
        file_manager = FileManager()
        service = LibraryService(db=db, file_manager=file_manager)
        ui = MenuUI(service=service)
        ui.run()
    except RuntimeError as e:
        print(f"[Ошибка конфигурации/БД] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[Критическая ошибка] {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
