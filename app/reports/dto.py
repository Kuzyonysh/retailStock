from dataclasses import dataclass
from decimal import Decimal


@dataclass
class StockDTO:
    article: str
    name: str
    quantity: int
    minStock: int


@dataclass
class ProfitDTO:
    profit: Decimal
