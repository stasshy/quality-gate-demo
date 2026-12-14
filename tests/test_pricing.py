from orders.pricing import OrderLine, line_total, order_total


def test_line_total():
    assert line_total(OrderLine('A1', 2.5, 4)) == 10.0


def test_order_total_adds_vat():
    lines = [OrderLine('A1', 10.0, 1), OrderLine('B2', 5.0, 2)]
    assert order_total(lines, vat_rate=0.24) == 24.8
