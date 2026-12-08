"""Тесты Аккермана: выход за класс ПРФ."""

import pytest

from core import ackermann
from core.exceptions import MaxStepsExceededError


def test_ackermann_small():
    assert ackermann.ackermann(0, 0) == 1
    assert ackermann.ackermann(1, 1) == 3
    assert ackermann.ackermann(2, 3) == 9
    assert ackermann.ackermann(3, 3) == 61


def test_ackermann_limit():
    with pytest.raises(MaxStepsExceededError):
        ackermann.ackermann(5, 5, max_steps=1000)