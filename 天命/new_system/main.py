import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import pygame
from core import DrawCore
from music import MusicPlayer
from ui_draw import DrawTab
from ui_settings import SettingsTab

# ========== 默认数据（原单文件中的内容） ==========
DEFAULT_STUDENTS = [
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

DEFAULT_SETTINGS = {
    'result_font_size': 36,
    'result_font_family': 'Arial',
    'result_font_color': '#000000',
    'auto_save': True,
    'bounce_speed': 5,
    'music_enabled': False,
    'music_volume': 0.5,
    'music_file': '',
    'control_on_right': False
}

class RandomDrawSystem:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.core = DrawCore()
        self.music = MusicPlayer()
        self.settings = DEFAULT_SETTINGS.copy()
        self.load_settings()
        self.core.load_students(DEFAULT_STUDENTS)
        self.create_main_interface()
        self.update_initial_status()

    def setup_window(self):
        self.root.title("智能抽号系统 v2.2.1 - 开方居士")
        self.root.geometry("1200x800")
        self.root.configure(bg='#ffffff')
        self.root.minsize(1000, 700)

    def load_settings(self):
        try:
            if os.path.exists('app_settings.json'):
                with open('app_settings.json', 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    self.settings.update(saved)
        except Exception as e:
            print(f"加载设置失败: {e}")
        self.music.enabled = self.settings.get('music_enabled', False)
        self.music.file = self.settings.get('music_file', '')
        self.music.volume = self.settings.get('music_volume', 0.5)
        pygame.mixer.music.set_volume(self.music.volume)

    def save_settings(self):
        try:
            with open('app_settings.json', 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存设置失败: {e}")

    def create_main_interface(self):
        self.create_menu_bar()
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        # 抽号标签页
        self.draw_tab = DrawTab(self.notebook, self.core, self.music, self.settings, self.status_callback)
        # 设置标签页
        self.settings_tab = SettingsTab(self.notebook, self.core, self.settings, self.status_callback)

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="保存设置", command=self.save_settings)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing)
        menubar.add_cascade(label="文件", menu=file_menu)
        self.root.config(menu=menubar)

    def status_callback(self, event, save=False):
        if event == "student_list_changed":
            self.draw_tab.status_label.config(text=f"人员已更新，共{len(self.core.students)}人，随机排列已重新生成")
            # 同时刷新人员管理面板的卡片（已在 student_manager 中自动刷新）
        elif event == "font_changed":
            self.draw_tab.update_result_font()
        elif event == "settings_changed" and save:
            self.save_settings()
        elif event == "refresh_draw_status":
            remaining = len(self.core.random_permutation) - self.core.current_permutation_index
            self.draw_tab.status_label.config(text=f"当前剩余 {remaining} 人，共已抽取 {self.core.total_draws_count} 次")

    def update_initial_status(self):
        self.draw_tab.status_label.config(text=f"默认名单已加载，共{len(self.core.students)}人，随机排列已就绪")
        self.draw_tab.update_result_font()

    def on_closing(self):
        if self.music.playing:
            self.music.stop()
        self.save_settings()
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