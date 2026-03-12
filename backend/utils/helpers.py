"""
Utility helpers for LegalEase backend.
"""

import re
from datetime import datetime


def format_inr(amount: float) -> str:
    """Format a number in Indian Rupee format (e.g., 1,00,000)."""
    amount_str = f"{int(amount):,}"
    # Convert to Indian numbering: 10,00,000 style
    parts = amount_str.split(",")
    if len(parts) <= 1:
        return f"₹{amount_str}"
    # Re-group: last 3, then groups of 2
    result = parts[-1]
    carry = list(reversed(parts[:-1]))
    for i, part in enumerate(carry):
        result = part + "," + result
    return f"₹{result}"


def validate_date_format(date_str: str) -> bool:
    """Validate DD/MM/YYYY date format."""
    try:
        datetime.strptime(date_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def sanitize_filename(name: str) -> str:
    """Remove/replace characters unsafe for filenames."""
    safe = re.sub(r"[^\w\s\-]", "_", name)
    return safe.strip()[:100]
