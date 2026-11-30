"""Пошаговая трассировка вычислений: дерево вызовов и шаги."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, List

@dataclass
class TraceNode:
    label: str
    args: tuple[Any, ...]
    value: Any = None
    children: List["TraceNode"] = field(default_factory=list)
    depth: int = 0
    note: str = ""

    def add_child(self, child: "TraceNode") -> "TraceNode":
        child.depth = self.depth + 1
        self.children.append(child)
        return child

    def to_dict(self) -> dict:
        return {
            "label": self.label,
            "args": list(self.args),
            "value": self.value,
            "depth": self.depth,
            "note": self.note,
            "children": [c.to_dict() for c in self.children],
        }

class Tracer:
    def __init__(self, root_label: str, args: tuple[Any, ...]):
        self.root = TraceNode(label=root_label, args=args)

    def __enter__(self) -> TraceNode:
        return self.root

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False