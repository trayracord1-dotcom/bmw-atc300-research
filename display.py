"""Offline ATC300 split model for validated shaft torques in Nm."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def display(tin, mk_ist, *, valid):
    if valid is not True or tin is None or mk_ist is None:
        return None
    try:
        total = Decimal(str(tin))
        capacity = Decimal(str(mk_ist))
    except InvalidOperation:
        return None
    if not total.is_finite() or not capacity.is_finite() or total <= 0 or capacity < 0:
        return None
    percent = min(Decimal(50), 100 * capacity / total)
    front = int(percent.to_integral_value(rounding=ROUND_HALF_UP))
    return front, 100 - front


if __name__ == "__main__":
    for total, capacity, expected in (
        (253, 418, (50, 50)), (253, 126.5, (50, 50)),
        (253, 100, (40, 60)), (253, 95, (38, 62)),
        (200, 75, (38, 62)), (200, 0, (0, 100)),
        (0, 100, None), (100, -1, None), (100, None, None),
        (100, "bad", None), (100, float("nan"), None),
    ):
        result = display(total, capacity, valid=True)
        assert result == expected
        print(total, capacity, result)
    assert display(253, 418, valid=False) is None
