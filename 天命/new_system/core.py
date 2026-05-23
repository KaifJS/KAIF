import random
from datetime import datetime
from typing import List
import json
import os
import tkinter as tk
from tkinter import scrolledtext, messagebox

class DrawCore:
    def __init__(self):
        self.students = []
        self.random_permutation = []
        self.current_permutation_index = 0
        self.draw_history = []
        self.student_stats = {}
        self.cheat_commands = {}
        self.yj_mode = False
        self.yj_target = None
        self.yj_position = None
        self.total_draws_count = 0
        # 存档目录
        self.archive_dir = "saves"
        if not os.path.exists(self.archive_dir):
            os.makedirs(self.archive_dir)

    def load_students(self, students: List[str]):
        self.students = students.copy()
        self.generate_random_permutation()

    def generate_random_permutation(self):
        if self.students:
            self.random_permutation = self.students.copy()
            random.shuffle(self.random_permutation)
            self.current_permutation_index = 0
            self.apply_cheats_to_permutation()
            # 自动保存存档
            self.save_archive()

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

    def draw(self, count: int, parent_window=None) -> List[str]:
        if not self.students or not self.random_permutation:
            return []
        remaining = len(self.random_permutation) - self.current_permutation_index
        if remaining < count:
            if parent_window:
                ret = messagebox.askyesno("提示", f"剩余学号不足 ({remaining}/{count})，是否重新生成随机排列列表？", parent=parent_window)
            else:
                ret = True
            if ret:
                self.reset()
                remaining = len(self.random_permutation)
            else:
                return []
        selected = []
        for i in range(count):
            if self.current_permutation_index < len(self.random_permutation):
                student = self.random_permutation[self.current_permutation_index]
                selected.append(student)
                self.current_permutation_index += 1
        for student in selected:
            self.student_stats[student] = self.student_stats.get(student, 0) + 1
        self.draw_history.extend(selected)
        self.total_draws_count += len(selected)
        return selected

    def reset(self):
        self.draw_history.clear()
        self.student_stats.clear()
        self.total_draws_count = 0
        self.current_permutation_index = 0
        self.generate_random_permutation()

    # ---------- 存档功能 ----------
    def save_archive(self):
        """保存当前随机排列顺序和抽取位置到存档文件"""
        if not self.random_permutation:
            return
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"archive_{timestamp}.json"
        filepath = os.path.join(self.archive_dir, filename)
        data = {
            "timestamp": timestamp,
            "students": self.students,
            "random_permutation": self.random_permutation,
            "current_permutation_index": self.current_permutation_index,
            "cheat_commands": self.cheat_commands,
            "yj_mode": self.yj_mode,
            "yj_target": self.yj_target,
            "yj_position": self.yj_position,
            "draw_history": self.draw_history,      # 可选
            "student_stats": self.student_stats     # 可选
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filepath

    def load_archive(self, filepath: str):
        """加载存档文件，恢复随机排列顺序和抽取位置"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.random_permutation = data["random_permutation"]
        self.current_permutation_index = data["current_permutation_index"]
        if "students" in data:
            self.students = data["students"]
        if "cheat_commands" in data:
            self.cheat_commands = data["cheat_commands"]
        if "yj_mode" in data:
            self.yj_mode = data["yj_mode"]
            self.yj_target = data.get("yj_target")
            self.yj_position = data.get("yj_position")
        # 可选：恢复历史统计（这里暂时不恢复，保持当前抽号统计独立）
        # 重新应用作弊指令（确保顺序正确）
        self.apply_cheats_to_permutation()
        return True

    def list_archives(self):
        """返回存档文件列表，按时间倒序"""
        if not os.path.exists(self.archive_dir):
            return []
        files = [f for f in os.listdir(self.archive_dir) if f.endswith('.json')]
        files.sort(reverse=True)
        return [os.path.join(self.archive_dir, f) for f in files]

    def get_archive_info(self, filepath: str):
        """获取存档的基本信息（用于显示）"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            timestamp = data.get("timestamp", "未知")
            student_count = len(data.get("students", []))
            remaining = len(data.get("random_permutation", [])) - data.get("current_permutation_index", 0)
            return {
                "timestamp": timestamp,
                "student_count": student_count,
                "remaining": remaining,
                "filepath": filepath
            }
        except:
            return None

    # ---------- 作弊指令 ----------
    def process_cheat_command(self, command: str) -> str:
        try:
            cmd = command.strip()
            if cmd.startswith('/set(') and cmd.endswith(')'):
                return self._set_command(cmd)
            elif cmd == '/ys1':
                return self._ys1_command()
            elif cmd == '/ys2':
                return self._ys2_command()
            elif cmd == '/ys3':
                return self._ys3_command()
            elif cmd == '/yj':
                return self._yj_command()
            elif cmd == '/clear':
                return self._clear_command()
            elif cmd.startswith('/swap(') and cmd.endswith(')'):
                return self._swap_command(cmd)
            elif cmd.startswith('/move(') and cmd.endswith(')'):
                return self._move_command(cmd)
            elif cmd == '/shuffle':
                return self._shuffle_command()
            elif cmd == 'v':
                return self._view_command()
            else:
                return "执行失败"
        except Exception:
            return "执行失败"

    def _set_command(self, command: str) -> str:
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

    def _ys1_command(self) -> str:
        self.cheat_commands[2] = '3'
        self.cheat_commands[5] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def _ys2_command(self) -> str:
        self.cheat_commands[4] = '3'
        self.cheat_commands[3] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def _ys3_command(self) -> str:
        self.cheat_commands[6] = '3'
        self.cheat_commands[1] = '13'
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def _yj_command(self) -> str:
        if not self.students or '54' not in self.students:
            return "执行失败"
        self.yj_mode = True
        self.yj_target = '54'
        self.yj_position = len(self.students)
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已更新"

    def _clear_command(self) -> str:
        self.cheat_commands.clear()
        self.yj_mode = False
        self.yj_target = None
        self.yj_position = None
        if self.random_permutation:
            self.generate_random_permutation()
        return "状态已重置"

    def _swap_command(self, command: str) -> str:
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

    def _move_command(self, command: str) -> str:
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

    def _shuffle_command(self) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        current_index = self.current_permutation_index
        remaining = self.random_permutation[current_index:]
        random.shuffle(remaining)
        self.random_permutation = self.random_permutation[:current_index] + remaining
        self.apply_cheats_to_permutation()
        return "已重新洗牌剩余学号"

    def _view_command(self) -> str:
        if not self.random_permutation:
            return "请先生成随机排列列表"
        lines = [f"随机排列列表 (共{len(self.random_permutation)}个学号)",
                 f"当前抽取位置: {self.current_permutation_index + 1}",
                 f"已抽取: {self.current_permutation_index} 个",
                 f"剩余: {len(self.random_permutation) - self.current_permutation_index} 个",
                 "=" * 50]
        for i, student in enumerate(self.random_permutation, 1):
            prefix = "-> " if i == self.current_permutation_index + 1 else "   "
            lines.append(f"{prefix}{i:3d}. {student}")
        return "\n".join(lines)

    # ---------- 统计与导出 ----------
    def get_statistics_info(self) -> str:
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

    def export_results(self, filename: str = None) -> str:
        if filename is None:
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
            total = sum(self.student_stats.values())
            for student, count in sorted(self.student_stats.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total * 100) if total > 0 else 0
                f.write(f"{student}: {count}次 ({percentage:.1f}%)\n")
        return filename

    # ---------- 人员管理 ----------
    def add_student(self, name: str) -> str:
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
        new_stu = f"{new_num:02d}.({name})"
        self.students.append(new_stu)
        self.generate_random_permutation()
        return new_stu

    def delete_student(self, student: str) -> bool:
        if student in self.students:
            self.students.remove(student)
            self.generate_random_permutation()
            return True
        return False

    def edit_student(self, old_student: str, new_name: str) -> str:
        if '.' in old_student and '(' in old_student:
            stu_num = old_student.split('.')[0]
            new_stu = f"{stu_num}.({new_name})"
        else:
            new_stu = new_name
        idx = self.students.index(old_student)
        self.students[idx] = new_stu
        self.generate_random_permutation()
        return new_stu

    def set_students_by_range(self, start: int, end: int):
        self.students = [str(i) for i in range(start, end + 1)]
        self.generate_random_permutation()

    def set_students_by_list(self, raw_list: List[str]):
        parsed = []
        for item in raw_list:
            if '.' in item:
                num_name = item.split('.', 1)
                if len(num_name) == 2 and num_name[0].isdigit():
                    parsed.append(f"{num_name[0]}.{num_name[1]}")
            elif item.strip():
                parsed.append(item.strip())
        if parsed:
            self.students = parsed
            self.generate_random_permutation()