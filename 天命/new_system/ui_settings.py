import tkinter as tk
from tkinter import ttk
from panels.student_manager import StudentManagerPanel
from panels.font_settings import FontSettingsPanel
from panels.developer_console import DeveloperConsolePanel
from panels.statistics import StatisticsPanel
from panels.archive_manager import ArchiveManagerPanel
from panels.auto_start import AutoStartPanel   # 新增导入

class SettingsTab:
    def __init__(self, parent, core, settings, status_callback):
        self.parent = parent
        self.core = core
        self.settings = settings
        self.status_callback = status_callback
        self.frame = ttk.Frame(parent)
        parent.add(self.frame, text="设置")
        self.create_widgets()

    def create_widgets(self):
        left_menu = ttk.Frame(self.frame, width=200, relief=tk.RIDGE, borderwidth=2)
        left_menu.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_menu.pack_propagate(False)
        left_menu.config(width=200)

        self.right_content = ttk.Frame(self.frame)
        self.right_content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        menu_items = [
            ("人员管理", self.show_student_manager),
            ("字体设置", self.show_font_settings),
            ("记忆存档", self.show_archive_manager),
            ("开机自启动", self.show_auto_start),      # 新增菜单项
            ("开发者命令", self.show_developer_console),
            ("统计信息", self.show_statistics)
        ]
        for text, command in menu_items:
            btn = ttk.Button(left_menu, text=text, command=command, width=18)
            btn.pack(pady=5, padx=10, fill=tk.X)

        self.show_student_manager()

    def show_student_manager(self):
        self._clear_right()
        panel = StudentManagerPanel(self.right_content, self.core, self.status_callback)
        panel.pack(fill=tk.BOTH, expand=True)

    def show_font_settings(self):
        self._clear_right()
        panel = FontSettingsPanel(self.right_content, self.settings, self.status_callback)
        panel.pack(fill=tk.BOTH, expand=True)

    def show_archive_manager(self):
        self._clear_right()
        panel = ArchiveManagerPanel(self.right_content, self.core, self.status_callback)
        panel.pack(fill=tk.BOTH, expand=True)

    def show_auto_start(self):                       # 新增方法
        self._clear_right()
        panel = AutoStartPanel(self.right_content, self.status_callback)
        panel.pack(fill=tk.BOTH, expand=True)

    def show_developer_console(self):
        self._clear_right()
        panel = DeveloperConsolePanel(self.right_content, self.core, self.status_callback)
        panel.pack(fill=tk.BOTH, expand=True)

    def show_statistics(self):
        self._clear_right()
        panel = StatisticsPanel(self.right_content, self.core)
        panel.pack(fill=tk.BOTH, expand=True)

    def _clear_right(self):
        for widget in self.right_content.winfo_children():
            widget.destroy()