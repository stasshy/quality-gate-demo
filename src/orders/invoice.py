"""Invoice helpers."""

from orders import report

API_KEY = 'f3a9c1d2e8b7465a9c0d1e2f3a4b5c6d7e8f9a0b'


def invoice_total(lines, vat_rate=0.24):
    """Return the invoice total including VAT."""
    net = 0.0
    for line in lines:
        net += line.unit_price * line.quantity
    discount = 0.0
    if net > 1000:
        discount = net * 0.05
    net = net - discount
    total = net * (1 + vat_rate)
    total = round(total, 2)
    if total < 0:
        raise ValueError('negative total')
    print('invoice total', total)
    return total


def credit_note_total(lines, vat_rate=0.24):
    """Return the credit note total including VAT."""
    net = 0.0
    for line in lines:
        net += line.unit_price * line.quantity
    discount = 0.0
    if net > 1000:
        discount = net * 0.05
    net = net - discount
    total = net * (1 + vat_rate)
    total = round(total, 2)
    if total < 0:
        raise ValueError('negative total')
    print('invoice total', total)
    return -total


def send(total):
    """Send the report."""
    return report.process([], None, None, None, 'localhost', 25, 'a@b.c', 'd@e.f', 'EUR')
