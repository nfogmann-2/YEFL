from __future__ import annotations

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class WorkbenchSmokeTests(unittest.TestCase):
    def test_import_main_window(self):
        from yefl.workbench.main_window import MainWindow, FunctionAnalysisPanel
        self.assertTrue(callable(MainWindow))

    def test_construct_main_window(self):
        from PySide6.QtWidgets import QApplication
        from yefl.core import Project
        from yefl.workbench.main_window import MainWindow
        app = QApplication.instance() or QApplication([])
        p = Project("data/yefl.db")
        w = MainWindow(p)
        self.assertIsNotNone(w)
        w.close()
        p.close()

    def test_core_api_on_real_db(self):
        from yefl.core import Project
        p = Project("data/yefl.db")
        fws = p.list_firmware()
        self.assertGreater(len(fws), 0)
        fns = p.list_functions(fws[0]["id"])
        self.assertGreater(len(fns), 0)
        p.close()


if __name__ == "__main__":
    unittest.main()
