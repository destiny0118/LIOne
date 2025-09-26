import pandas as pd
import requests
from io import BytesIO

# 🔗 替换为你的 Excel 文件的直链（如 GitHub、Google Sheets 导出链接等）
url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

# url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=cf637fb7570545b58cf27ce42e183ff2_1_1000757_app1&path_type=ent&from=&neid=30620652&rev&aid=1&uid=1000757&nsid=1"

# url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=cf637fb7570545b58cf27ce42e183ff2_1_1000757_app1&path_type=self&from=1000757&neid=33210196&rev&aid=1&uid=1000757&nsid=759"
# url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=cf637fb7570545b58cf27ce42e183ff2_1_1000757_app1&path_type=ent&from=&neid=30272598&rev&aid=1&uid=1000757&nsid=1"

url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=cf637fb7570545b58cf27ce42e183ff2_1_1000757_app1&path_type=ent&from=1&neid=30620652&rev&aid=1&uid=1000757&nsid=1"
# 可选：设置请求头，模拟浏览器访问（防止某些网站拒绝）
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}


# 📥 发起 GET 请求下载文件
response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

# 🧠 将二进制内容加载到内存（BytesIO）
excel_data_in_memory = BytesIO(response.content)

sheet_name = 'DI'         # 可选：指定工作表名称，或用索引 0
# 📊 使用 pandas 读取 Excel（无需保存到硬盘）
df = pd.read_excel(excel_data_in_memory,sheet_name=sheet_name, engine='openpyxl')
print(df.head())
print(df.dtypes)
# 设置显示选项，防止截断
pd.set_option('display.max_colwidth', None)  # None 表示不限制列宽（或设为 -1，pandas >= 1.0）
pd.set_option('display.width', None)         # 自动换行
pd.set_option('display.max_rows', None)      # 可选：不限制显示行数
pd.set_option('display.max_columns', None)   # 可选：不限制显示列数
# 🖼️ 显示前 5 行数据
print("✅ 成功读取 Excel 文件！前 5 行数据如下：")
print(df.head(20))

# 获取第8行（索引7），所有列
row_8 = df.iloc[10]
print("第8行完整数据：")
print(row_8)

# 🔍 可选：显示更多统计信息
print(f"\n📊 数据形状：{df.shape}")
print("列名：", df.columns.tolist())

# 更详细信息
print("\n📋 数据概览：")
print(df.info())

