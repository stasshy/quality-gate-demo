"""Price calculations for orders."""

from dataclasses import dataclass

VAT_RATE = 0.24


@dataclass(frozen=True)
class OrderLine:
    """One product line in an order.

    Attributes:
        sku: Product code.
        unit_price: Price of one unit, before VAT.
        quantity: Number of units.
    """

    sku: str
    unit_price: float
    quantity: int


def line_total(line: OrderLine) -> float:
    """Return the price of one order line before VAT.

    Args:
        line: The order line.

    Returns:
        Unit price multiplied by quantity.
    """
    return line.unit_price * line.quantity


def order_total(lines: list[OrderLine], vat_rate: float = VAT_RATE) -> float:
    """Return the total price of an order including VAT, rounded to cents.

    Args:
        lines: The order lines.
        vat_rate: VAT as a fraction, for example 0.24 for 24%.

    Returns:
        The order total including VAT.
    """
    net = sum(line_total(line) for line in lines)
    return round(net * (1 + vat_rate), 2)
