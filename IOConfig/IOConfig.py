import numpy as np
import pandas as pd
import requests
from io import BytesIO
import xml.etree.ElementTree as ET
from xml.dom import minidom
import re
import math

'''
IO点位文件解析
index,name,bufferOffset,Addr,Description
'''
# 定义每种 IO 类型对应的 XML 根标签
XML_ROOT_TAGS = {
    'DI': "Dig_In",
    'DO': "Dig_Out",
    'AI': "Ana_In",
    'AO': "Ana_Out"
}


def clean_signal_name(name):
    """
    清理信号名称：
    - 去除首尾空白
    - 将所有中间的空白字符（多个空格、tab等）替换为 '_'
    - 将 '-' 替换为 '_'
    - 合并多个连续下划线为一个
    """
    # 1. 去除首尾空白
    name = name.strip()

    # 2. 将所有空白字符（包括多个空格、\t、\n等）替换为 '_'
    name = re.sub(r'\s+', '_', name)

    # 3. 将 '-' 替换为 '_'
    name = name.replace('-', '_')

    # 4. 可选：避免出现多个连续下划线（如 __）
    name = re.sub(r'_+', '_', name)

    return name

def row_to_xml_item(parent_element, index, name, buffer_offset, addr, description):
    """
    创建 <DI_ITEM> 或类似子元素并添加到父节点
    """
    element = ET.Element("DI_ITEM" if parent_element.tag == "Dig_In" else
                         "DO_ITEM" if parent_element.tag == "Dig_Out" else
                         "AI_ITEM" if parent_element.tag == "Ana_In" else
                         "AO_ITEM")
    element.set("Index", str(index))
    element.set("Name", name or "")
    element.set("BufferOffset", str(buffer_offset))
    element.set("Addr", addr or "")
    element.set("Description", description or "")
    parent_element.append(element)
    return element


def prettify_xml(element):
    """返回美化后的 XML 字符串（带缩进）"""
    rough_string = ET.tostring(element, encoding='utf-8', xml_declaration=False)
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ", encoding="utf-8").decode('utf-8')


'''
解析Excel，分别读取DI，DO,AI,AO表
paramMap：映射表，不同参数所在位置
'''
IO_List = ['DI','DO','AO']


def parseExcel(excel_data_in_memory, paramMap):
    # 解析DI,DO,AI,AO
    # parent = ET.Element('xml')
    # 创建根元素 IO_DEFINE
    io_define = ET.Element('IO_DEFINE')
    io_define.set('xmlns:xsi', 'http://www.w3.org/2001/XMLSchema-instance')
    io_define.set('xmlns:xsd', 'http://www.w3.org/2001/XMLSchema')
    
    for io_type in IO_List:
        df = pd.read_excel(excel_data_in_memory, sheet_name=io_type, skiprows=paramMap[io_type]['start_row'] - 2,
                           engine='openpyxl')
        index = 0

        # <Dig_In> </Dig_In>
        root_tag = XML_ROOT_TAGS[io_type]
        root = ET.SubElement(io_define,root_tag)

        for _, row in df.iterrows():
            name = row.iloc[paramMap[io_type]['Name']]
            addr = row.iloc[paramMap[io_type]['Addr']]
            description = row.iloc[paramMap[io_type]['Description']]

            if str(addr) in ('', 'nan', 'NaN', 'N/A', 'none'):
                continue

            # print(" ".join(str(x) for x in row.values))
            if str(name) in ('nan', 'NaN', 'N/A') or str(name).lower() == 'spare' or str(name).lower() == 'sapre':
                # print(" ".join(str(x) for x in row.values))

                row_to_xml_item(root, index, '', index, addr, '')
            else:
                row_to_xml_item(root, index, name, index, addr, '' if str(description) in ('', 'nan', 'NaN', 'N/A', 'none') else description)
            index += 1

            # Name格式化
            name = clean_signal_name(name)

            # Addr格式化
            addr = clean_signal_name(addr)

            # Desc格式化
            description = description.replace('\n', '').replace('\r', '')



    # 美化并保存 XML
    xml_string = prettify_xml(io_define)
    with open("../_ioDefine.xml", 'w', encoding='utf-8') as f:
        f.write(xml_string)

    print(f"✅ XML 文件已生成: output_file")
    return xml_string


def getExcel(url,paramMap):
    # url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    # 📥 发起 GET 请求下载文件
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

    # 🧠 将二进制内容加载到内存（BytesIO）
    excel_data_in_memory = BytesIO(response.content)

    # paramMap = {
    #     'DI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    #     'DO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    #     'AI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    #     'AO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    # }

    parseExcel(excel_data_in_memory, paramMap)


if __name__ == '__main__':
    getExcel()
