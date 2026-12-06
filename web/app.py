"""Веб-интерфейс (FastAPI) для библиотеки ПРФ с трассировкой."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core import functions as F
from core.exceptions import MaxStepsExceededError, PrimRecError
from core.trace import TraceNode
from core.googol import encode_list_traced, decode_list_traced
from core import ackermann
from core import strings as S
from core import predicates as P
from storage.journal import Journal

app = FastAPI(title="Primitive Recursive Functions")
STATIC_DIR = Path(__file__).parent / "static"
journal = Journal("primrec_journal.db")

class CalcRequest(BaseModel):
    function: str
    args: list[Any]

class CalcResponse(BaseModel):
    function: str
    args: list[Any]
    result: Any
    trace: dict
    duration_ms: float
    journal_id: int

def _dispatch(function: str, args: list[Any], trace: TraceNode):
    """Централизованный диспетчер функций с трассировкой."""
    n = len(args)
    if function == "zero":
        return F.zero(*args)
    if function == "successor":
        return F.successor(args[0])
    if function == "add":
        return F.build_add(trace=trace)(args[0], args[1])
    if function == "mul":
        return F.build_mul(trace=trace)(args[0], args[1])
    if function == "pow":
        return F.build_pow(trace=trace)(args[0], args[1])
    if function == "factorial":
        return F.build_factorial(trace=trace)(args[0])
    if function == "fib":
        return F.build_fib(trace=trace)(args[0])
    if function == "gcd":
        return F.build_gcd(trace=trace)(args[0], args[1])
    if function == "sub_safe":
        return P.sub_safe(args[0], args[1])
    if function == "is_prime":
        return P.is_prime(args[0], trace=trace)
    if function == "count_primes_below":
        return P.count_primes_below(args[0], trace=trace)
    if function == "encode_list":
        return encode
