"""Native Execution panel for the YEFL Workbench (experimental, thin GUI)."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QPlainTextEdit, QTableWidget, QTableWidgetItem, QHeaderView, QSpinBox,
    QComboBox, QCheckBox,
)

from ..core import Project


class _ExecWorker(QThread):
    finished = Signal(dict)
    progress = Signal(int)

    def __init__(self, project, session_id, n):
        super().__init__()
        self.project = project
        self.session_id = session_id
        self.n = n
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            sess_report = None
            for i in range(self.n):
                if self._cancel:
                    break
                r = self.project.native_step(self.session_id)
                if r.get("halted"):
                    break
                if i % 10 == 0:
                    self.progress.emit(i)
            sess_report = self.project.native_report(self.session_id)
            self.finished.emit({"ok": True, "report": sess_report})
        except Exception as e:
            self.finished.emit({"ok": False, "error": str(e)})


class NativeExecutionPanel(QWidget):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.session_id = None
        self.worker = None
        self.trace_offset = 0
        self.trace_page = 50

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
        self.run_bg_btn = QPushButton("Run BG 1000")
        self.run_bg_btn.clicked.connect(lambda: self._run_bg(1000))
        row2.addWidget(self.run_bg_btn)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self._cancel)
        row2.addWidget(self.cancel_btn)
        self.reset_btn = QPushButton("Reset")
        self.reset_btn.clicked.connect(self._reset)
        row2.addWidget(self.reset_btn)
        row2.addWidget(QLabel("Limit:"))
        self.limit_spin = QSpinBox()
        self.limit_spin.setRange(1, 100000)
        self.limit_spin.setValue(100)
        row2.addWidget(self.limit_spin)
        layout.addLayout(row2)

        # breakpoints
        bp_row = QHBoxLayout()
        bp_row.addWidget(QLabel("Breakpoint addr:"))
        self.bp_edit = QLineEdit("0x0000020C")
        bp_row.addWidget(self.bp_edit)
        self.bp_add_btn = QPushButton("Add BP")
        self.bp_add_btn.clicked.connect(self._add_bp)
        bp_row.addWidget(self.bp_add_btn)
        self.bp_remove_btn = QPushButton("Remove BP")
        self.bp_remove_btn.clicked.connect(self._remove_bp)
        bp_row.addWidget(self.bp_remove_btn)
        layout.addLayout(bp_row)
        self.bp_list = QPlainTextEdit()
        self.bp_list.setReadOnly(True)
        self.bp_list.setMaximumBlockCount(50)
        layout.addWidget(self.bp_list)

        self.status_label = QLabel("No session")
        layout.addWidget(self.status_label)

        self.regs_text = QPlainTextEdit()
        self.regs_text.setReadOnly(True)
        self.regs_text.setMaximumBlockCount(200)
        layout.addWidget(self.regs_text)

        # trace pagination/filter
        tr_row = QHBoxLayout()
        tr_row.addWidget(QLabel("Page size:"))
        self.page_spin = QSpinBox()
        self.page_spin.setRange(10, 500)
        self.page_spin.setValue(50)
        tr_row.addWidget(self.page_spin)
        self.prev_btn = QPushButton("Prev")
        self.prev_btn.clicked.connect(self._prev_page)
        tr_row.addWidget(self.prev_btn)
        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self._next_page)
        tr_row.addWidget(self.next_btn)
        tr_row.addWidget(QLabel("Filter PC:"))
        self.filter_pc = QLineEdit()
        tr_row.addWidget(self.filter_pc)
        tr_row.addWidget(QLabel("Filter mnemonic:"))
        self.filter_mn = QLineEdit()
        tr_row.addWidget(self.filter_mn)
        self.apply_filter_btn = QPushButton("Apply Filter")
        self.apply_filter_btn.clicked.connect(self._refresh_trace)
        tr_row.addWidget(self.apply_filter_btn)
        layout.addLayout(tr_row)

        self.trace_table = QTableWidget()
        self.trace_table.setColumnCount(4)
        self.trace_table.setHorizontalHeaderLabels(["Seq", "PC Before", "Mnemonic", "PC After"])
        self.trace_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        layout.addWidget(self.trace_table)

        self._set_enabled(False)

    def _set_enabled(self, on: bool):
        for b in (self.step_btn, self.run_btn, self.run_bg_btn, self.reset_btn,
                  self.bp_add_btn, self.bp_remove_btn, self.prev_btn, self.next_btn,
                  self.apply_filter_btn):
            b.setEnabled(on)

    def _create(self):
        try:
            sid = self.project.native_create_session(
                self.path_edit.text(), limit=self.limit_spin.value())
            self.session_id = sid
            self.status_label.setText(f"Session {sid} created")
            self.trace_offset = 0
            self._refresh_bp_list()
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

    def _run_bg(self, n):
        if not self.session_id or (self.worker and self.worker.isRunning()):
            return
        self.worker = _ExecWorker(self.project, self.session_id, n)
        self.worker.finished.connect(self._on_bg_finished)
        self.worker.start()

    def _cancel(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()

    def _on_bg_finished(self, res):
        if not res.get("ok"):
            self.status_label.setText(f"Error: {res.get('error')}")
        self._refresh()

    def _reset(self):
        if not self.session_id:
            return
        self.project.native_reset(self.session_id)
        self.trace_offset = 0
        self._refresh()

    def _add_bp(self):
        if not self.session_id:
            return
        try:
            addr = int(self.bp_edit.text(), 16)
            self.project.native_add_breakpoint(self.session_id, addr)
            self._refresh_bp_list()
        except Exception as e:
            self.status_label.setText(f"Error: {e}")

    def _remove_bp(self):
        if not self.session_id:
            return
        try:
            addr = int(self.bp_edit.text(), 16)
            self.project.native_remove_breakpoint(self.session_id, addr)
            self._refresh_bp_list()
        except Exception as e:
            self.status_label.setText(f"Error: {e}")

    def _refresh_bp_list(self):
        if not self.session_id:
            return
        # read breakpoints from session via report? not exposed; re-read from native session
        sess = self.project.native_get_session(self.session_id)
        self.bp_list.setPlainText("\n".join(f"0x{a:08X}" for a in sorted(sess.breakpoints)))

    def _refresh(self):
        if not self.session_id:
            return
        rep = self.project.native_report(self.session_id)
        self.status_label.setText(
            f"{self.session_id}: exec={rep['instructions_executed']} "
            f"stop={rep['stop_reason']}")
        st = self.project.native_state(self.session_id)
        lines = [f"PC: 0x{st['pc']:08X}  PSW: 0x{st['psw']:08X}"]
        for i, v in enumerate(st['regs']):
            lines.append(f"R{i:02d}: 0x{v:08X}")
        self.regs_text.setPlainText("\n".join(lines))
        self._refresh_trace()

    def _refresh_trace(self):
        if not self.session_id:
            return
        evs = self.project.native_trace(self.session_id, 0, 100000)
        # filter
        pc_filter = self.filter_pc.text().strip().lower()
        mn_filter = self.filter_mn.text().strip().lower()
        filtered = []
        for e in evs:
            if pc_filter and pc_filter not in e['pc_before'].lower():
                continue
            if mn_filter and mn_filter not in e['mnemonic'].lower():
                continue
            filtered.append(e)
        page = self.page_spin.value()
        start = self.trace_offset
        page_items = filtered[start:start + page]
        self.trace_table.setRowCount(len(page_items))
        for i, e in enumerate(page_items):
            self.trace_table.setItem(i, 0, QTableWidgetItem(str(e['seq'])))
            self.trace_table.setItem(i, 1, QTableWidgetItem(e['pc_before']))
            self.trace_table.setItem(i, 2, QTableWidgetItem(e['mnemonic']))
            self.trace_table.setItem(i, 3, QTableWidgetItem(e['pc_after']))

    def _prev_page(self):
        page = self.page_spin.value()
        self.trace_offset = max(0, self.trace_offset - page)
        self._refresh_trace()

    def _next_page(self):
        page = self.page_spin.value()
        self.trace_offset += page
        self._refresh_trace()