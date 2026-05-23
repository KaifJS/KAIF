import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog, simpledialog, colorchooser
import random
import json
import os
import time
from datetime import datetime
from typing import List, Set
import pygame

class RandomDrawSystem:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.initialize_variables()
        self.create_main_interface()
        self.update_initial_status()

    # ------------------ 窗口与初始化 ------------------
    def setup_window(self):
        self.root.title("智能抽号系统 v2.2.1 - 开方居士")
        self.root.geometry("1200x800")
        self.root.configure(bg='#ffffff')
        self.root.minsize(1000, 700)

    def initialize_variables(self):
        self.students = []
        self.drawn_students = set()
        self.draw_history = []
        self.student_stats = {}
        self.random_permutation = []
        self.current_permutation_index = 0
        self.cheat_commands = {}
        self.yj_mode = False
        self.yj_target = None
        self.yj_position = None
        self.total_draws_count = 0
        self.current_session_draws = 0
        self.font_size = 36
        self.music_enabled = False
        self.music_file = ""
        self.music_playing = False
        self.music_volume = 0.5
        pygame.mixer.init()
        self.load_settings()
        self.load_default_students()

    def load_default_students(self):
        default_names = [
            "01.(高宇辰)", "02.(臧庆宇)", "03.(郁永涛)", "04.(殷浩)", "05.(王鑫园)",
            "06.(李潇)", "07.(陈阳)", "08.(张昊)", "09.(邬成运)", "10.(余自强)",
            "11.(耿鹏)", "12.(洪先耀)", "13.(沈明春)", "14.(王犇)", "15.(祁永旭)",
            "16.(方启源)", "17.(孙博奥)", "18.(许明萱)", "19.(王鹏程)", "20.(陈永恒)",
            "21.(崔传信)", "22.(胡文乐)", "23.(李松泽)", "24.(郑俊贤)", "25.(殷乾杭)",
            "26.(朱家豪)", "27.(程坤)", "28.(陈浩运)", "29.(郑灿强)", "30.(左雅洁)",
            "31.(任远明慧)", "32.(李美玲)", "33.(简晓丹)", "34.(张丽)", "35.(何彤萱)",
            "36.(蔡栉垠)", "37.(张彤彤)", "38.(王雯雯)", "39.(徐豫滇)", "40.(李思含)",
            "41.(任滢滢)", "42.(王欣茹)", "43.(章清风)", "44.(杨默含)", "45.(陈西雨)",
            "46.(王晶晶)", "47.(郭雅婷)", "48.(丁曼玲)", "49.(祁爱婷)", "50.(梁雅琦)",
            "51.(刘姝涵)", "52.(李若素)", "53.(朱妍润)", "54.(简子倩)", "55.(郑梦圆)"
        ]
        self.students = default_names

    def update_initial_status(self):
        if self.students:
            self.generate_random_permutation()
            self.status_label.config(text=f"默认名单已加载，共{len(self.students)}人，随机排列已就绪")
        else:
            self.status_label.config(text="请先设置学生名单")
        self.update_result_font()

    def load_settings(self):
        self.settings = {
            'font_size': 36,
            'result_font_size': 36,
            'result_font_family': 'Arial',
            'result_font_color': '#000000',
            'auto_save': True,
            'bounce_speed': 5,
            'music_enabled': False,
            'music_volume': 0.5,
            'music_file': ''
        }
        try:
            if os.path.exists('app_settings.json'):
                with open('app_settings.json', 'r', encoding='utf-8') as f:
                    saved_settings = json.load(f)
                    self.settings.update(saved_settings)
                    # 兼容旧设置
                    if 'result_font_size' not in saved_settings:
                        self.settings['result_font_size'] = self.settings.get('font_size', 36)
                    if 'result_font_family' not in saved_settings:
                        self.settings['result_font_family'] = 'Arial'
                    if 'result_font_color' not in saved_settings:
                        self.settings['result_font_color'] = '#000000'
                    self.font_size = self.settings['font_size']
                    self.music_enabled = self.settings.get('music_enabled', False)
                    self.music_volume = self.settings.get('music_volume', 0.5)
                    self.music_file = self.settings.get('music_file', '')
                    if pygame.mixer.get_init():
                        pygame.mixer.music.set_volume(self.music_volume)
        except Exception as e:
            print(f"加载设置失败: {e}")

    def save_settings(self):
        try:
            with open('app_settings.json', 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存设置失败: {e}")

    # ------------------ 主界面布局 ------------------
    def create_main_interface(self):
        self.create_menu_bar()
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.create_draw_tab()
        self.create_settings_tab()

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="保存设置", command=self.save_settings)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing)
        menubar.add_cascade(label="文件", menu=file_menu)
        self.root.config(menu=menubar)

    # ------------------ 抽号标签页 ------------------
    def create_draw_tab(self):
        draw_frame = ttk.Frame(self.notebook)
        self.notebook.add(draw_frame, text="随机抽号")
        left_frame = ttk.Frame(draw_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        right_frame = ttk.Frame(draw_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.create_control_panel(left_frame)
        self.create_display_panel(right_frame)

    def create_control_panel(self, parent):
        control_frame = ttk.LabelFrame(parent, text="控制面板", padding="15")
        control_frame.pack(fill=tk.BOTH, expand=True)

        # 音乐控制
        music_frame = ttk.Frame(control_frame)
        music_frame.pack(fill=tk.X, pady=5)
        self.music_var = tk.BooleanVar(value=self.music_enabled)
        music_check = ttk.Checkbutton(music_frame, text="背景音乐", variable=self.music_var, command=self.toggle_music)
        music_check.pack(side=tk.LEFT, padx=5)
        self.music_play_btn = ttk.Button(music_frame, text="播放", command=self.play_music, state='disabled' if not self.music_enabled else 'normal')
        self.music_play_btn.pack(side=tk.LEFT, padx=2)
        self.music_pause_btn = ttk.Button(music_frame, text="暂停", command=self.pause_music, state='disabled' if not self.music_enabled else 'normal')
        self.music_pause_btn.pack(side=tk.LEFT, padx=2)
        self.music_stop_btn = ttk.Button(music_frame, text="停止", command=self.stop_music, state='disabled' if not self.music_enabled else 'normal')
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

        self.repeat_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(draw_settings_frame, text="允许重复抽取", variable=self.repeat_var).pack(anchor=tk.W, pady=2)
        self.exclude_after_draw = tk.BooleanVar(value=True)
        ttk.Checkbutton(draw_settings_frame, text="抽取后排除", variable=self.exclude_after_draw).pack(anchor=tk.W, pady=2)

        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame, text="开始抽取", command=self.start_random_draw).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="重置记录", command=self.reset_draw_history).pack(fill=tk.X, pady=2)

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

        # 应用保存的字体设置
        self.update_result_font()

    # ------------------ 设置标签页（左侧菜单 + 右侧动态内容） ------------------
    def create_settings_tab(self):
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="设置")

        # 左侧菜单栏
        left_menu = ttk.Frame(settings_frame, width=200, relief=tk.RIDGE, borderwidth=2)
        left_menu.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_menu.pack_propagate(False)
        left_menu.config(width=200)

        # 右侧内容区
        self.right_content = ttk.Frame(settings_frame)
        self.right_content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 菜单按钮
        self.menu_buttons = {}
        menu_items = [("人员管理", self.show_student_manager),
                      ("字体设置", self.show_font_settings),
                      ("开发者命令", self.show_developer_console),
                      ("统计信息", self.show_statistics)]
        for text, command in menu_items:
            btn = ttk.Button(left_menu, text=text, command=command, width=18)
            btn.pack(pady=5, padx=10, fill=tk.X)
            self.menu_buttons[text] = btn

        # 默认显示人员管理
        self.show_student_manager()

    # ---------- 右侧动态内容 ----------
    def show_student_manager(self):
        """人员管理界面：矩形卡片形式展示成员，提供增删改功能"""
        for widget in self.right_content.winfo_children():
            widget.destroy()

        title_label = ttk.Label(self.right_content, text="人员管理", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        btn_frame = ttk.Frame(self.right_content)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="增加成员", command=self.add_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="删除成员", command=self.delete_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="编辑成员", command=self.edit_student).pack(side=tk.LEFT, padx=5)

        # 画布和滚动条
        canvas_frame = ttk.Frame(self.right_content)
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

        self.refresh_cards()

    def refresh_cards(self):
        for frame, _ in self.card_frames:
            frame.destroy()
        self.card_frames.clear()
        self.selected_card = None
        self.selected_student = None

        cols = 5
        for idx, student in enumerate(self.students):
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
        rows = (len(self.students) + cols - 1) // cols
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
        max_num = 0
        for stu in self.students:
            if '.' in stu:
                try:
                    num = int(stu.split('.')[0])
                    if num > max_num:
                        max_num = num
                except:
                    pass
        new_num = max_num + 1
        new_stu = f"{new_num:02d}.({new_name})"
        self.students.append(new_stu)
        self.refresh_cards()
        self.on_student_list_changed()

    def delete_student(self):
        if not self.selected_student:
            messagebox.showwarning("警告", "请先点击卡片选中要删除的成员")
            return
        if messagebox.askyesno("确认删除", f"确定要删除成员 {self.selected_student} 吗？"):
            self.students.remove(self.selected_student)
            self.refresh_cards()
            self.selected_student = None
            self.selected_card = None
            self.on_student_list_changed()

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
            new_stu = f"{stu_num}.({new_name})" if stu_num else new_name
            idx = self.students.index(self.selected_student)
            self.students[idx] = new_stu
            self.refresh_cards()
            for frame, stu in self.card_frames:
                if stu == new_stu:
                    self.on_card_click(frame, stu)
                    break
            self.on_student_list_changed()

    def on_student_list_changed(self):
        if self.students:
            self.generate_random_permutation()
            self.status_label.config(text=f"人员已更新，共{len(self.students)}人，随机排列已重新生成")
        else:
            self.random_permutation = []
            self.current_permutation_index = 0
            self.status_label.config(text="人员列表为空，请添加成员")

    # ---------- 字体设置 ----------
    def show_font_settings(self):
        """字体设置面板"""
        for widget in self.right_content.winfo_children():
            widget.destroy()

        title = ttk.Label(self.right_content, text="字体设置", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        # 字体大小
        size_frame = ttk.LabelFrame(self.right_content, text="字体大小", padding="10")
        size_frame.pack(fill=tk.X, pady=5, padx=10)

        ttk.Label(size_frame, text="大小 (20-60):").grid(row=0, column=0, sticky=tk.W)
        self.font_size_var = tk.IntVar(value=self.settings.get('result_font_size', 36))
        size_scale = ttk.Scale(size_frame, from_=20, to=60, variable=self.font_size_var,
                               command=lambda v: self.preview_font_size(int(float(v))))
        size_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        size_label = ttk.Label(size_frame, textvariable=self.font_size_var)
        size_label.grid(row=0, column=2, padx=5)
        size_frame.columnconfigure(1, weight=1)

        # 字体族
        family_frame = ttk.LabelFrame(self.right_content, text="字体样式", padding="10")
        family_frame.pack(fill=tk.X, pady=5, padx=10)

        ttk.Label(family_frame, text="字体:").grid(row=0, column=0, sticky=tk.W)
        self.font_family_var = tk.StringVar(value=self.settings.get('result_font_family', 'Arial'))
        font_families = ['Arial', '微软雅黑', '宋体', '黑体', '楷体', 'Consolas', 'Times New Roman']
        family_combo = ttk.Combobox(family_frame, textvariable=self.font_family_var, values=font_families, width=20)
        family_combo.grid(row=0, column=1, padx=5, sticky=tk.W)
        family_combo.bind('<<ComboboxSelected>>', lambda e: self.preview_font())

        # 字体颜色
        color_frame = ttk.LabelFrame(self.right_content, text="字体颜色", padding="10")
        color_frame.pack(fill=tk.X, pady=5, padx=10)

        self.font_color_var = tk.StringVar(value=self.settings.get('result_font_color', '#000000'))
        color_preview = tk.Label(color_frame, text="预览", font=("Arial", 12), bg='white', fg=self.font_color_var.get(),
                                 relief=tk.SUNKEN, width=10)
        color_preview.grid(row=0, column=0, padx=5)

        def choose_color():
            color = colorchooser.askcolor(color=self.font_color_var.get(), title="选择字体颜色")
            if color[1]:
                self.font_color_var.set(color[1])
                color_preview.config(fg=color[1])
                self.preview_font()

        ttk.Button(color_frame, text="选择颜色", command=choose_color).grid(row=0, column=1, padx=5)

        # 预览区域
        preview_frame = ttk.LabelFrame(self.right_content, text="实时预览", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)

        self.preview_label = tk.Label(preview_frame, text="抽号示例：01.(张三)", bg='white')
        self.preview_label.pack(expand=True)

        # 应用按钮
        btn_frame = ttk.Frame(self.right_content)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="应用并保存", command=self.apply_font_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="恢复默认", command=self.reset_font_settings).pack(side=tk.LEFT, padx=5)

        self.preview_font()

    def preview_font_size(self, size):
        self.font_size_var.set(size)
        self.preview_font()

    def preview_font(self):
        font = (self.font_family_var.get(), self.font_size_var.get())
        self.preview_label.config(font=font, fg=self.font_color_var.get())

    def apply_font_settings(self):
        self.settings['result_font_size'] = self.font_size_var.get()
        self.settings['result_font_family'] = self.font_family_var.get()
        self.settings['result_font_color'] = self.font_color_var.get()
        self.save_settings()
        self.update_result_font()
        messagebox.showinfo("成功", "字体设置已保存并应用")

    def reset_font_settings(self):
        self.font_size_var.set(36)
        self.font_family_var.set('Arial')
        self.font_color_var.set('#000000')
        self.preview_font()
        self.apply_font_settings()

    def update_result_font(self):
        font_family = self.settings.get('result_font_family', 'Arial')
        font_size = self.settings.get('result_font_size', 36)
        color = self.settings.get('result_font_color', '#000000')
        self.result_display.config(font=(font_family, font_size), fg=color)

    # ---------- 开发者控制台 ----------
    def show_developer_console(self):
        for widget in self.right_content.winfo_children():
            widget.destroy()
        self.create_developer_console(self.right_content)

    def create_developer_console(self, parent):
        input_frame = ttk.Frame(parent)
        input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(input_frame, text="开发者命令:").pack(side=tk.LEFT, padx=5)
        self.console_entry = ttk.Entry(input_frame, width=50, font=("Consolas", 10))
        self.console_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(input_frame, text="执行", command=self.execute_console_command).pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="清除指令", command=self.clear_cheat_commands).pack(side=tk.LEFT, padx=5)

        self.console_output = scrolledtext.ScrolledText(parent, height=15, wrap=tk.WORD, font=("Consolas", 9))
        self.console_output.pack(fill=tk.BOTH, expand=True, pady=5)

        self.console_entry.bind('<Return>', lambda e: self.execute_console_command())
        self.console_output.insert(tk.END, "开发者控制台已就绪\n\n")
        self.console_output.config(state=tk.DISABLED)

        self.console_history = []
        self.current_history_index = -1

    # ---------- 统计信息 ----------
    def show_statistics(self):
        for widget in self.right_content.winfo_children():
            widget.destroy()
        self.create_statistics_display(self.right_content)

    def create_statistics_display(self, parent):
        stats_text = scrolledtext.ScrolledText(parent, height=20, wrap=tk.WORD, font=("Arial", 10))
        stats_text.pack(fill=tk.BOTH, expand=True)
        stats_info = self.generate_statistics_info()
        stats_text.insert(tk.END, stats_info)
        stats_text.config(state=tk.DISABLED)
        ttk.Button(parent, text="刷新统计", command=lambda: self.refresh_stats(stats_text)).pack(pady=5)

    # ------------------ 音乐功能 ------------------
    def toggle_music(self):
        self.music_enabled = self.music_var.get()
        self.settings['music_enabled'] = self.music_enabled
        if self.music_enabled:
            self.music_play_btn.config(state='normal')
            self.music_pause_btn.config(state='normal')
            self.music_stop_btn.config(state='normal')
            if self.music_file and os.path.exists(self.music_file):
                self.play_music()
        else:
            self.music_play_btn.config(state='disabled')
            self.music_pause_btn.config(state='disabled')
            self.music_stop_btn.config(state='disabled')
            self.stop_music()
        self.save_settings()

    def select_music_file(self):
        filetypes = [('音乐文件', '*.mp3 *.wav *.ogg *.flac'), ('所有文件', '*.*')]
        filename = filedialog.askopenfilename(title="选择背景音乐文件", initialdir=os.getcwd(), filetypes=filetypes)
        if filename:
            self.music_file = filename
            self.music_file_var.set(filename)
            self.settings['music_file'] = filename
            self.save_settings()
            if self.music_enabled:
                self.play_music()

    def play_music(self):
        if not self.music_enabled or not self.music_file:
            return
        try:
            if os.path.exists(self.music_file):
                if not self.music_playing:
                    pygame.mixer.music.load(self.music_file)
                    pygame.mixer.music.play(-1)
                    self.music_playing = True
                    self.status_label.config(text="背景音乐已开始播放")
                else:
                    pygame.mixer.music.unpause()
            else:
                messagebox.showwarning("警告", f"音乐文件不存在: {self.music_file}")
        except Exception as e:
            messagebox.showerror("错误", f"播放音乐失败: {str(e)}")

    def pause_music(self):
        if self.music_playing:
            pygame.mixer.music.pause()
            self.status_label.config(text="背景音乐已暂停")

    def stop_music(self):
        if self.music_playing:
            pygame.mixer.music.stop()
            self.music_playing = False
            self.status_label.config(text="背景音乐已停止")

    def update_music_volume(self, volume):
        self.music_volume = volume
        self.settings['music_volume'] = volume
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(volume)
        self.save_settings()

    # ------------------ 文件导入 ------------------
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

    # ------------------ 随机排列 ------------------
    def generate_random_permutation(self):
        if self.students:
            self.random_permutation = self.students.copy()
            random.shuffle(self.random_permutation)
            self.current_permutation_index = 0
            self.apply_cheats_to_permutation()
            if hasattr(self, 'status_label'):
                self.status_label.config(text=f"已生成随机排列列表，共{len(self.random_permutation)}个学号")

    def apply_cheats_to_permutation(self):
        if not self.random_permutation:
            return
        for position, student in self.cheat_commands.items():
            try:
                pos_idx = position - 1
                if 0 <= pos_idx < len(self.random_permutation) and student in self.random_permutation:
                    current_idx = self.random_permutation.index(student)
                    self.random_permutation[pos_idx], self.random_permutation[current_idx] = \
                        self.random_permutation[current_idx], self.random_permutation[pos_idx]
            except:
                pass
        if self.yj_mode and self.yj_target and self.yj_position and self.yj_target in self.random_permutation:
            try:
                target_idx = self.random_permutation.index(self.yj_target)
                self.random_permutation.pop(target_idx)
                if self.yj_position <= len(self.random_permutation):
                    self.random_permutation.insert(self.yj_position - 1, self.yj_target)
                else:
                    self.random_permutation.append(self.yj_target)
            except:
                pass

    # ------------------ 控制台命令 ------------------
    def execute_console_command(self):
        command = self.console_entry.get().strip()
        if not command:
            return
        self.console_history.append(command)
        self.current_history_index = len(self.console_history)
        result = self.process_console_command(command)
        self.console_output.config(state=tk.NORMAL)
        self.console_output.insert(tk.END, f"执行命令: {command}\n结果: {result}\n\n")
        self.console_output.config(state=tk.DISABLED)
        self.console_output.see(tk.END)
        self.console_entry.delete(0, tk.END)

    def process_console_command(self, command: str) -> str:
        try:
            command = command.strip()
            if command.startswith('/set(') and command.endswith(')'):
                return self.process_set_command(command)
            elif command == '/ys1':
                return self.process_ys1_command()
            elif command == '/ys2':
                return self.process_ys2_command()
            elif command == '/ys3':
                return self.process_ys3_command()
            elif command == '/yj':
                return self.process_yj_command()
            elif command == '/clear':
                return self.process_clear_command()
            elif command.startswith('/swap(') and command.endswith(')'):
                return self.process_swap_command(command)
            elif command.startswith('/move(') and command.endswith(')'):
                return self.process_move_command(command)
            elif command == '/shuffle':
                return self.process_shuffle_command()
            elif command == 'v':
                return self.process_view_command()
            else:
                return "执行失败"
        except Exception:
            return "执行失败"

    def process_set_command(self, command: str) -> str:
        content = command[5:-1]
        parts = content.split(',')
        if len(parts) != 2:
            return "执行失败"
        try:
            position = int(parts[0].strip())
            student = parts[1].strip()
            if position <= 0:
                return "执行失败"
            self.cheat_commands[position] = student
            if self.random_permutation:
                self.generate_random_permutation()
            return "状态已更新"
        except ValueError:
            return "执行失败"

    def process_ys1_command(self) -> str:
        self.cheat_commands[2] = '3'
        self.cheat_commands[5] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def process_ys2_command(self) -> str:
        self.cheat_commands[4] = '3'
        self.cheat_commands[3] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def process_ys3_command(self) -> str:
        self.cheat_commands[6] = '3'
        self.cheat_commands[1] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def process_yj_command(self) -> str:
        if not self.students or '54' not in self.students:
            return "执行失败"
        self.yj_mode = True
        self.yj_target = '54'
        self.yj_position = len(self.students)
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def process_clear_command(self) -> str:
        self.cheat_commands.clear()
        self.yj_mode = False
        self.yj_target = None
        self.yj_position = None
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已重置"

    def process_swap_command(self, command: str) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        content = command[6:-1]
        parts = content.split(',')
        if len(parts) != 2:
            return "执行失败"
        try:
            pos1 = int(parts[0].strip()) - 1
            pos2 = int(parts[1].strip()) - 1
            if 0 <= pos1 < len(self.random_permutation) and 0 <= pos2 < len(self.random_permutation):
                self.random_permutation[pos1], self.random_permutation[pos2] = \
                    self.random_permutation[pos2], self.random_permutation[pos1]
                return f"已交换位置 {pos1+1} 和 {pos2+1}"
            return "位置超出范围"
        except ValueError:
            return "执行失败"

    def process_move_command(self, command: str) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        content = command[5:-1]
        parts = content.split(',')
        if len(parts) != 2:
            return "执行失败"
        try:
            from_pos = int(parts[0].strip()) - 1
            to_pos = int(parts[1].strip()) - 1
            if 0 <= from_pos < len(self.random_permutation) and 0 <= to_pos < len(self.random_permutation):
                student = self.random_permutation.pop(from_pos)
                self.random_permutation.insert(to_pos, student)
                return f"已将位置 {from_pos+1} 的学号移动到位置 {to_pos+1}"
            return "位置超出范围"
        except ValueError:
            return "执行失败"

    def process_shuffle_command(self) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        current_index = self.current_permutation_index
        remaining = self.random_permutation[current_index:]
        random.shuffle(remaining)
        self.random_permutation = self.random_permutation[:current_index] + remaining
        self.apply_cheats_to_permutation()
        return "已重新洗牌剩余学号"

    def process_view_command(self) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        view_win = tk.Toplevel(self.root)
        view_win.title("随机排列列表查看")
        view_win.geometry("600x400")
        text_widget = scrolledtext.ScrolledText(view_win, wrap=tk.WORD, font=("Consolas", 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, f"随机排列列表 (共{len(self.random_permutation)}个学号)\n")
        text_widget.insert(tk.END, f"当前抽取位置: {self.current_permutation_index + 1}\n")
        text_widget.insert(tk.END, f"已抽取: {self.current_permutation_index} 个\n")
        text_widget.insert(tk.END, f"剩余: {len(self.random_permutation) - self.current_permutation_index} 个\n")
        text_widget.insert(tk.END, "=" * 50 + "\n")
        for i, student in enumerate(self.random_permutation, 1):
            prefix = "-> " if i == self.current_permutation_index + 1 else "   "
            text_widget.insert(tk.END, f"{prefix}{i:3d}. {student}\n")
        text_widget.config(state=tk.DISABLED)
        return "已显示随机排列列表"

    def clear_cheat_commands(self):
        self.process_clear_command()
        self.console_output.config(state=tk.NORMAL)
        self.console_output.insert(tk.END, "所有指令效果已清除\n\n")
        self.console_output.config(state=tk.DISABLED)
        self.console_output.see(tk.END)

    # ------------------ 输入方式切换 ------------------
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
            self.students = [str(i) for i in range(start, end + 1)]
            self.status_label.config(text=f"已设置学号范围: {start}-{end} (共{len(self.students)}人)")
            self.generate_random_permutation()
            if hasattr(self, 'card_container') and self.card_container.winfo_exists():
                self.refresh_cards()
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def confirm_name_list(self):
        text = self.name_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showerror("错误", "请输入名单内容")
            return
        lines = text.split('\n')
        self.students = []
        for line in lines:
            items = line.split()
            for item in items:
                if '.' in item:
                    num_name = item.split('.', 1)
                    if len(num_name) == 2 and num_name[0].isdigit():
                        self.students.append(f"{num_name[0]}.{num_name[1]}")
                elif item.strip():
                    self.students.append(item.strip())
        if self.students:
            self.status_label.config(text=f"已导入名单: 共{len(self.students)}人")
            self.generate_random_permutation()
            if hasattr(self, 'card_container') and self.card_container.winfo_exists():
                self.refresh_cards()
        else:
            messagebox.showerror("错误", "未能解析名单内容")

    # ------------------ 抽取逻辑 ------------------
    def start_random_draw(self):
        if not self.students:
            messagebox.showerror("错误", "请先设置学生名单或学号范围")
            return
        if not self.random_permutation:
            messagebox.showerror("错误", "请先生成随机排列列表")
            return
        try:
            draw_count = int(self.draw_count_var.get())
            if draw_count <= 0:
                messagebox.showerror("错误", "抽取人数必须大于0")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的抽取人数")
            return

        remaining = len(self.random_permutation) - self.current_permutation_index
        if remaining < draw_count:
            if messagebox.askyesno("提示", f"剩余学号不足 ({remaining}/{draw_count})，是否重新生成随机排列列表？"):
                self.reset_draw_history()
                self.generate_random_permutation()
                remaining = len(self.random_permutation)
            else:
                messagebox.showwarning("警告", f"可用学生数量不足: {remaining}人")
                return

        selected_students = []
        for i in range(draw_count):
            if self.current_permutation_index < len(self.random_permutation):
                student = self.random_permutation[self.current_permutation_index]
                selected_students.append(student)
                self.current_permutation_index += 1

        self.update_after_draw(selected_students)

    def update_after_draw(self, selected: List):
        for student in selected:
            self.drawn_students.add(student)
            self.draw_history.append(student)
            self.student_stats[student] = self.student_stats.get(student, 0) + 1
        self.total_draws_count += len(selected)
        self.current_session_draws += len(selected)
        self.display_draw_results(selected)
        self.status_label.config(text=f"已抽取: {self.total_draws_count} 次 (本次: {len(selected)}人, 剩余: {len(self.random_permutation) - self.current_permutation_index}人)")

    def display_draw_results(self, results: List):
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
        self.drawn_students.clear()
        self.draw_history.clear()
        self.student_stats.clear()
        self.total_draws_count = 0
        self.current_session_draws = 0
        self.current_permutation_index = 0
        self.clear_results()
        self.status_label.config(text="记录已重置")
        if self.students:
            self.generate_random_permutation()
        messagebox.showinfo("成功", "所有抽取记录已重置")

    def clear_results(self):
        self.result_display.delete(1.0, tk.END)

    def export_results(self):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"抽号结果_{timestamp}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("抽号系统导出结果\n")
                f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"总抽取次数: {self.total_draws_count}\n")
                f.write(f"随机排列列表: {self.random_permutation}\n")
                f.write(f"当前抽取位置: {self.current_permutation_index}\n")
                f.write("=" * 50 + "\n")
                if self.draw_history:
                    f.write("抽取历史:\n")
                    for i, student in enumerate(self.draw_history, 1):
                        f.write(f"{i}. {student}\n")
                f.write("\n统计信息:\n")
                for student, count in sorted(self.student_stats.items(), key=lambda x: x[1], reverse=True):
                    percentage = (count / self.total_draws_count * 100) if self.total_draws_count > 0 else 0
                    f.write(f"{student}: {count}次 ({percentage:.1f}%)\n")
            messagebox.showinfo("成功", f"结果已导出到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {e}")

    def generate_statistics_info(self) -> str:
        if not self.student_stats:
            return "暂无统计信息\n\n请先进行抽取操作"
        total_draws = sum(self.student_stats.values())
        info = f"统计概览\n{'='*40}\n"
        info += f"总抽取次数: {total_draws}\n"
        info += f"总学生数量: {len(self.students)}\n"
        info += f"已抽取学生: {len(self.student_stats)}\n"
        info += f"未抽取学生: {len(self.students) - len(self.student_stats)}\n"
        info += f"随机排列列表长度: {len(self.random_permutation) if self.random_permutation else 0}\n"
        info += f"当前抽取位置: {self.current_permutation_index}\n"
        info += f"剩余学号: {len(self.random_permutation) - self.current_permutation_index if self.random_permutation else 0}\n\n"
        info += "抽取频率排行:\n" + "-"*40 + "\n"
        sorted_stats = sorted(self.student_stats.items(), key=lambda x: x[1], reverse=True)
        for student, count in sorted_stats[:15]:
            percentage = (count / total_draws * 100) if total_draws > 0 else 0
            info += f"{student}: {count}次 ({percentage:.1f}%)\n"
        if len(sorted_stats) > 15:
            info += f"\n... 还有 {len(sorted_stats) - 15} 个学生\n"
        return info

    def refresh_stats(self, text_widget):
        text_widget.config(state=tk.NORMAL)
        text_widget.delete(1.0, tk.END)
        text_widget.insert(tk.END, self.generate_statistics_info())
        text_widget.config(state=tk.DISABLED)

    # ------------------ 其他设置 ------------------
    def update_font_size(self, size: int):
        self.font_size = size
        self.settings['font_size'] = size
        self.save_settings()
        # 同时更新结果字体（如果未单独设置）
        if 'result_font_size' not in self.settings:
            self.update_result_font()

    def toggle_auto_save(self, enabled: bool):
        self.settings['auto_save'] = enabled
        self.save_settings()

    def restore_default_settings(self):
        if messagebox.askyesno("确认", "确定要恢复默认设置吗？"):
            self.settings = {
                'font_size': 36,
                'result_font_size': 36,
                'result_font_family': 'Arial',
                'result_font_color': '#000000',
                'auto_save': True,
                'bounce_speed': 5,
                'music_enabled': False,
                'music_volume': 0.5,
                'music_file': ''
            }
            self.font_size = 36
            self.music_enabled = False
            self.music_volume = 0.5
            self.music_file = ''
            self.music_var.set(False)
            if hasattr(self, 'music_file_var'):
                self.music_file_var.set('')
            if hasattr(self, 'music_play_btn'):
                self.music_play_btn.config(state='disabled')
                self.music_pause_btn.config(state='disabled')
                self.music_stop_btn.config(state='disabled')
            self.stop_music()
            self.update_font_size(36)
            self.update_result_font()
            self.save_settings()
            messagebox.showinfo("成功", "已恢复默认设置")

    def start_bouncing_effect(self):
        if not hasattr(self, 'is_bouncing'):
            self.is_bouncing = False
        if not self.is_bouncing:
            self.is_bouncing = True
            self.bounce_dx = self.settings.get('bounce_speed', 5)
            self.bounce_dy = self.settings.get('bounce_speed', 5)
            def bounce():
                if hasattr(self, 'is_bouncing') and self.is_bouncing:
                    x = self.root.winfo_x() + self.bounce_dx
                    y = self.root.winfo_y() + self.bounce_dy
                    screen_width = self.root.winfo_screenwidth()
                    screen_height = self.root.winfo_screenheight()
                    window_width = self.root.winfo_width()
                    window_height = self.root.winfo_height()
                    if x <= 0 or x + window_width >= screen_width:
                        self.bounce_dx = -self.bounce_dx
                    if y <= 0 or y + window_height >= screen_height:
                        self.bounce_dy = -self.bounce_dy
                    self.root.geometry(f"+{x}+{y}")
                    self.root.after(50, bounce)
            bounce()
            messagebox.showinfo("彩蛋", "窗口开始弹跳！\n\n再次点击可停止。")
        else:
            self.is_bouncing = False
            messagebox.showinfo("彩蛋", "窗口弹跳已停止")

    def on_closing(self):
        if hasattr(self, 'music_playing') and self.music_playing:
            pygame.mixer.music.stop()
        if hasattr(self, 'save_settings'):
            self.save_settings()
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        self.root.destroy()


def main():
    try:
        root = tk.Tk()
        app = RandomDrawSystem(root)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        root.mainloop()
    except Exception as e:
        print(f"程序运行错误: {e}")
        messagebox.showerror("错误", f"程序启动失败: {e}")


if __name__ == "__main__":
    main()