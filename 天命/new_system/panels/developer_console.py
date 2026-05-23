import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

class DeveloperConsolePanel(ttk.Frame):
    def __init__(self, parent, core, status_callback):
        super().__init__(parent)
        self.core = core
        self.status_callback = status_callback
        self.create_widgets()

    def create_widgets(self):
        input_frame = ttk.Frame(self)
        input_frame.pack(fill=tk.X, pady=5)
        ttk.Label(input_frame, text="开发者命令:").pack(side=tk.LEFT, padx=5)
        self.console_entry = ttk.Entry(input_frame, width=50, font=("Consolas", 10))
        self.console_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(input_frame, text="执行", command=self.execute_command).pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="清除指令", command=self.clear_commands).pack(side=tk.LEFT, padx=5)

        self.console_output = scrolledtext.ScrolledText(self, height=15, wrap=tk.WORD, font=("Consolas", 9))
        self.console_output.pack(fill=tk.BOTH, expand=True, pady=5)
        self.console_entry.bind('<Return>', lambda e: self.execute_command())
        self.console_output.insert(tk.END, "开发者控制台已就绪\n\n")
        self.console_output.config(state=tk.DISABLED)
        self.console_history = []
        self.current_history_index = -1

    def execute_command(self):
        command = self.console_entry.get().strip()
        if not command:
            return
        self.console_history.append(command)
        self.current_history_index = len(self.console_history)
        result = self.core.process_cheat_command(command)
        self.console_output.config(state=tk.NORMAL)
        self.console_output.insert(tk.END, f"执行命令: {command}\n结果: {result}\n\n")
        self.console_output.config(state=tk.DISABLED)
        self.console_output.see(tk.END)
        self.console_entry.delete(0, tk.END)
        self.status_callback("student_list_changed")

    def clear_commands(self):
        self.core.process_cheat_command('/clear')
        self.console_output.config(state=tk.NORMAL)
        self.console_output.insert(tk.END, "所有指令效果已清除\n\n")
        self.console_output.config(state=tk.DISABLED)
        self.console_output.see(tk.END)
        self.status_callback("student_list_changed")