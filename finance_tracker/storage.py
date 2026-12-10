import json
from pathlib import Path


class Storage:
    def __init__(self, path, report_error):
        self.report_error = report_error
        self.path = Path(path)
        if not self.path.exists():
            self.save([])

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict) or not isinstance(data.get("transactions"), list):
                raise ValueError("Неверная структура JSON")
            return data["transactions"]
        except (json.JSONDecodeError, ValueError) as error:
            backup = self.path.with_suffix(".broken.json")
            try:
                self.path.replace(backup)
            except OSError:
                pass
            self.report_error(
                "Ошибка файла",
                f"Не удалось прочитать {self.path.name}:\n{error}\n\n"
                f"Старый файл сохранён как {backup.name}, создан новый."
            )
            self.save([])
            return []

    def save(self, transactions):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"transactions": transactions}, file, ensure_ascii=False, indent=4)
