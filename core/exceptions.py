"""Собственные исключения проекта."""

class PrimRecError(Exception):
    """Базовое исключение для всех ошибок библиотеки ПРФ."""

class NotPrimitiveRecursiveError(PrimRecError):
    """Функция выходит за класс примитивно рекурсивных (например, Аккерман)."""

class MaxStepsExceededError(PrimRecError):
    """Превышен лимит шагов вычисления (защита от зависания)."""

class UndefinedMinimizationError(PrimRecError):
    """Оператор минимизации не нашёл решения за отведённый лимит."""

class InvalidArityError(PrimRecError):
    """Неверная арность функции."""
