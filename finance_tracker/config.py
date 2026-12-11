from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parents[1]

FILE_NAME = APP_DIR / "expenses.json"
FONT = "Segoe UI"
CURRENCY = "₸"

OUT_CATEGORIES = ["Еда", "Транспорт", "Жильё", "Покупки", "Здоровье", "Досуг"]
IN_CATEGORIES = ["Зарплата", "Подработка", "Подарок", "Другое"]
