"""Тесты кодирования пар и списков (функции Гёделя)."""

from core import googol as G


def test_pair_roundtrip():
    for a in range(10):
        for b in range(10):
            assert G.unpair(G.pair(a, b)) == (a, b)


def test_list_roundtrip():
    for items in ([], [0], [1, 2, 3], [42, 7, 0, 9]):
        code = G.encode_list(items)
        assert G.decode_list(code) == items


def test_list_traced():
    code = G.encode_list_traced([1, 2, 3])
    assert G.decode_list_traced(code) == [1, 2, 3]