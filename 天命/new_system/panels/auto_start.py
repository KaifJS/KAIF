import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import subprocess

class AutoStartPanel(ttk.Frame):
    def __init__(self, parent, status_callback):
        super().__init__(parent)
        self.status_callback = status_callback
        self.create_widgets()
        self.check_status()

    def create_widgets(self):
        title = ttk.Label(self, text="开机自启动", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        # 说明
        desc = ttk.Label(self, text="设置本程序随 Windows 系统开机自动启动", font=("Arial", 10))
        desc.pack(pady=5)

        # 状态显示
        self.status_label = ttk.Label(self, text="检查中...", font=("Arial", 10))
        self.status_label.pack(pady=10)

        # 按钮框
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="设置开机自启动", command=self.enable_auto_start).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="取消开机自启动", command=self.disable_auto_start).pack(side=tk.LEFT, padx=10)

    def get_shortcut_path(self):
        """返回开机启动文件夹中本程序的快捷方式路径"""
        startup_folder = os.path.join(os.getenv('APPDATA'), r'Microsoft\Windows\Start Menu\Programs\Startup')
        return os.path.join(startup_folder, "RandomDrawSystem.lnk")

    def check_status(self):
        """检查当前是否已设置开机自启动"""
        if os.name != 'nt':
            self.status_label.config(text="当前系统不是 Windows，不支持开机自启动")
            return
        try:
            import winshell
            shortcut_path = self.get_shortcut_path()
            if os.path.exists(shortcut_path):
                self.status_label.config(text="✅ 已设置开机自启动", foreground="green")
            else:
                self.status_label.config(text="❌ 未设置开机自启动", foreground="gray")
        except ImportError:
            self.status_label.config(text="⚠️ 缺少 winshell 模块，请运行: pip install winshell", foreground="orange")
        except Exception as e:
            self.status_label.config(text=f"检查失败: {str(e)}", foreground="red")

    def enable_auto_start(self):
        """设置开机自启动"""
        if os.name != 'nt':
            messagebox.showinfo("提示", "当前仅支持 Windows 系统")
            return
        try:
            import winshell
            script_path = os.path.abspath(sys.argv[0])
            shortcut_path = self.get_shortcut_path()
            # 如果已存在，先删除再创建（避免重复）
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
            winshell.CreateShortcut(
                Path=shortcut_path,
                Target=script_path,
                WorkingDirectory=os.path.dirname(script_path),
                Description="智能抽号系统"
            )
            messagebox.showinfo("成功", "已设置开机自启动，下次开机将自动运行程序")
            self.check_status()
        except ImportError:
            messagebox.showwarning("缺少依赖", "请先安装 winshell：\npip install winshell")
        except Exception as e:
            messagebox.showerror("错误", f"设置失败：{str(e)}")

    def disable_auto_start(self):
        """取消开机自启动"""
        if os.name != 'nt':
            messagebox.showinfo("提示", "当前仅支持 Windows 系统")
            return
        try:
            shortcut_path = self.get_shortcut_path()
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
                messagebox.showinfo("成功", "已取消开机自启动")
            else:
                messagebox.showinfo("提示", "未找到自启动快捷方式，可能尚未设置")
            self.check_status()
        except Exception as e:
            messagebox.showerror("错误", f"取消失败：{str(e)}")