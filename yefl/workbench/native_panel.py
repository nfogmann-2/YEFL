"""Native Execution panel for the YEFL Workbench (experimental, thin GUI)."""
from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QPlainTextEdit, QTableWidget, QTableWidgetItem, QHeaderView, QSpinBox,
)
from PySide6.QtCore import Qt

from ..core import Project


class NativeExecutionPanel(QWidget):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.session_id = None

        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addWidget(QLabel("Firmware path:"))
        self.path_edit = QLineEdit(r"C:\Users\NFogmann\Documents\DUMPS\VX1100.MPC")
        row.addWidget(self.path_edit)
        self.create_btn = QPushButton("Create Session")
        self.create_btn.clicked.connect(self._create)
        row.addWidget(self.create_btn)
        layout.addLayout(row)

        row2 = QHBoxLayout()
        self.step_btn = QPushButton("Step")
        self.step_btn.clicked.connect(self._step)
        row2.addWidget(self.step_btn)
        self.run_btn = QPushButton("Run 50")
        self.run_btn.clicked.connect(lambda: self._run(50))
        row2.addWidget(self.run_btn)
        self.reset_btn = QPushButton("Reset")
        self.reset_btn.clicked.connect(self._reset)
        row2.addWidget(self.reset_btn)
        row2.addWidget(QLabel("Limit:"))
        self.limit_spin = QSpinBox()
        self.limit_spin.setRange(1, 100000)
        self.limit_spin.setValue(100)
        row2.addWidget(self.limit_spin)
        layout.addLayout(row2)

        self.status_label = QLabel("No session")
        layout.addWidget(self.status_label)

        self.regs_text = QPlainTextEdit()
        self.regs_text.setReadOnly(True)
        self.regs_text.setMaximumBlockCount(200)
        layout.addWidget(self.regs_text)

        self.trace_table = QTableWidget()
        self.trace_table.setColumnCount(4)
        self.trace_table.setHorizontalHeaderLabels(["Seq", "PC Before", "Mnemonic", "PC After"])
        self.trace_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        layout.addWidget(self.trace_table)

        self._set_enabled(False)

    def _set_enabled(self, on: bool):
        for b in (self.step_btn, self.run_btn, self.reset_btn):
            b.setEnabled(on)

    def _create(self):
        try:
            sid = self.project.native_create_session(
                self.path_edit.text(), limit=self.limit_spin.value())
            self.session_id = sid
            self.status_label.setText(f"Session {sid} created")
            self._refresh()
            self._set_enabled(True)
        except Exception as e:
            self.status_label.setText(f"Error: {e}")

    def _step(self):
        if not self.session_id:
            return
        try:
            self.project.native_step(self.session_id)
            self._refresh()
        except Exception as e:
            self.status_label.setText(f"Error: {e}")

    def _run(self, n):
        if not self.session_id:
            return
        try:
            self.project.native_run_for(self.session_id, n)
            self._refresh()
        except Exception as e:
            self.status_label.setText(f"Error: {e}")

    def _reset(self):
        if not self.session_id:
            return
        self.project.native_reset(self.session_id)
        self._refresh()

    def _refresh(self):
        if not self.session_id:
            return
        sess_report = self.project.native_report(self.session_id)
        self.status_label.setText(
            f"{self.session_id}: exec={sess_report['instructions_executed']} "
            f"stop={sess_report['stop_reason']}")
        st = self.project.native_state(self.session_id)
        lines = [f"PC: 0x{st['pc']:08X}  PSW: 0x{st['psw']:08X}"]
        for i, v in enumerate(st['regs']):
            lines.append(f"R{i:02d}: 0x{v:08X}")
        self.regs_text.setPlainText("\n".join(lines))
        evs = self.project.native_trace(self.session_id, 0, 200)
        self.trace_table.setRowCount(len(evs))
        for i, e in enumerate(evs):
            self.trace_table.setItem(i, 0, QTableWidgetItem(str(e['seq'])))
            self.trace_table.setItem(i, 1, QTableWidgetItem(e['pc_before']))
            self.trace_table.setItem(i, 2, QTableWidgetItem(e['mnemonic']))
            self.trace_table.setItem(i, 3, QTableWidgetItem(e['pc_after']))