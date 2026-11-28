"""Десктопный GUI на PySide6 для библиотеки ПРФ с пошаговой трассировкой."""

import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSplitter, QTableWidget, QTableWidgetItem,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core import functions as F
from core.exceptions import MaxStepsExceededError, PrimRecError
from core.trace import TraceNode
from core.googol import encode_list_traced, decode_list_traced
from core import ackermann
from core import predicates as P
from storage.journal import Journal

FUNCTIONS = [
    ("zero", "Z(x) = 0"),
    ("successor", "S(x) = x+1"),
    ("add", "Сложение (ПР)"),
    ("mul", "Умножение"),
    ("pow", "Степень"),
    ("factorial", "Факториал"),
    ("fib", "Фибоначчи"),
    ("gcd", "НОД"),
    ("sub_safe", "Усечённое вычитание"),
    ("is_prime", "Простота"),
    ("count_primes_below", "π(n)"),
    ("encode_list", "Кодирование списка (Гёдель)"),
    ("decode_list", "Декодирование списка"),
    ("ackermann", "Аккерман (не ПРФ)"),
]

def dispatch(function: str, args: list, trace: TraceNode):
    if function == "zero": return F.zero(*args)
    if function == "successor": return F.successor(args[0])
    if function == "add": return F.build_add(trace=trace)(args[0], args[1])
    if function == "mul": return F.build_mul(trace=trace)(args[0], args[1])
    if function == "pow": return F.build_pow(trace=trace)(args[0], args[1])
    if function == "factorial": return F.build_factorial(trace=trace)(args[0])
    if function == "fib": return F.build_fib(trace=trace)(args[0])
    if function == "gcd": return F.build_gcd(trace=trace)(args[0], args[1])
    if function == "sub_safe": return P.sub_safe(args[0], args[1])
    if function == "is_prime": return P.is_prime(args[0], trace=trace)
    if function == "count_primes_below": return P.count_primes_below(args[0], trace=trace)
    if function == "encode_list": return encode_list_traced(args, trace=trace)
    if function == "decode_list": return decode_list_traced(args[0], trace=trace)
    if function == "ackermann": return ackermann.ackermann(args[0], args[1], trace=trace)
    raise ValueError(f"Неизвестная функция: {function}")

