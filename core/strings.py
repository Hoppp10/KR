"""Примитивная рекурсия над списками/строками.

Строка рассматривается как список кодов символов. Все операции — ПРФ
(длина, конкатенация, реверс, отображение).
"""

from __future__ import annotations

from typing import Callable, List

from .trace import TraceNode

def length(xs: List) -> int:
    n = 0
    for _ in xs:
        n += 1
    return n

def concat(xs: List, ys: List) -> List:
    return list(xs) + list(ys)

def reverse(xs: List) -> List:
    out = []
    for i in range(len(xs) - 1, -1, -1):
        out.append(xs[i])
    return out

def map_list(f: Callable[[int], int], xs: List[int], trace: TraceNode | None = None) -> List[int]:
    node = trace.add_child(TraceNode(label="map", args=(tuple(xs),))) if trace else None
    out = []
    for x in xs:
        child = node.add_child(TraceNode(label=getattr(f, "__name__", "f"), args=(x,))) if node else None
        v = f(x)
        if child is not None:
            child.value = v
        out.append(v)
    if node is not None:
        node.value = out
    return out

def fold(f: Callable[[int, int], int], init: int, xs: List[int], trace: TraceNode | None = None) -> int:
    node = trace.add_child(TraceNode(label="fold", args=(tuple(xs), init))) if trace else None
    acc = init
    for x in xs:
        child = node.add_child(TraceNode(label=getattr(f, "__name__", "f"), args=(acc, x))) if node else None
        acc = f(acc, x)
        if child is not None:
            child.value = acc
    if node is not None:
        node.value = acc
    return acc

def string_to_codes(s: str) -> List[int]:
    return [ord(c) for c in s]

def codes_to_string(codes: List[int]) -> str:
    return "".join(chr(c) for c in codes)
