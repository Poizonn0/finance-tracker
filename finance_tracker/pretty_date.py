from datetime import datetime


def pretty_date(iso_text):
    try:
        return datetime.strptime(iso_text, "%Y-%m-%d").strftime("%d.%m.%Y")
    except ValueError:
        return iso_text
