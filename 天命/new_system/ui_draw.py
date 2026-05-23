import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import os
from core import DrawCore
from music import MusicPlayer

class DrawTab:
    def __init__(self, parent, core: DrawCore, music: MusicPlayer, settings: dict, status_callback):
        self.parent = parent
        self.core = core
        self.music = music
        self.settings = settings
        self.status_callback = status_callback
        self.frame = ttk.Frame(parent)
        parent.add(self.frame, text="随机抽号")
        self.create_widgets()

    def create_widgets(self):
        self.left_frame = ttk.Frame(self.frame)
        self.right_frame = ttk.Frame(self.frame)
        self.update_layout()

    def update_layout(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        control_on_right = self.settings.get('control_on_right', False)
        if control_on_right:
            self.right_control = ttk.Frame(self.frame)
            self.left_display = ttk.Frame(self.frame)
            self.right_control.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
            self.left_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
            self.create_control_panel(self.right_control)
            self.create_display_panel(self.left_display)
        else:
            self.left_control = ttk.Frame(self.frame)
            self.right_display = ttk.Frame(self.frame)
            self.left_control.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
            self.right_display.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
            self.create_control_panel(self.left_control)
            self.create_display_panel(self.right_display)

    def create_control_panel(self, parent):
        control_frame = ttk.LabelFrame(parent, text="控制面板", padding="15")
        control_frame.pack(fill=tk.BOTH, expand=True)

        # 音乐控制
        music_frame = ttk.Frame(control_frame)
        music_frame.pack(fill=tk.X, pady=5)
        self.music_var = tk.BooleanVar(value=self.music.enabled)
        music_check = ttk.Checkbutton(music_frame, text="背景音乐", variable=self.music_var, command=self.toggle_music)
        music_check.pack(side=tk.LEFT, padx=5)
        self.music_play_btn = ttk.Button(music_frame, text="播放", command=self.play_music, state='normal' if self.music.enabled else 'disabled')
        self.music_play_btn.pack(side=tk.LEFT, padx=2)
        self.music_pause_btn = ttk.Button(music_frame, text="暂停", command=self.pause_music, state='normal' if self.music.enabled else 'disabled')
        self.music_pause_btn.pack(side=tk.LEFT, padx=2)
        self.music_stop_btn = ttk.Button(music_frame, text="停止", command=self.stop_music, state='normal' if self.music.enabled else 'disabled')
        self.music_stop_btn.pack(side=tk.LEFT, padx=2)

        # 输入方式
        input_method_frame = ttk.LabelFrame(control_frame, text="输入方式", padding="10")
        input_method_frame.pack(fill=tk.X, pady=5)
        self.input_method = tk.StringVar(value="range")
        ttk.Radiobutton(input_method_frame, text="学号范围", variable=self.input_method, value="range", command=self.toggle_input_method).pack(anchor=tk.W)
        ttk.Radiobutton(input_method_frame, text="名单输入", variable=self.input_method, value="list", command=self.toggle_input_method).pack(anchor=tk.W)

        self.range_frame = ttk.Frame(input_method_frame)
        self.range_frame.pack(fill=tk.X, pady=5)
        ttk.Label(self.range_frame, text="从").grid(row=0, column=0, padx=2)
        self.start_num = ttk.Entry(self.range_frame, width=8)
        self.start_num.grid(row=0, column=1, padx=2)
        self.start_num.insert(0, "1")
        ttk.Label(self.range_frame, text="到").grid(row=0, column=2, padx=2)
        self.end_num = ttk.Entry(self.range_frame, width=8)
        self.end_num.grid(row=0, column=3, padx=2)
        self.end_num.insert(0, "55")
        ttk.Button(self.range_frame, text="确认范围", command=self.confirm_number_range).grid(row=0, column=4, padx=5)

        self.list_frame = ttk.LabelFrame(input_method_frame, text="名单输入")
        self.list_frame.pack(fill=tk.X, pady=5)
        list_help = ttk.Label(self.list_frame, text="格式: 1.张三 2.李四 3.王五...", font=("", 8), foreground="gray")
        list_help.pack(anchor=tk.W)
        self.name_input = scrolledtext.ScrolledText(self.list_frame, height=4, width=30)
        self.name_input.pack(fill=tk.X, pady=2)
        file_import_frame = ttk.Frame(self.list_frame)
        file_import_frame.pack(fill=tk.X, pady=2)
        ttk.Button(file_import_frame, text="从文件导入", command=self.import_names_from_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.list_frame, text="确认名单", command=self.confirm_name_list).pack(pady=2)
        self.list_frame.pack_forget()

        # 抽取设置
        draw_settings_frame = ttk.LabelFrame(control_frame, text="抽取设置", padding="10")
        draw_settings_frame.pack(fill=tk.X, pady=5)
        ttk.Label(draw_settings_frame, text="每轮抽取人数:").pack(anchor=tk.W)
        self.draw_count_var = tk.StringVar(value="5")
        draw_count_frame = ttk.Frame(draw_settings_frame)
        draw_count_frame.pack(fill=tk.X, pady=2)
        quick_select_frame = ttk.Frame(draw_count_frame)
        quick_select_frame.pack(fill=tk.X, pady=2)
        ttk.Label(quick_select_frame, text="快速选择:").pack(side=tk.LEFT)
        for i in range(1, 11):
            ttk.Button(quick_select_frame, text=str(i), width=2, command=lambda num=i: self.draw_count_var.set(str(num))).pack(side=tk.LEFT, padx=1)
        custom_frame = ttk.Frame(draw_count_frame)
        custom_frame.pack(fill=tk.X, pady=2)
        ttk.Label(custom_frame, text="自定义:").pack(side=tk.LEFT)
        self.draw_count_entry = ttk.Entry(custom_frame, width=8, textvariable=self.draw_count_var)
        self.draw_count_entry.pack(side=tk.LEFT, padx=5)

        # 按钮区域（包含手动存档）
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame, text="开始抽取", command=self.start_random_draw).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="重置记录", command=self.reset_draw_history).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="手动存档", command=self.manual_save_archive).pack(fill=tk.X, pady=2)  # 新增手动存档按钮

        status_frame = ttk.LabelFrame(control_frame, text="状态信息", padding="10")
        status_frame.pack(fill=tk.X, pady=5)
        self.status_label = ttk.Label(status_frame, text="就绪")
        self.status_label.pack(anchor=tk.W)

    def create_display_panel(self, parent):
        display_frame = ttk.Frame(parent)
        display_frame.pack(fill=tk.BOTH, expand=True)
        result_frame = ttk.LabelFrame(display_frame, text="抽取结果", padding="15")
        result_frame.pack(fill=tk.BOTH, expand=True)
        self.result_display = tk.Text(result_frame, height=15, wrap=tk.WORD, bg='#f8f9fa', relief='flat')
        self.result_display.pack(fill=tk.BOTH, expand=True)
        self.result_display.tag_configure("center", justify='center', spacing3=20)
        control_frame = ttk.Frame(display_frame)
        control_frame.pack(fill=tk.X, pady=5)
        ttk.Button(control_frame, text="清空结果", command=self.clear_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="导出结果", command=self.export_results).pack(side=tk.LEFT, padx=5)
        self.update_result_font()

    # ---------- 音乐方法 ----------
    def toggle_music(self):
        self.music.enabled = self.music_var.get()
        self.settings['music_enabled'] = self.music.enabled
        if self.music.enabled:
            self.music_play_btn.config(state='normal')
            self.music_pause_btn.config(state='normal')
            self.music_stop_btn.config(state='normal')
            if self.music.file and os.path.exists(self.music.file):
                self.music.play()
        else:
            self.music_play_btn.config(state='disabled')
            self.music_pause_btn.config(state='disabled')
            self.music_stop_btn.config(state='disabled')
            self.music.stop()
        self.status_callback("settings_changed", save=True)

    def play_music(self):
        self.music.play()
        self.status_label.config(text="背景音乐已开始播放")

    def pause_music(self):
        self.music.pause()
        self.status_label.config(text="背景音乐已暂停")

    def stop_music(self):
        self.music.stop()
        self.status_label.config(text="背景音乐已停止")

    # ---------- 输入方式 ----------
    def toggle_input_method(self):
        if self.input_method.get() == "range":
            self.range_frame.pack(fill=tk.X, pady=5)
            self.list_frame.pack_forget()
        else:
            self.range_frame.pack_forget()
            self.list_frame.pack(fill=tk.X, pady=5)

    def confirm_number_range(self):
        try:
            start = int(self.start_num.get())
            end = int(self.end_num.get())
            if start <= 0 or end <= 0 or start > end:
                messagebox.showerror("错误", "请输入有效的学号范围")
                return
            self.core.set_students_by_range(start, end)
            self.status_label.config(text=f"已设置学号范围: {start}-{end} (共{len(self.core.students)}人)")
            self.status_callback("student_list_changed")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def confirm_name_list(self):
        text = self.name_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showerror("错误", "请输入名单内容")
            return
        lines = text.split('\n')
        raw_list = []
        for line in lines:
            items = line.split()
            raw_list.extend(items)
        self.core.set_students_by_list(raw_list)
        if self.core.students:
            self.status_label.config(text=f"已导入名单: 共{len(self.core.students)}人")
            self.status_callback("student_list_changed")
        else:
            messagebox.showerror("错误", "未能解析名单内容")

    def import_names_from_file(self):
        filetypes = [('文本文件', '*.txt'), ('所有文件', '*.*')]
        filename = filedialog.askopenfilename(title="选择名单文件", initialdir=os.getcwd(), filetypes=filetypes)
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.name_input.delete(1.0, tk.END)
                self.name_input.insert(1.0, content)
                messagebox.showinfo("成功", f"已从文件导入 {len(content.splitlines())} 行内容")
            except Exception as e:
                messagebox.showerror("错误", f"导入文件失败: {str(e)}")

    # ---------- 抽取核心 ----------
    def start_random_draw(self):
        if not self.core.students:
            messagebox.showerror("错误", "请先设置学生名单或学号范围")
            return
        try:
            draw_count = int(self.draw_count_var.get())
            if draw_count <= 0:
                messagebox.showerror("错误", "抽取人数必须大于0")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的抽取人数")
            return

        selected = self.core.draw(draw_count, parent_window=self.frame.winfo_toplevel())
        if not selected:
            return

        self.display_draw_results(selected)
        remaining = len(self.core.random_permutation) - self.core.current_permutation_index
        self.status_label.config(text=f"已抽取: {self.core.total_draws_count} 次 (本次: {len(selected)}人, 剩余: {remaining}人)")

    def display_draw_results(self, results):
        self.result_display.delete(1.0, tk.END)
        if not results:
            self.result_display.insert(tk.END, "\n\n没有抽取到学生\n\n", "center")
            return
        if len(results) == 1:
            display_text = f"\n\n🎉 {results[0]} 🎉\n\n"
            self.result_display.insert(tk.END, display_text, "center")
        else:
            display_text = "     ".join(str(student) for student in results)
            self.result_display.insert(tk.END, f"\n\n{display_text}\n\n", "center")
        self.result_display.tag_add("center", "1.0", "end")

    def reset_draw_history(self):
        self.core.reset()
        self.clear_results()
        self.status_label.config(text="记录已重置")
        messagebox.showinfo("成功", "所有抽取记录已重置")

    def manual_save_archive(self):
        """手动保存当前随机排列为存档文件"""
        if not self.core.random_permutation:
            messagebox.showwarning("警告", "没有可保存的随机排列，请先设置学生名单")
            return
        filepath = self.core.save_archive()
        if filepath:
            messagebox.showinfo("成功", f"已手动存档到：{os.path.basename(filepath)}")
        else:
            messagebox.showerror("错误", "存档保存失败")

    def clear_results(self):
        self.result_display.delete(1.0, tk.END)

    def export_results(self):
        try:
            filename = self.core.export_results()
            messagebox.showinfo("成功", f"结果已导出到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    # ---------- 字体 ----------
    def update_result_font(self):
        font_family = self.settings.get('result_font_family', 'Arial')
        font_size = self.settings.get('result_font_size', 36)
        color = self.settings.get('result_font_color', '#000000')
        self.result_display.config(font=(font_family, font_size), fg=color)