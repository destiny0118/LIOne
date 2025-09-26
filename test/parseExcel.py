import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import os

def parse_excel_by_columns(file_path, output_widget, start_row, end_row, start_col, end_col):
    """
    读取 Excel 文件，按指定行列范围解析，输出每列中非空的行数据
    """
    try:
        # 读取 Excel 文件（不自动推断列名，保留原始数据）
        df = pd.read_excel(file_path, sheet_name=0, header=None,engine='openpyxl')  # 以纯数据方式读取

        output_widget.delete(1.0, tk.END)
        output_widget.insert(tk.END, f"文件: {os.path.basename(file_path)}\n")

        # 验证行列范围
        total_rows, total_cols = df.shape
        output_widget.insert(tk.END, f"原始数据维度: {total_rows} 行 × {total_cols} 列\n")

        # 转换行索引（用户输入从1开始，转为0开始）
        try:
            start_row_idx = max(0, int(start_row) - 1)
            end_row_idx = int(end_row) if end_row.strip() else total_rows
            end_row_idx = min(total_rows, end_row_idx)  # 不超过最大行数
        except ValueError:
            output_widget.insert(tk.END, "错误：起始行或结束行必须是整数。\n")
            return

        # 解析列：支持 A, B, C 或 0, 1, 2
        def col_to_idx(col_input, total_cols):
            col_input = col_input.strip().upper()
            if col_input.isdigit():
                idx = int(col_input)
                return idx if 0 <= idx < total_cols else None
            elif col_input.isalpha() and len(col_input) == 1:
                idx = ord(col_input) - ord('A')
                return idx if 0 <= idx < total_cols else None
            else:
                return None

        start_col_idx = col_to_idx(start_col, total_cols)
        end_col_idx = col_to_idx(end_col, total_cols)

        if start_col_idx is None:
            output_widget.insert(tk.END, f"错误：起始列 '{start_col}' 无效或超出范围。\n")
            return
        if end_col_idx is None:
            output_widget.insert(tk.END, f"错误：结束列 '{end_col}' 无效或超出范围。\n")
            return
        if start_col_idx > end_col_idx:
            output_widget.insert(tk.END, "错误：起始列不能大于结束列。\n")
            return

        # 截取指定区域
        df_slice = df.iloc[start_row_idx:end_row_idx, start_col_idx:end_col_idx + 1]

        output_widget.insert(tk.END, f"解析范围: 行 {start_row_idx+1} 到 {end_row_idx}, 列 {start_col_idx} 到 {end_col_idx}\n\n")

        if df_slice.empty:
            output_widget.insert(tk.END, "指定区域无数据。\n")
            return

        # 为列生成名称（原始列索引或字母）
        col_labels = []
        for col in df_slice.columns:
            letter = chr(ord('A') + (col % 26))  # 简单支持 A-Z
            col_labels.append(f"Col_{letter}(原{col})")
        df_slice.columns = col_labels

        # 按列输出非空值
        for col_name in df_slice.columns:
            non_empty = df_slice[col_name].dropna()
            if len(non_empty) == 0:
                output_widget.insert(tk.END, f"列: '{col_name}' -> 无非空数据\n\n")
            else:
                output_widget.insert(tk.END, f"列: '{col_name}' -> {len(non_empty)} 个非空值:\n")
                for orig_idx, value in non_empty.items():
                    actual_row = orig_idx + 1  # 转为1-based行号
                    output_widget.insert(tk.END, f"  行 {actual_row}: {value}\n")
                output_widget.insert(tk.END, "\n")

    except Exception as e:
        output_widget.insert(tk.END, f"解析出错: {str(e)}\n")


def select_file_and_parse(entry_start_row, entry_end_row, entry_start_col, entry_end_col, text_output):
    """
    选择文件并解析
    """
    file_path = filedialog.askopenfilename(
        title="选择 Excel 文件",
        filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
    )
    if not file_path:
        messagebox.showwarning("警告", "未选择文件。")
        return

    # 获取用户输入
    start_row = entry_start_row.get().strip()
    end_row = entry_end_row.get().strip()
    start_col = entry_start_col.get().strip()
    end_col = entry_end_col.get().strip()

    if not all([start_row, start_col, end_col]):
        messagebox.showwarning("警告", "请填写起始行、起始列和结束列。")
        return

    parse_excel_by_columns(file_path, text_output, start_row, end_row, start_col, end_col)


# 创建 UI
def create_ui():
    root = tk.Tk()
    root.title("Excel 按列解析工具（可指定行列范围）")
    root.geometry("900x700")

    # 标题
    tk.Label(root, text="Excel 按列解析工具", font=("Arial", 16, "bold")).pack(pady=10)
    tk.Label(root, text="指定行列范围，输出每列非空数据", font=("Arial", 10)).pack(pady=5)

    # 行列输入框架
    frame = tk.Frame(root)
    frame.pack(pady=10)

    tk.Label(frame, text="起始行（数字，如 1）:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
    entry_start_row = tk.Entry(frame, width=10)
    entry_start_row.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame, text="结束行（可选，默认到末尾）:").grid(row=0, column=2, padx=5, pady=5, sticky='e')
    entry_end_row = tk.Entry(frame, width=10)
    entry_end_row.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame, text="起始列（A 或 0）:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
    entry_start_col = tk.Entry(frame, width=10)
    entry_start_col.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame, text="结束列（A 或 0）:").grid(row=1, column=2, padx=5, pady=5, sticky='e')
    entry_end_col = tk.Entry(frame, width=10)
    entry_end_col.grid(row=1, column=3, padx=5, pady=5)

    # 设置默认值（可选）
    entry_start_row.insert(0, "1")
    entry_start_col.insert(0, "A")
    entry_end_col.insert(0, "C")

    # 按钮
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)

    parse_button = tk.Button(
        button_frame,
        text="选择文件并解析",
        command=lambda: select_file_and_parse(
            entry_start_row, entry_end_row, entry_start_col, entry_end_col, text_output
        ),
        font=("Arial", 12),
        bg="#4CAF50",
        fg="white"
    )
    parse_button.pack(side="left", padx=10)

    clear_button = tk.Button(
        button_frame,
        text="清空结果",
        command=lambda: text_output.delete(1.0, tk.END),
        font=("Arial", 12),
        bg="#FF9800",
        fg="white"
    )
    clear_button.pack(side="left", padx=10)

    # 输出框
    text_output = scrolledtext.ScrolledText(
        root,
        wrap=tk.WORD,
        font=("Consolas", 10),
        bg="#f4f4f4",
        fg="#000"
    )
    text_output.pack(expand=True, fill='both', padx=20, pady=10)

    # 退出按钮
    tk.Button(root, text="退出", command=root.quit, font=("Arial", 10), bg="#f44336", fg="white").pack(pady=5)

    root.mainloop()


if __name__ == "__main__":
    create_ui()