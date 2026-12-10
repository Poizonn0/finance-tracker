def money(value):
    """1234.5 -> '1 234,50' (русский формат)."""
    return f"{value:,.2f}".replace(",", "\u00a0").replace(".", ",")
