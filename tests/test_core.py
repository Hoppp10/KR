"""Модульные тесты ядра: базовые ПРФ, арифметика, факториал, Фибоначчи, НОД."""

import pytest

from core import functions as F
from core.exceptions import InvalidArityError


def test_zero_and_successor():
    assert F.zero(1, 2, 3) == 0
    assert F.successor(4) == 5
    assert F.zero_n(2)(7, 8) == 0


def test_projection():
    p = F.projection(3, 2)
    assert p(10, 20, 30) == 20
    with pytest.raises(InvalidArityError):
        p(1, 2)


def test_add():
    add = F.build_add()
    for a in range(6):
        for b in range(6):
            assert add(a, b) == a + b


def test_mul():
    mul = F.build_mul()
    for a in range(5):
        for b in range(5):
            assert mul(a, b) == a * b


def test_pow():
    pow_ = F.build_pow()
    assert pow_(2, 10) == 1024
    assert pow_(3, 4) == 81
    assert pow_(5, 0) == 1


def test_factorial():
    f = F.build_factorial()
    assert f(0) == 1
    assert f(1) == 1
    assert f(5) == 120
    assert f(10) == 3628800


def test_fib():
    f = F.build_fib()
    expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    for i, v in enumerate(expected):
        assert f(i) == v


def test_gcd():
    g = F.build_gcd()
    assert g(12, 18) == 6
    assert g(17, 5) == 1
    assert g(100, 75) == 25
    assert g(7, 0) == 7