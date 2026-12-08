"""Тесты усечённого вычитания и предикатов."""

from core import predicates as P


def test_sub_safe():
    assert P.sub_safe(5, 3) == 2
    assert P.sub_safe(3, 5) == 0
    assert P.sub_safe(0, 0) == 0


def test_is_zero():
    assert P.is_zero(0)
    assert not P.is_zero(5)


def test_is_less():
    assert P.is_less(3, 5)
    assert not P.is_less(5, 3)
    assert not P.is_less(5, 5)


def test_is_prime():
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    for n in range(2, 31):
        assert P.is_prime(n) == (n in primes)


def test_count_primes_below():
    assert P.count_primes_below(10) == 4  # 2,3,5,7
    assert P.count_primes_below(2) == 0
    assert P.count_primes_below(30) == 10