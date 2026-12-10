from datetime import datetime
from math import isfinite


def validate_transaction(amount_text, transaction_type, category, transaction_date, note):
    raw = amount_text.replace(" ", "").replace("\u00a0", "").replace(",", ".")
    try:
        amount = float(raw)
        if not isfinite(amount) or amount <= 0:
            raise ValueError
    except ValueError:
        raise ValueError("Введите сумму больше нуля") from None

    category = category.strip()
    transaction_date = transaction_date.strip()
    if not category or not transaction_date:
        raise ValueError("Заполните категорию и дату")

    try:
        datetime.strptime(transaction_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД") from None

    return {
        "amount": amount,
        "type": transaction_type,
        "category": category,
        "date": transaction_date,
        "note": note.strip(),
    }
