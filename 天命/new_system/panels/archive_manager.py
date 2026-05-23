import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess

class ArchiveManagerPanel(ttk.Frame):
    def __init__(self, parent, core, status_callback):
        super().__init__(parent)
        self.core = core
        self.status_callback = status_callback
        self.create_widgets()
        self.refresh_archive_list()

    def create_widgets(self):
        title = ttk.Label(self, text="记忆存档管理", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="刷新列表", command=self.refresh_archive_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="打开存档文件夹", command=self.open_archive_folder).pack(side=tk.LEFT, padx=5)
        # 已移除开机自启动按钮

        info = ttk.Label(self, text="每次生成随机排列时会自动保存存档。点击下方列表中的存档可加载。",
                         foreground="gray", font=("Arial", 9))
        info.pack(pady=5)

        list_frame = ttk.LabelFrame(self, text="历史存档列表", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)

        columns = ("时间", "学生总数", "剩余人数", "文件名")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        self.tree.heading("时间", text="存档时间")
        self.tree.heading("学生总数", text="学生总数")
        self.tree.heading("剩余人数", text="剩余人数")
        self.tree.heading("文件名", text="文件名")
        self.tree.column("时间", width=150)
        self.tree.column("学生总数", width=80, anchor=tk.CENTER)
        self.tree.column("剩余人数", width=80, anchor=tk.CENTER)
        self.tree.column("文件名", width=200)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        load_btn = ttk.Button(self, text="加载选中的存档", command=self.load_selected_archive)
        load_btn.pack(pady=10)
        self.tree.bind("<Double-1>", lambda e: self.load_selected_archive())

    def refresh_archive_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        archives = self.core.list_archives()
        for filepath in archives:
            info = self.core.get_archive_info(filepath)
            if info:
                filename = os.path.basename(filepath)
                time_str = info["timestamp"]
                if len(time_str) == 15:
                    time_str = f"{time_str[:4]}-{time_str[4:6]}-{time_str[6:8]} {time_str[9:11]}:{time_str[11:13]}:{time_str[13:15]}"
                self.tree.insert("", tk.END, values=(
                    time_str,
                    info["student_count"],
                    info["remaining"],
                    filename
                ), tags=(filepath,))
        if not archives:
            self.tree.insert("", tk.END, values=("暂无存档", "", "", ""))

    def load_selected_archive(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先点击选中一个存档")
            return
        item = selection[0]
        filepath = self.tree.item(item, "tags")[0] if self.tree.item(item, "tags") else None
        if not filepath or not os.path.exists(filepath):
            messagebox.showerror("错误", "存档文件不存在")
            self.refresh_archive_list()
            return
        try:
            self.core.load_archive(filepath)
            messagebox.showinfo("成功", f"已加载存档：{os.path.basename(filepath)}\n当前随机排列顺序已恢复。")
            self.status_callback("student_list_changed")
        except Exception as e:
            messagebox.showerror("错误", f"加载存档失败：{str(e)}")

    def open_archive_folder(self):
        folder = self.core.archive_dir
        if not os.path.exists(folder):
            os.makedirs(folder)
        if os.name == 'nt':
            os.startfile(folder)
        else:
            subprocess.call(["open", folder])