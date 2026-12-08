from workspace_backend.services.calculation import calculate_total
import pytest

@pytest.mark.parametrize(
    ('price', 'quantity', 'expected'),
    [
        (300, 3, 900),
        (20, 4, 80)
    ]
)
def test_calculate_total(price: float, quantity: int, expected: int) -> None:
    assert calculate_total(price, quantity) == expected