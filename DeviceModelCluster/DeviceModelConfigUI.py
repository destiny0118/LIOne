import tkinter as tk
import DeviceModelConfig as ioc

# 初始 paramMap 数据
paramMap = {
    'DI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    'DO':{'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    'AI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    'AO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
}

# 创建主窗口
root = tk.Tk()
root.title("IO点位参数配置")
root.geometry("700x600")
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)

# 存储变量的字典
entries = {}

# 标题
tk.Label(root, text="参数配置", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=15)

# -----------------------------
# 左栏：输出信号 (DI, AI)
# -----------------------------
frame_left = tk.LabelFrame(root, text="输出信号 (DI, AI)", padx=10, pady=10, font=("Arial", 12))
frame_left.grid(row=1, column=0, padx=15, pady=10, sticky='nsew')
frame_left.columnconfigure(1, weight=1)

left_row = 0
for module in ['DI', 'AI']:
    tk.Label(frame_left, text=f"{module} 参数:", font=("Arial", 10, "bold")).grid(
        row=left_row, column=0, columnspan=2, sticky='w', pady=(5, 2))
    left_row += 1

    entries[module] = {}
    for key in ['Name', 'Addr', 'Description', 'start_row']:
        tk.Label(frame_left, text=key, width=12, anchor='e').grid(row=left_row, column=0, padx=5, pady=2)
        var = tk.IntVar(value=paramMap[module][key])
        entries[module][key] = var
        tk.Entry(frame_left, textvariable=var, width=10).grid(row=left_row, column=1, padx=5, pady=2)
        left_row += 1
    left_row += 1  # 模块之间空一行

# -----------------------------
# 右栏：输入信号 (DO, AO)
# -----------------------------
frame_right = tk.LabelFrame(root, text="输入信号 (DO, AO)", padx=10, pady=10, font=("Arial", 12))
frame_right.grid(row=1, column=1, padx=15, pady=10, sticky='nsew')
frame_right.columnconfigure(1, weight=1)

right_row = 0
for module in ['DO', 'AO']:
    tk.Label(frame_right, text=f"{module} 参数:", font=("Arial", 10, "bold")).grid(
        row=right_row, column=0, columnspan=2, sticky='w', pady=(5, 2))
    right_row += 1

    entries[module] = {}
    for key in ['Name', 'Addr', 'Description', 'start_row']:
        tk.Label(frame_right, text=key, width=12, anchor='e').grid(row=right_row, column=0, padx=5, pady=2)
        var = tk.IntVar(value=paramMap[module][key])

        entries[module][key] = var
        tk.Entry(frame_right, textvariable=var, width=10).grid(row=right_row, column=1, padx=5, pady=2)
        right_row += 1
    right_row += 1  # 模块之间空一行

# -----------------------------
# URL 输入框（居中跨两栏）
# -----------------------------
tk.Label(root, text="URL 地址:", font=("Arial", 10)).grid(row=2, column=0, sticky='e', padx=10, pady=(10, 5))
# url_var = tk.StringVar(value="https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true")
url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=e074b431cb4a423fad3ba5f39f0ae5d6_1_1000757_app1&path_type=ent&from=1&neid=30620652&rev&aid=1&uid=1000757&nsid=1"
url_var = tk.StringVar(value=url)


url_entry = tk.Entry(root, textvariable=url_var, width=50)
url_entry.grid(row=2, column=1, padx=10, pady=(10, 5), sticky='w')


# -----------------------------
# 保存按钮
# -----------------------------
def on_save():
    updated_paramMap = {}
    for module in entries:
        updated_paramMap[module] = {k: v.get() for k, v in entries[module].items()}

    url = url_var.get().strip()

    print("\n[配置已保存]")
    print("更新的 paramMap:")
    for mod, params in updated_paramMap.items():
        print(f"  {mod}: {params}")
    print(f"URL: {url}")

    ioc.getExcel(url, updated_paramMap)


tk.Button(root, text="保存配置", command=on_save, bg="steelblue", fg="white", width=20, font=("Arial", 10)).grid(
    row=3, column=0, columnspan=2, pady=20)

# 运行主循环
root.mainloop()