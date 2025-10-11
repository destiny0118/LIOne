import tkinter as tk
from tkinter import ttk, messagebox
import json
import InterlockConfig as config
import tkinter.simpledialog as simpledialog


class ParamMapEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("ParamMap 配置编辑器")
        self.root.geometry("600x500")

        # 存储所有配置
        self.paramMap = {
            '普通PLC互锁': {
                'startCol': 'D', 'endCol': 'X', 'actionIndex': 3,
                'startRow': 5, 'endRow': 80, 'logicIndex': 83, 'limitIndex': 'B'
            }
        }

        self.create_widgets()

    def create_widgets(self):
        # ===== 主框架 =====
        main_frame = ttk.Frame(self.root)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # 配置行和列权重
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)

        # ===== 左侧面板：配置项列表 =====
        left_frame = ttk.LabelFrame(main_frame, text="配置项列表", width=150)
        left_frame.grid(row=0, column=0, rowspan=2, sticky="ns", padx=(0,5), pady=0)
        left_frame.grid_propagate(False)

        # 列表框
        self.listbox = tk.Listbox(left_frame, height=15)
        self.listbox.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.listbox.bind('<<ListboxSelect>>', self.on_select)

        # 按钮
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        ttk.Button(btn_frame, text="添加", command=self.add_item).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="删除", command=self.delete_item).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="保存所有", command=self.save_all).pack(fill=tk.X, pady=2)

        # 初始化列表
        for key in self.paramMap:
            self.listbox.insert(tk.END, key)

        # ===== 右侧面板：参数输入 =====
        right_frame = ttk.LabelFrame(main_frame, text="编辑配置项")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5,0), pady=0)
        right_frame.grid_columnconfigure(1, weight=1)

        # 表单输入
        fields = ['startCol', 'endCol', 'limitIndex']  # 字母
        num_fields = ['actionIndex', 'startRow', 'endRow', 'logicIndex']  # 数字

        # 配置名称
        ttk.Label(right_frame, text="配置名称:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.key_var = tk.StringVar()
        ttk.Entry(right_frame, textvariable=self.key_var).grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        row_idx = 1
        self.entries = {}
        all_fields = fields + num_fields
        for i, field in enumerate(all_fields):
            ttk.Label(right_frame, text=f"{field}:").grid(row=row_idx + i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(right_frame)
            entry.grid(row=row_idx + i, column=1, padx=5, pady=2, sticky="ew")
            self.entries[field] = entry

        # 保存按钮
        save_btn = ttk.Button(right_frame, text="保存当前", command=self.save_current)
        save_btn.grid(row=row_idx + len(all_fields), column=0, columnspan=2, pady=10)

        # 初始化显示第一个
        if self.listbox.size() > 0:
            self.listbox.selection_set(0)
            self.on_select(None)

    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        key = self.listbox.get(selection[0])
        self.load_item(key)

    def load_item(self, key):
        self.key_var.set(key)
        data = self.paramMap[key]
        for field in self.entries:
            self.entries[field].delete(0, tk.END)
            self.entries[field].insert(0, str(data.get(field, '')))

    def add_item(self):
        key = simpledialog.askstring("添加", "输入新配置名称:")
        if not key:
            return
        if key in self.paramMap:
            messagebox.showwarning("重复", f"已存在: {key}")
            return
        self.paramMap[key] = {
            'startCol': 'A', 'endCol': 'Z', 'actionIndex': 1,
            'startRow': 1, 'endRow': 100, 'logicIndex': 1, 'limitIndex': 'A'
        }
        self.listbox.insert(tk.END, key)
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(tk.END)
        self.on_select(None)

    def delete_item(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        key = self.listbox.get(selection[0])
        if messagebox.askyesno("确认", f"删除 {key}?"):
            del self.paramMap[key]
            self.listbox.delete(selection[0])
            if self.listbox.size() > 0:
                self.listbox.selection_set(0)
                self.on_select(None)

    def save_current(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        old_key = self.listbox.get(selection[0])
        new_key = self.key_var.get().strip()
        if not new_key:
            messagebox.showerror("错误", "配置名称不能为空")
            return

        data = {}
        for field in self.entries:
            value = self.entries[field].get().strip()
            if field in ['actionIndex', 'startRow', 'endRow', 'logicIndex']:
                try:
                    value = int(value)
                except ValueError:
                    messagebox.showerror("错误", f"{field} 必须是整数")
                    return
            data[field] = value

        # 如果 key 改变，删除旧的
        if old_key != new_key:
            del self.paramMap[old_key]
            self.listbox.delete(selection[0])
            self.listbox.insert(selection[0], new_key)

        self.paramMap[new_key] = data
        messagebox.showinfo("成功", "保存成功")

    def save_all(self):
        print("当前 paramMap:")
        print(json.dumps(self.paramMap, ensure_ascii=False, indent=2))

        config.getExcel(self.paramMap)
        messagebox.showinfo("生成互锁文件", "已生成interlock.xml")
        root.destroy()

# ===== 运行 =====
if __name__ == "__main__":
    root = tk.Tk()
    app = ParamMapEditor(root)
    root.mainloop()