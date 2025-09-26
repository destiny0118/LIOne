import pandas as pd

# 读取 Excel 文件
file_path = 'C:\Users\L0871\Downloads\IO.xlsx'  # 替换为你的文件路径
sheet_name = 'Sheet1'         # 可选：指定工作表名称，或用索引 0

# 自动判断引擎（.xlsx -> openpyxl, .xls -> xlrd）
try:
    df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
except ValueError:  # 可能是 .xls 文件
    df = pd.read_excel(file_path, sheet_name=sheet_name, engine='xlrd')

# 显示所有行（防止省略）
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

# 打印数据
print(df)