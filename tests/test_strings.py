"""Тесты примитивной рекурсии над списками/строками."""

from core import strings as S


def test_length():
    assert S.length([]) == 0
    assert S.length([1, 2, 3]) == 3


def test_concat_reverse():
    assert S.concat([1, 2], [3, 4]) == [1, 2, 3, 4]
    assert S.reverse([1, 2, 3]) == [3, 2, 1]


def test_fold_map():
    assert S.fold(lambda a, b: a + b, 0, [1, 2, 3, 4]) == 10
    assert S.map_list(lambda x: x * 2, [1, 2, 3]) == [2, 4, 6]


def test_string_roundtrip():
    s = "hello"
    codes = S.string_to_codes(s)
    assert S.codes_to_string(codes) == s