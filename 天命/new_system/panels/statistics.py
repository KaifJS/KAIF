import tkinter as tk
from tkinter import ttk, scrolledtext

class StatisticsPanel(ttk.Frame):
    def __init__(self, parent, core):
        super().__init__(parent)
        self.core = core
        self.create_widgets()

    def create_widgets(self):
        self.stats_text = scrolledtext.ScrolledText(self, height=20, wrap=tk.WORD, font=("Arial", 10))
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        self.refresh_stats()
        ttk.Button(self, text="刷新统计", command=self.refresh_stats).pack(pady=5)

    def refresh_stats(self):
        info = self.core.get_statistics_info()
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, info)
        self.stats_text.config(state=tk.DISABLED)