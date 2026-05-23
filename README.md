# 🎲 智能抽号系统 v3.0 beta (Tkinter 稳定版)

一个基于 Python + Tkinter 开发的抽号工具，专为课堂提问、随机点名、活动抽奖等场景设计。功能完整、界面清晰，支持人员管理、随机抽取、作弊指令、记忆存档、统计导出等实用功能。

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Tkinter](https://img.shields.io/badge/Tkinter-内置-green.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## ✨ 主要功能

- 🎯 **随机抽取** – 支持一次抽取多人，剩余人数不足时自动重置排列
- 👥 **人员管理** – 矩形卡片展示，支持增删改成员，可按学号范围或名单文本导入
- 💾 **记忆存档** – 每次生成随机排列自动保存，可手动存档 / 加载历史记录
- 🎵 **背景音乐** – 基于 pygame 的音乐播放器，可播放本地音乐文件
- 🖥️ **开发者控制台** – 内置作弊指令（固定位置、交换、移动、洗牌、查看排列等）
- 📊 **统计信息** – 抽取次数、频率排行榜，支持导出结果为 txt 文件
- 🔘 **开机自启动** – Windows 下一键设置本程序随系统启动
- 📝 **字体定制** – 调整抽号结果显示的字体大小、族型和颜色
- 🧩 **模块化设计** – 核心逻辑与界面分离，便于维护和扩展

---

## 🖼️ 界面预览

> 可替换为你的实际截图，放入 `assets/` 文件夹后修改路径

| 抽号主界面 | 设置面板 |
|:---:|:---:|
| ![抽号界面](assets/draw_tab.png) | ![设置界面](assets/settings_tab.png) |

---

## 🚀 快速开始

### 环境要求
- Python 3.7 或更高版本（Tkinter 为内置库，无需额外安装）
- Windows / macOS / Linux

### 安装与运行

```bash
# 1. 克隆仓库
git clone https://github.com/你的用户名/random-draw-system.git
cd random-draw-system

# 2. 创建虚拟环境（可选但推荐）
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate          # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行程序
python main.py
