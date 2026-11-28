"""Ядро: базовые примитивно рекурсивные функции и операторы."""

from __future__ import annotations

from typing import Any, Callable
from .exceptions import InvalidArityError, MaxStepsExceededError
from .trace import TraceNode

def zero(*_: Any) -> int:
    return 0

def zero_n(n: int) -> Callable[..., int]:
    def f(*args: Any) -> int:
        if len(args) != n:
            raise InvalidArityError(f"zero({n}) ожидает {n} аргументов")
        return 0
    f.__name__ = f"zero^{n}"
    return f

def successor(x: int) -> int:
    return x + 1

def projection(n: int, i: int) -> Callable[..., int]:
    def f(*args: Any) -> int:
        if len(args) != n:
            raise InvalidArityError(f"projection({n},{i}) ожидает {n} аргументов")
        if not (1 <= i <= n):
            raise InvalidArityError(f"projection: индекс {i} вне 1..{n}")
        return args[i - 1]
    f.__name__ = f"proj^{n}_{i}"
    return f

def compose(outer: Callable[..., Any], *inners: Callable[..., Any], trace: TraceNode | None = None) -> Callable[..., Any]:
    def h(*args: Any) -> Any:
        node = trace.add_child(TraceNode(label="compose", args=args)) if trace else None
        values = []
        for g in inners:
            sub = node.add_child(TraceNode(label=getattr(g, "__name__", "g"), args=args)) if node else None
            v = g(*args)
            if sub is not None:
                sub.value = v
            values.append(v)
        result = outer(*values)
        if node is not None:
            node.value = result
        return result
    h.__name__ = f"compose({getattr(outer, '__name__', 'f')})"
    return h

def primitive_recursion(base: Callable[..., Any], step: Callable[..., Any], trace: TraceNode | None = None) -> Callable[..., Any]:
    def f(*args: Any) -> Any:
        if len(args) < 1:
            raise InvalidArityError("primitive_recursion: нужен хотя бы один аргумент")
        *prefix, y = args
        if not isinstance(y, int) or y < 0:
            raise InvalidArityError("primitive_recursion: последний аргумент должен быть натуральным")

        node = trace.add_child(TraceNode(label=getattr(f, "__name__", "prf"), args=args)) if trace else None
        base_node = node.add_child(TraceNode(label="base", args=tuple(prefix), note="base")) if node else None
        acc = base(*prefix)
        if base_node is not None:
            base_node.value = acc

        for k in range(y):
            step_node = node.add_child(TraceNode(label="step", args=(*prefix, k, acc), note=f"y={k}->{k+1}")) if node else None
            acc = step(*prefix, k, acc)
            if step_node is not None:
                step_node.value = acc

        if node is not None:
            node.value = acc
        return acc
    f.__name__ = f"pr({getattr(base, '__name__', 'base')})"
    return f

def build_add(trace: TraceNode | None = None) -> Callable[[int, int], int]:
    def base(x: int) -> int: return x
    def step(x: int, _y: int, acc: int) -> int: return successor(acc)
    f = primitive_recursion(base, step, trace=trace)
    f.__name__ = "add"
    return f

def build_mul(trace: TraceNode | None = None) -> Callable[[int, int], int]:
    def base(_x: int) -> int: return 0
    def step(x: int, _y: int, acc: int) -> int: return build_add()(acc, x)
    f = primitive_recursion(base, step, trace=trace)
    f.__name__ = "mul"
    return f

def build_pow(trace: TraceNode | None = None) -> Callable[[int, int], int]:
    def base(_x: int) -> int: return 1
    def step(x: int, _y: int, acc: int) -> int: return build_mul()(acc, x)
    f = primitive_recursion(base, step, trace=trace)
    f.__name__ = "pow"
    return f

def build_factorial(trace: TraceNode | None = None) -> Callable[[int], int]:
    def f(n: int) -> int:
        node = trace.add_child(TraceNode(label="factorial", args=(n,))) if trace else None
        acc = 1
        if node is not None:
            base_node = node.add_child(TraceNode(label="base", args=(), note="fact(0)=1"))
            base_node.value = acc
        for k in range(n):
            step_node = node.add_child(TraceNode(label="step", args=(k, acc), note=f"{k}! -> {k+1}!")) if node else None
            acc = acc * (k + 1)
            if step_node is not None:
                step_node.value = acc
        if node is not None:
            node.value = acc
        return acc
    f.__name__ = "factorial"
    return f

def build_fib(trace: TraceNode | None = None) -> Callable[[int], int]:
    def f(n: int) -> int:
        node = trace.add_child(TraceNode(label="fib", args=(n,))) if trace else None
        if n == 0:
            if node is not None: node.value = 0
            return 0
        if n == 1:
            if node is not None: node.value = 1
            return 1
        a, b = 0, 1
        for k in range(1, n):
            c = a + b
            child = node.add_child(TraceNode(label="fib-step", args=(k,), note=f"F{k}+F{k+1}=F{k+2}")) if node else None
            if child is not None:
                child.value = c
            a, b = b, c
        if node is not None:
            node.value = b
        return b
    f.__name__ = "fib"
    return f

def build_gcd(trace: TraceNode | None = None) -> Callable[[int, int], int]:
    from .predicates import sub_safe
    def f(x: int, y: int) -> int:
        node = trace.add_child(TraceNode(label="gcd", args=(x, y))) if trace else None
        a, b = x, y
        steps = 0
        while b != 0:
            steps += 1
            if steps > 100_000:
                raise MaxStepsExceededError("gcd: превышен лимит шагов")
            child = node.add_child(TraceNode(label="gcd-step", args=(a, b))) if node else None
            if a >= b:
                a, b = b, a - b
            else:
                a, b = b, b - a
            if child is not None:
                child.value = (a, b)
        if node is not None:
            node.value = a
        return a
    f.__name__ = "gcd"
    return f