"""Усечённое вычитание и предикаты (всё примитивно рекурсивно)."""

from __future__ import annotations

from typing import Callable

from .exceptions import MaxStepsExceededError
from .trace import TraceNode

def sub_safe(a: int, b: int) -> int:
    """Усечённое вычитание: a - b, но не меньше 0."""
    return max(0, a - b)

def is_zero(x: int) -> bool:
    return x == 0

def is_equal(a: int, b: int) -> bool:
    return a == b

def is_less(a: int, b: int) -> bool:
    """a < b через усечённое вычитание: sub_safe(b, a) > 0."""
    return sub_safe(b, a) > 0

def is_less_eq(a: int, b: int) -> bool:
    return sub_safe(a, b) == 0

def is_divisible(a: int, b: int) -> bool:
    """b делится на a (a > 0). Реализуем через ограниченный поиск."""
    if a == 0:
        return b == 0
    # ищем k <= b такое, что a*k == b
    for k in range(b + 1):
        if a * k == b:
            return True
    return False

def is_prime(n: int, trace: TraceNode | None = None) -> bool:
    """Простота через ограниченный поиск делителя."""
    if n < 2:
        return False
    node = trace.add_child(TraceNode(label="is_prime", args=(n,))) if trace else None
    for d in range(2, n):
        child = node.add_child(TraceNode(label="test-divisor", args=(d,))) if node else None
        if n % d == 0:
            if child is not None:
                child.value = True
            if node is not None:
                node.value = False
            return False
        if child is not None:
            child.value = False
    if node is not None:
        node.value = True
    return True

def count_primes_below(n: int, trace: TraceNode | None = None) -> int:
    """Количество простых чисел < n (ПРФ, ограниченный поиск)."""
    node = trace.add_child(TraceNode(label="count_primes_below", args=(n,))) if trace else None
    count = 0
    for k in range(n):
        if is_prime(k):
            count += 1
        if node is not None and k % max(1, n // 20 or 1) == 0:
            node.add_child(TraceNode(label="progress", args=(k, count)))
    if node is not None:
        node.value = count
    return count
