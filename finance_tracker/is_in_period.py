from datetime import datetime


def is_in_period(date_text, start, end):
    try:
        operation_date = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        return False
    return start <= operation_date <= end
