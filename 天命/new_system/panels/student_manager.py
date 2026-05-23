import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class StudentManagerPanel(ttk.Frame):
    def __init__(self, parent, core, status_callback):
        super().__init__(parent)
        self.core = core
        self.status_callback = status_callback
        self.create_widgets()
        self.refresh_cards()

    def create_widgets(self):
        title_label = ttk.Label(self, text="人员管理", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="增加成员", command=self.add_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="删除成员", command=self.delete_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="编辑成员", command=self.edit_student).pack(side=tk.LEFT, padx=5)

        canvas_frame = ttk.Frame(self)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.card_container = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.card_container, anchor="nw")

        def configure_canvas(event):
            self.canvas.itemconfig(1, width=event.width)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.bind("<Configure>", configure_canvas)
        self.card_container.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.card_frames = []
        self.selected_card = None
        self.selected_student = None

    def refresh_cards(self):
        for frame, _ in self.card_frames:
            frame.destroy()
        self.card_frames.clear()
        self.selected_card = None
        self.selected_student = None

        cols = 5
        for idx, student in enumerate(self.core.students):
            if '.' in student and '(' in student:
                display_name = student.split('.', 1)[1].strip('()')
            else:
                display_name = student
            row = idx // cols
            col = idx % cols
            card = tk.Frame(self.card_container, relief=tk.RIDGE, borderwidth=2, padx=10, pady=10, bg='#f0f0f0')
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)
            card.config(width=120, height=80)
            name_label = tk.Label(card, text=display_name, font=("Arial", 12), bg='#f0f0f0')
            name_label.pack(expand=True)
            card.bind("<Button-1>", lambda e, f=card, s=student: self.on_card_click(f, s))
            name_label.bind("<Button-1>", lambda e, f=card, s=student: self.on_card_click(f, s))
            self.card_frames.append((card, student))
        for i in range(cols):
            self.card_container.grid_columnconfigure(i, weight=1)
        rows = (len(self.core.students) + cols - 1) // cols
        for i in range(rows):
            self.card_container.grid_rowconfigure(i, weight=1)

    def on_card_click(self, card_frame, student):
        if self.selected_card:
            self.selected_card.config(bg='#f0f0f0')
            for child in self.selected_card.winfo_children():
                if isinstance(child, tk.Label):
                    child.config(bg='#f0f0f0')
        card_frame.config(bg='lightblue')
        for child in card_frame.winfo_children():
            if isinstance(child, tk.Label):
                child.config(bg='lightblue')
        self.selected_card = card_frame
        self.selected_student = student

    def add_student(self):
        new_name = simpledialog.askstring("增加成员", "请输入新成员的姓名：")
        if not new_name:
            return
        self.core.add_student(new_name)
        self.refresh_cards()
        self.status_callback("student_list_changed")

    def delete_student(self):
        if not self.selected_student:
            messagebox.showwarning("警告", "请先点击卡片选中要删除的成员")
            return
        if messagebox.askyesno("确认删除", f"确定要删除成员 {self.selected_student} 吗？"):
            self.core.delete_student(self.selected_student)
            self.refresh_cards()
            self.selected_student = None
            self.selected_card = None
            self.status_callback("student_list_changed")

    def edit_student(self):
        if not self.selected_student:
            messagebox.showwarning("警告", "请先点击卡片选中要编辑的成员")
            return
        if '.' in self.selected_student and '(' in self.selected_student:
            parts = self.selected_student.split('.', 1)
            stu_num = parts[0]
            old_name = parts[1].strip('()')
        else:
            stu_num = ""
            old_name = self.selected_student
        new_name = simpledialog.askstring("编辑成员", f"修改成员 {stu_num}.({old_name}) 的姓名：", initialvalue=old_name)
        if new_name and new_name != old_name:
            new_stu = self.core.edit_student(self.selected_student, new_name)
            self.refresh_cards()
            for frame, stu in self.card_frames:
                if stu == new_stu:
                    self.on_card_click(frame, stu)
                    break
            self.status_callback("student_list_changed")