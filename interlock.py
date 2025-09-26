# 解析excel文档
'''
互锁开始、结束位置、logic位置
'''

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import os

def parse_excel_by_columns(file_path, output_widget):
    """
    读取 Excel 文件，按列解析，输出每列中非空的行数据
    """
    try:
        # 读取 Excel 文件
        df = pd.read_excel(file_path, sheet_name=0)  # 默认读取第一个 sheet

        output_widget.delete(1.0, tk.END)  # 清空输出框
        output_widget.insert(tk.END, f"文件: {os.path.basename(file_path)}\n")
        output_widget.insert(tk.END, f"数据维度: {df.shape[0]} 行 × {df.shape[1]} 列\n\n")

        if df.empty:
            output_widget.insert(tk.END, "表格为空。\n")
            return

        # 遍历每一列
        for col in df.columns:
            non_empty_values = df[col].dropna()  # 删除空值
            if len(non_empty_values) == 0:
                output_widget.insert(tk.END, f"列: '{col}' -> 无非空数据\n\n")
            else:
                output_widget.insert(tk.END, f"列: '{col}' -> 共 {len(non_empty_values)} 个非空值:\n")
                for idx, value in non_empty_values.items():
                    output_widget.insert(tk.END, f"  行 {idx + 1}: {value}\n")
                output_widget.insert(tk.END, "\n")  # 列之间空行分隔

    except Exception as e:
        output_widget.delete(1.0, tk.END)
        output_widget.insert(tk.END, f"读取文件时出错:\n{str(e)}")

def select_file_and_parse(output_widget):
    """
    打开文件选择对话框，并解析选中的 Excel 文件
    """
    file_path = filedialog.askopenfilename(
        title="选择 Excel 文件",
        filetypes=[
            ("Excel files", "*.xlsx *.xls"),
            ("All files", "*.*")
        ]
    )
    if file_path:
        parse_excel_by_columns(file_path, output_widget)
    else:
        messagebox.showwarning("警告", "未选择任何文件。")

# 创建主窗口
def create_ui():
    root = tk.Tk()
    root.title("Excel 按列解析工具")
    root.geometry("800x600")

    # 标题标签
    label = tk.Label(root, text="选择 Excel 文件，按列解析非空行数据", font=("Arial", 14))
    label.pack(pady=10)

    # 选择文件按钮
    button = tk.Button(
        root,
        text="选择 Excel 文件",
        command=lambda: select_file_and_parse(text_output),
        font=("Arial", 12),
        bg="#4CAF50",
        fg="white"
    )
    button.pack(pady=10)

    # 输出文本框（带滚动条）
    text_output = scrolledtext.ScrolledText(
        root,
        wrap=tk.WORD,
        font=("Consolas", 10),
        bg="#f4f4f4",
        fg="#000"
    )
    text_output.pack(expand=True, fill='both', padx=20, pady=10)

    # 退出按钮
    exit_button = tk.Button(root, text="退出", command=root.quit, font=("Arial", 10), bg="#f44336", fg="white")
    exit_button.pack(pady=5)

    root.mainloop()

# 主程序入口
if __name__ == "__main__":
    create_ui()