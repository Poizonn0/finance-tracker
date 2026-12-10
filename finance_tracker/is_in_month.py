from datetime import datetime


def is_in_month(date_text, month):
    try:
        operation_date = datetime.strptime(date_text, "%Y-%m-%d")
    except ValueError:
        return False
    return (operation_date.year, operation_date.month) == (month.year, month.month)
