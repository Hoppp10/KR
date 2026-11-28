# Практическое применение примитивно рекурсивных функций

Курсовой проект: библиотека примитивно рекурсивных функций (ПРФ) с интерактивной
пошаговой трассировкой, десктопным GUI (PySide6), веб-интерфейсом (FastAPI + HTML/JS),
журналом вычислений (SQLite) и тестами (pytest).

## Структура

```

primrec/
├── core/                  # ядро: ПРФ, примитивная рекурсия, минимизация, трассировка
│   ├── functions.py       # базовые функции и операторы
│   ├── trace.py           # пошаговая трассировка (дерево вызовов)
│   ├── googol.py          # кодирование пар/списков (функции Гёделя)
│   ├── strings.py         # примитивная рекурсия над списками/строками
│   ├── ackermann.py       # Аккерман (выход за класс ПРФ)
│   ├── predicates.py      # усечённое вычитание, предикаты
│   └── exceptions.py      # собственные исключения
├── storage/
│   └── journal.py         # SQLite-журнал вычислений
├── web/
│   ├── app.py             # FastAPI-приложение
│   ├── static/index.html  # веб-интерфейс с интерактивной трассировкой
│   └── static/app.js
├── gui/
│   └── main.py            # PySide6 GUI
├── tests/
│   ├── test_core.py
│   ├── test_predicates.py
│   ├── test_googol.py
│   ├── test_trace.py
│   ├── test_ackermann.py
│   └── test_journal.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── README.md

```

## Быстрый старт

### Локально

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# веб
uvicorn web.app:app --reload --port 8000
# открыть http://localhost:8000

# десктопный GUI
python -m gui.main
```

### Docker

```
docker compose up --build
# веб-интерфейс: http://localhost:8000
```

## Тесты

```
pytest -q
```

## Основные возможности

- Базовые ПРФ: `zero`, `successor`, `projection`.
- Операторы: суперпозиция, примитивная рекурсия, ограниченная минимизация.
- Арифметика: сложение, умножение, степень, усечённое вычитание.
- Предикаты: равенство, меньше, больше, делимость, простота.
- Факториал, Фибоначчи, НОД, биномиальные коэффициенты.
- Функции Гёделя: кодирование пар и списков.
- Примитивная рекурсия над строками/списками (длина, конкатенация, реверс).
- Аккерман: демонстрация выхода за класс ПРФ.
- Пошаговая трассировка каждого вычисления (дерево вызовов).
- SQLite-журнал всех вычислений (функция, аргументы, результат, время).
- Веб-интерфейс и PySide6 GUI с интерактивной трассировкой.

</BDS:create_file>

<BDS:create_file fileName="primrec/requirements.txt">

```text
fastapi==0.115.6
uvicorn[standard]==0.34.0
pydantic==2.10.4
PySide6==6.8.1
pytest==8.3.4
httpx==0.28.1

