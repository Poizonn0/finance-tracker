from .is_in_month import is_in_month
from .is_in_period import is_in_period


class Transactions:
    def __init__(self, storage):
        self.storage = storage

    def load(self):
        return self.storage.load()

    def add(self, values):
        data = self.load()
        new_id = max((entry["id"] for entry in data), default=0) + 1
        data.append({"id": new_id, **values})
        self.storage.save(data)

    def edit(self, transaction_id, values):
        data = self.load()
        for entry in data:
            if entry["id"] == transaction_id:
                entry.update(values)
                self.storage.save(data)
                return True
        return False

    def delete(self, transaction_id):
        data = [entry for entry in self.load() if entry["id"] != transaction_id]
        self.storage.save(data)

    @staticmethod
    def totals(transactions):
        income = expense = 0.0
        count_in = count_out = 0
        for tr in transactions:
            amount = float(tr["amount"])
            if tr["type"] == "IN":
                income += amount
                count_in += 1
            else:
                expense += amount
                count_out += 1
        return income, expense, count_in, count_out

    @staticmethod
    def filter(transactions, mode, query, month=None, date_range=None):
        rows = sorted(transactions, key=lambda entry: (entry["date"], entry["id"]), reverse=True)
        return [
            entry for entry in rows
            if (mode == "ALL" or entry["type"] == mode)
            and (month is None or is_in_month(entry["date"], month))
            and (date_range is None or is_in_period(entry["date"], *date_range))
            and (not query or query in entry["category"].lower()
                 or query in entry.get("note", "").lower())
        ]
