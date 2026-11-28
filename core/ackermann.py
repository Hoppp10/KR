"""Функция Аккермана — пример вычислимой, но НЕ примитивно рекурсивной функции.

Демонстрирует выход за класс ПРФ: растёт быстрее любой ПРФ.
"""

from __future__ import annotations

from .exceptions import MaxStepsExceededError
from .trace import TraceNode

def ackermann(m: int, n: int, trace: TraceNode | None = None, max_steps: int = 200_000) -> int:
    """A(0, n) = n+1; A(m+1, 0) = A(m, 1); A(m+1, n+1) = A(m, A(m+1, n))."""
    steps = 0

    def rec(m: int, n: int) -> int:
        nonlocal steps
        steps += 1
        if steps > max_steps:
            raise MaxStepsExceededError("ackermann: превышен лимит шагов")
        node = trace.add_child(TraceNode(label="A", args=(m, n))) if trace else None
        if m == 0:
            v = n + 1
            if node is not None:
                node.value = v
            return v
        if n == 0:
            v = rec(m - 1, 1)
            if node is not None:
                node.value = v
            return v
        inner = rec(m, n - 1)
        v = rec(m - 1, inner)
        if node is not None:
            node.value = v
        return v

    result = rec(m, n)
    if trace is not None:
        trace.value = result
    return result