def parse_args(text: str) -> list:
    t = text.strip()
    if not t: return []
    out = []
    for part in t.split(","):
        p = part.strip()
        if p.lstrip("-").isdigit():
            out.append(int(p))
        else:
            import json
            out.append(json.loads(p))
    return out

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ПРФ — практическое применение")
        self.resize(1100, 720)
        self.journal = Journal("primrec_journal.db")
        self.flat_steps = []
        self.step_index = -1

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        # Верхняя панель ввода
        top = QHBoxLayout()
        self.fn_combo = QComboBox()
        for name, desc in FUNCTIONS:
            self.fn_combo.addItem(f"{name} — {desc}", name)
        self.args_edit = QLineEdit()
        self.args_edit.setPlaceholderText("аргументы через запятую, например: 5 или 2, 3")
        self.run_btn = QPushButton("Вычислить")
        self.run_btn.clicked.connect(self.on_run)
        top.addWidget(QLabel("Функция:"))
        top.addWidget(self.fn_combo, 2)
        top.addWidget(QLabel("Аргументы:"))
        top.addWidget(self.args_edit, 2)
        top.addWidget(self.run_btn)
        root.addLayout(top)

        # Результат
        self.result_label = QLabel("результат: —")
        self.result_label.setStyleSheet("font-family: monospace; padding: 6px; background: #f0f3ff; border-radius: 6px;")
        root.addWidget(self.result_label)

        # Сплиттер: трассировка + история
        splitter = QSplitter(Qt.Horizontal)

        # Трассировка
        trace_widget = QWidget()
        trace_layout = QVBoxLayout(trace_widget)
        step_row = QHBoxLayout()
        self.prev_btn = QPushButton("◀ Назад")
        self.next_btn = QPushButton("Вперёд ▶")
        self.prev_btn.clicked.connect(self.step_prev)
        self.next_btn.clicked.connect(self.step_next)
        self.step_label = QLabel("шаг 0 / 0")
        step_row.addWidget(self.prev_btn)
        step_row.addWidget(self.next_btn)
        step_row.addWidget(self.step_label)
        step_row.addStretch(1)
        trace_layout.addLayout(step_row)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["вызов", "результат", "примечание"])
        self.tree.setColumnWidth(0, 380)
        self.tree.setColumnWidth(1, 120)
        trace_layout.addWidget(self.tree)
        splitter.addWidget(trace_widget)

        # История
        hist_widget = QWidget()
        hist_layout = QVBoxLayout(hist_widget)
        hist_row = QHBoxLayout()
        self.refresh_btn = QPushButton("Обновить историю")
        self.refresh_btn.clicked.connect(self.load_history)
        hist_row.addWidget(self.refresh_btn)
        hist_row.addStretch(1)
        hist_layout.addLayout(hist_row)
        self.hist_table = QTableWidget(0, 5)
        self.hist_table.setHorizontalHeaderLabels(["id", "функция", "аргументы", "результат", "мс"])
        self.hist_table.cellDoubleClicked.connect(self.on_history_double_click)
        hist_layout.addWidget(self.hist_table)
        splitter.addWidget(hist_widget)
        splitter.setSizes([650, 450])
        root.addWidget(splitter, 1)

        self.load_history()

    def on_run(self):
        fn = self.fn_combo.currentData()
        try:
            args = parse_args(self.args_edit.text())
        except Exception as e:
            QMessageBox.warning(self, "Ошибка аргументов", str(e))
            return
        root_trace = TraceNode(label=fn, args=tuple(args))
        import time
        t0 = time.perf_counter()
        try:
            result = dispatch(fn, args, root_trace)
        except MaxStepsExceededError as e:
            QMessageBox.warning(self, "Лимит шагов", str(e))
            return
        except PrimRecError as e:
            QMessageBox.warning(self, "Ошибка ПРФ", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"{type(e).__name__}: {e}")
            return
        duration = (time.perf_counter() - t0) * 1000.0
        root_trace.value = result
        self.result_label.setText(f"результат: {result!r}  ·  {duration:.2f} мс")
        self.journal.log(fn, tuple(args), result, root_trace.to_dict(), duration)
        self.render_trace(root_trace.to_dict())
        self.load_history()

    def render_trace(self, trace: dict):
        self.tree.clear()
        self.flat_steps = []
        root_item = self._build_item(trace)
        self.tree.addTopLevelItem(root_item)
        root_item.setExpanded(True)
        self.step_index = -1
        self.update_step_label()

    def _build_item(self, node: dict) -> QTreeWidgetItem:
        args = ", ".join(repr(a) for a in node["args"])
        item = QTreeWidgetItem([
            f'{node["label"]}({args})',
            "" if node["value"] is None else repr(node["value"]),
            node.get("note", ""),
        ])
        self.flat_steps.append(item)
        for c in node["children"]:
            item.addChild(self._build_item(c))
        return item

    def step_prev(self):
        if self.step_index > 0:
            self.step_index -= 1
            self.update_step_label()

    def step_next(self):
        if self.step_index < len(self.flat_steps) - 1:
            self.step_index += 1
            self.update_step_label()

    def update_step_label(self):
        n = len(self.flat_steps)
        self.step_label.setText(f"шаг {self.step_index + 1} / {n}")
        self.prev_btn.setEnabled(self.step_index > 0)
        self.next_btn.setEnabled(self.step_index < n - 1)
        for it in self.flat_steps:
            it.setBackground(0, Qt.transparent)
            it.setBackground(1, Qt.transparent)
        if 0 <= self.step_index < n:
            cur = self.flat_steps[self.step_index]
            cur.setBackground(0, Qt.lightGray)
            cur.setBackground(1, Qt.lightGray)
            parent = cur.parent()
            while parent is not None:
                parent.setExpanded(True)
                parent = parent.parent()
            self.tree.scrollToItem(cur)

    def load_history(self):
        items = self.journal.history(50)
        self.hist_table.setRowCount(len(items))
        for row, it in enumerate(items):
            self.hist_table.setItem(row, 0, QTableWidgetItem(str(it["id"])))
            self.hist_table.setItem(row, 1, QTableWidgetItem(it["function_name"]))
            self.hist_table.setItem(row, 2, QTableWidgetItem(str(it["args"])))
            self.hist_table.setItem(row, 3, QTableWidgetItem(str(it["result"])))
            self.hist_table.setItem(row, 4, QTableWidgetItem(f'{it["duration_ms"]:.2f}'))

    def on_history_double_click(self, row: int, _col: int):
        id_item = self.hist_table.item(row, 0)
        if id_item is None: return
        cid = int(id_item.text())
        tr = self.journal.get_trace(cid)
        if tr is None:
            QMessageBox.information(self, "Трассировка", "Для этой записи трассировка отсутствует")
            return
        self.render_trace(tr)

def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
