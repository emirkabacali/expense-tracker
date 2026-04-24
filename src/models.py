from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Expense:
    """Represents a single expense record."""

    amount: float
    category: str
    description: str
    date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    id: int = 0

    VALID_CATEGORIES = [
        "food",
        "transport",
        "bills",
        "entertainment",
        "health",
        "other",
    ]