import tkinter as tk
from tkinter import ttk, colorchooser, messagebox

class FontSettingsPanel(ttk.Frame):
    def __init__(self, parent, settings, status_callback):
        super().__init__(parent)
        self.settings = settings
        self.status_callback = status_callback
        self.create_widgets()
        self.preview_font()

    def create_widgets(self):
        title = ttk.Label(self, text="字体设置", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        size_frame = ttk.LabelFrame(self, text="字体大小", padding="10")
        size_frame.pack(fill=tk.X, pady=5, padx=10)
        ttk.Label(size_frame, text="大小 (20-60):").grid(row=0, column=0, sticky=tk.W)
        self.font_size_var = tk.IntVar(value=self.settings.get('result_font_size', 36))
        size_scale = ttk.Scale(size_frame, from_=20, to=60, variable=self.font_size_var,
                               command=lambda v: self.preview_font_size(int(float(v))))
        size_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        size_label = ttk.Label(size_frame, textvariable=self.font_size_var)
        size_label.grid(row=0, column=2, padx=5)
        size_frame.columnconfigure(1, weight=1)

        family_frame = ttk.LabelFrame(self, text="字体样式", padding="10")
        family_frame.pack(fill=tk.X, pady=5, padx=10)
        ttk.Label(family_frame, text="字体:").grid(row=0, column=0, sticky=tk.W)
        self.font_family_var = tk.StringVar(value=self.settings.get('result_font_family', 'Arial'))
        font_families = ['Arial', '微软雅黑', '宋体', '黑体', '楷体', 'Consolas', 'Times New Roman']
        family_combo = ttk.Combobox(family_frame, textvariable=self.font_family_var, values=font_families, width=20)
        family_combo.grid(row=0, column=1, padx=5, sticky=tk.W)
        family_combo.bind('<<ComboboxSelected>>', lambda e: self.preview_font())

        color_frame = ttk.LabelFrame(self, text="字体颜色", padding="10")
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

        preview_frame = ttk.LabelFrame(self, text="实时预览", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        self.preview_label = tk.Label(preview_frame, text="抽号示例：01.(张三)", bg='white')
        self.preview_label.pack(expand=True)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="应用并保存", command=self.apply_font_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="恢复默认", command=self.reset_font_settings).pack(side=tk.LEFT, padx=5)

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
        self.status_callback("font_changed")
        messagebox.showinfo("成功", "字体设置已保存并应用")

    def reset_font_settings(self):
        self.font_size_var.set(36)
        self.font_family_var.set('Arial')
        self.font_color_var.set('#000000')
        self.preview_font()
        self.apply_font_settings()