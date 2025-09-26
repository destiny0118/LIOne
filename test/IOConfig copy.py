import pandas as pd
import requests
from io import BytesIO
'''
IO点位文件解析
index,name,bufferOffset,Addr,Description
'''
def row_to_xml_item(Index, Name, BufferOffset, Addr, Description):
    """
    将五个字段转换为 DI_ITEM XML 字符串。

    参数:
        Index (int or str): 索引编号
        Name (str): 变量名称
        BufferOffset (int or str): 缓冲区偏移
        Addr (str): 地址标识（如 DI2_1）
        Description (str): 描述信息

    返回:
        str: 格式化的 XML 字符串
    """
    #Name格式化

    #Addr格式化

    xml_str=(
        f'<DI_ITEM Index="{Index}" '
        f'Name="{Name}" '
        f'BufferOffset="{BufferOffset}" '
        f'Addr="{Addr}" '
        f'Description="{Description}"/>'
    )
    return xml_str 

'''
解析Excel，分别读取DI，DO,AI,AO表
paramMap：映射表，不同参数所在位置
'''
IO_List=['DI','DO','AI','AO']
XML_ROOT_TAGS={
    'DI':["<Dig_In>","</Dig_In>"],
    'DO':["<Dig_Out>","</Dig_Out>"],
    'AI':["<Ana_In>","</Ana_In>"],
    'AO':["<Ana_Out>","</Ana_Out>"]
}
def parseExcel(excel_data_in_memory,paramMap,start_row):
    #解析DI,DO,AI,AO
    for sheet_name in IO_List:
         df = pd.read_excel(excel_data_in_memory,sheet_name=sheet_name,skiprows=start_row-4,engine='openpyxl')
         index=0
         xml_lines=[]
         xml_lines.append(XML_ROOT_TAGS[sheet_name][0])
         for _,row in df.iterrows():
             name=row.iloc[paramMap['Name']]
             addr=row.iloc[paramMap['Addr']]
             description=row.iloc[paramMap['Description']]
             if not name or name=='spare':
                xml_str=row_to_xml_item(index,'',index,addr,'')
             else:
                xml_str=row_to_xml_item(index,name,index,addr,description)
             index+=1
             xml_lines.append(xml_str)
             xml_lines.append(XML_ROOT_TAGS[sheet_name][1])
             print(xml_str)


def getExcel():
    url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        # 📥 发起 GET 请求下载文件
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

        # 🧠 将二进制内容加载到内存（BytesIO）
        excel_data_in_memory = BytesIO(response.content)


        paramMap={
            'Index':0,
            'Name':3,
            'BufferOffset':2,
            'Addr':2,
            'Description':4
        }

        parseExcel(excel_data_in_memory,paramMap,2)
    
    except requests.exceptions.Timeout:
        print("❌ 请求超时，请检查链接或网络")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP 错误：{e}")
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败：{e}")
    except Exception as e:
        print(f"❌ 读取 Excel 失败：{e}")


if __name__ == '__main__':
    getExcel()