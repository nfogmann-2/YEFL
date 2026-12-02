"""YEFL Workbench main window — Function Analysis vertical slice."""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem, QPlainTextEdit,
    QLabel, QComboBox, QLineEdit, QPushButton, QTabWidget, QStatusBar, QHeaderView,
    QMessageBox,
)
from PySide6.QtCore import Qt

from ..core import Project
from ..paths import DB_PATH, PROJECT_ROOT
from .native_panel import NativeExecutionPanel


class FunctionAnalysisPanel(QWidget):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.current_fw = None
        self.current_addr = None

        layout = QVBoxLayout(self)

        # firmware selector
        fw_row = QHBoxLayout()
        fw_row.addWidget(QLabel("Firmware:"))
        self.fw_combo = QComboBox()
        self.fw_combo.currentIndexChanged.connect(self._on_fw_changed)
        fw_row.addWidget(self.fw_combo)
        fw_row.addWidget(QLabel("Search:"))
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("address or name")
        self.search_box.returnPressed.connect(self._on_search)
        fw_row.addWidget(self.search_box)
        layout.addLayout(fw_row)

        splitter = QSplitter(Qt.Horizontal)

        # function list
        self.func_list = QListWidget()
        self.func_list.currentItemChanged.connect(self._on_func_selected)
        splitter.addWidget(self.func_list)

        # right side: tabs
        self.tabs = QTabWidget()
        self.disasm_table = QTableWidget()
        self.disasm_table.setColumnCount(4)
        self.disasm_table.setHorizontalHeaderLabels(["Address", "Len", "Mnemonic", "Operands"])
        self.disasm_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.tabs.addTab(self.disasm_table, "Disassembly")

        self.props_text = QPlainTextEdit()
        self.props_text.setReadOnly(True)
        self.tabs.addTab(self.props_text, "Properties")

        self.refs_text = QPlainTextEdit()
        self.refs_text.setReadOnly(True)
        self.tabs.addTab(self.refs_text, "Callers/Callees/Refs")

        splitter.addWidget(self.tabs)
        splitter.setSizes([260, 740])
        layout.addWidget(splitter)

        self._load_firmware_list()

    def _load_firmware_list(self):
        self.fw_combo.clear()
        for fw in self.project.list_firmware():
            self.fw_combo.addItem(f"{fw['id']} ({fw['size']} B)", fw["id"])

    def _on_fw_changed(self):
        idx = self.fw_combo.currentIndex()
        if idx < 0:
            return
        self.current_fw = self.fw_combo.currentData()
        self._populate_functions()

    def _populate_functions(self, query: str = ""):
        self.func_list.clear()
        if query:
            fns = self.project.search_functions(self.current_fw, query)
        else:
            fns = self.project.list_functions(self.current_fw)
        for f in fns:
            item = QListWidgetItem(f"{f['entry']}  {f['name']}  ({f['body_size']} B)")
            item.setData(Qt.UserRole, f["entry"])
            self.func_list.addItem(item)

    def _on_search(self):
        self._populate_functions(self.search_box.text())

    def _on_func_selected(self, current, previous):
        if current is None:
            return
        addr = current.data(Qt.UserRole)
        self.current_addr = addr
        self._load_function(addr)

    def _load_function(self, addr):
        f = self.project.get_function(self.current_fw, addr)
        if not f:
            return
        rows = self.project.get_disassembly(self.current_fw, addr)
        self.disasm_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.disasm_table.setItem(i, 0, QTableWidgetItem(r["address"]))
            self.disasm_table.setItem(i, 1, QTableWidgetItem(str(r["length"])))
            self.disasm_table.setItem(i, 2, QTableWidgetItem(r["mnemonic"]))
            self.disasm_table.setItem(i, 3, QTableWidgetItem(r["text"]))
        # properties
        props = [
            f"entry: {f['entry']}",
            f"name: {f['name']}",
            f"body_size: {f['body_size']}",
            f"incoming_refs: {f['incoming_refs']}",
            f"confidence: {f['confidence']}",
        ]
        callers = self.project.get_callers(self.current_fw, addr)
        callees = self.project.get_callees(self.current_fw, addr)
        refs = self.project.get_memory_refs(self.current_fw, addr)
        props.append(f"callers ({len(callers)}): {', '.join(callers[:10])}")
        props.append(f"callees ({len(callees)}): {', '.join(callees[:10])}")
        props.append(f"memory_refs ({len(refs)}): {len(refs)}")
        self.props_text.setPlainText("\n".join(props))

        ref_lines = []
        ref_lines.append("=== CALLERS ===")
        ref_lines.extend(callers if callers else ["(none)"])
        ref_lines.append("")
        ref_lines.append("=== CALLEES ===")
        ref_lines.extend(callees if callees else ["(none)"])
        ref_lines.append("")
        ref_lines.append("=== MEMORY REFS ===")
        ref_lines.extend(refs if refs else ["(none)"])
        self.refs_text.setPlainText("\n".join(ref_lines))


class MainWindow(QMainWindow):
    def __init__(self, project: Project):
        super().__init__()
        self.project = project
        self.setWindowTitle("YEFL Workbench — Function Analysis")
        self.resize(1100, 700)
        tabs = QTabWidget()
        tabs.addTab(FunctionAnalysisPanel(project), "Function Analysis")
        tabs.addTab(NativeExecutionPanel(project), "Native Execution (experimental)")
        self.setCentralWidget(tabs)
        sb = QStatusBar()
        self.setStatusBar(sb)
        sb.showMessage(f"Project: {project.db_path} | YEFL Workbench MVP")


def main(argv=None):
    app = QApplication(sys.argv)
    db_path = DB_PATH
    if argv and len(argv) > 1:
        db_path = argv[1]
    project = Project(db_path)
    win = MainWindow(project)
    win.show()
    rc = app.exec()
    project.close()
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
