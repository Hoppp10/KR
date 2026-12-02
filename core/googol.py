"""Кодирование пар и списков (функции Гёделя).

Пара (a, b) кодируется как 2^a * (2b + 1) — биекция N×N -> N.
Список кодируется вложенными парами (конс-список).
"""

from __future__ import annotations

from typing import List

from .trace import TraceNode

def pair(a: int, b: int) -> int:
    """Кодирование пары: 2^a * (2b + 1)."""
    return (2 ** a) * (2 * b + 1)

def unpair(n: int) -> tuple[int, int]:
    """Декодирование пары."""
    a = 0
    while n % 2 == 0:
        a += 1
        n //= 2
    b = (n - 1) // 2
    return a, b

def encode_list(items: List[int]) -> int:
    """Кодирование списка в одно число (конс-список)."""
    acc = 0
    for x in reversed(items):
        acc = pair(x, acc)
    return acc

def decode_list(code: int) -> List[int]:
    """Декодирование списка."""
    out: List[int] = []
    while code != 0:
        a, b = unpair(code)
        out.append(a)
        code = b
    return out

def encode_list_traced(items: List[int], trace: TraceNode | None = None) -> int:
    node = trace.add_child(TraceNode(label="encode_list", args=(tuple(items),))) if trace else None
    acc = 0
    for x in reversed(items):
        child = node.add_child(TraceNode(label="pair", args=(x, acc))) if node else None
        acc = pair(x, acc)
        if child is not None:
            child.value = acc
    if node is not None:
        node.value = acc
    return acc

def decode_list_traced(code: int, trace: TraceNode | None = None) -> List[int]:
    node = trace.add_child(TraceNode(label="decode_list", args=(code,))) if trace else None
    out: List[int] = []
    cur = code
    while cur != 0:
        a, b = unpair(cur)
        child = node.add_child(TraceNode(label="unpair", args=(cur,))) if node else None
        if child is not None:
            child.value = (a, b)
        out.append(a)
        cur = b
    if node is not None:
        node.value = out
    return out
