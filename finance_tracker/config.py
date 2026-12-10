from pathlib import Path

FILE_NAME = Path(__file__).resolve().parents[1] / "expenses.json"
FONT = "Segoe UI"
CURRENCY = "₸"

OUT_CATEGORIES = ["Еда", "Транспорт", "Жильё", "Покупки", "Здоровье", "Досуг"]
IN_CATEGORIES = ["Зарплата", "Подработка", "Подарок", "Другое"]
