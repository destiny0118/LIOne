from collections import OrderedDict

import pandas as pd
import requests
from io import BytesIO
import xml.etree.ElementTree as ET
from xml.dom import minidom
from utils.nameStandardization import clean_signal_name
from utils.xmlUtils import *
import re
from parseDevice import *


LI_IOValve_node=[]
LI_Rotary4Valve_node={}
LI_Rotary5Valve_node={}

'''
DI_node记录DI相关信息，key为标准名称，移除DI_以及后面的_bit0/1/2
key:{
    DIList:[]
    'desc':
}

DO_node记录DO相关信息，key为标准名称，记录DI和DO点位，并移除DI_node的相同node
key:{
    DIList:[],
    DOList:[],
    ‘desc':
}
'''
DI_node=OrderedDict()
DO_node=OrderedDict()
def parseExcel(excel_data_in_memory, paramMap,IO_List):
    for io_type in IO_List:
        for io_sheet in IO_List[io_type]:
            df = pd.read_excel(excel_data_in_memory, sheet_name=io_sheet, skiprows=paramMap[io_type]['start_row'] - 2,
                               engine='openpyxl')

            for _, row in df.iterrows():
                name = row.iloc[paramMap[io_type]['Name']]
                addr = row.iloc[paramMap[io_type]['Addr']]
                description = row.iloc[paramMap[io_type]['Description']]

                if str(addr) in ('', 'nan', 'NaN', 'N/A', 'none'):
                    continue

                if str(name) in ('nan', 'NaN', 'N/A') or str(name).lower() == 'spare' or str(name).lower() == 'sapre':
                    # 空行跳过处理
                    continue
                    # row_to_xml_item(root, index, '', index, addr, '')
                else:
                    description= '' if str(description) in ('', 'nan', 'NaN', 'N/A', 'none') else description

                    #标准名称，移除前缀和后缀_bit，作为唯一标识
                    symbol_name=remove_bit_suffix(remove_prefix(name))
                    #移除SW1,SW2标识
                    symbol_name=remove_SW(symbol_name)

                    # Name格式化
                    name = clean_signal_name(name)
                    # Desc格式化
                    description = description.replace('\n', '').replace('\r', '')

                    # 解析DI表时，需判断阀门是否已出现在DO_node中
                    if io_type == 'DI':
                        if symbol_name in DO_node.keys():
                            DO_node.setdefault(symbol_name,{}).setdefault('DI_List', []).append(name)
                            desc = DO_node.get('desc', None)
                            if (desc is None or desc=='') and description != '':
                                DO_node[symbol_name]['desc']=description
                        else:
                            DI_node.setdefault(symbol_name, {}).setdefault('DI_List', []).append(name)
                            DI_node[symbol_name]['desc']=description
                    else:
                        DO_node.setdefault(symbol_name, {}).setdefault('DO_List', []).append(name)
                        desc = DO_node.get('desc', None)
                        if (desc is None or desc == '') and description != '':
                            DO_node[symbol_name]['desc'] = description
                    #
                    # flag=name.split('_')[1][0] #标识字母
                    #
                    # if flag.upper() == 'W':
                    #     LI_IOValve_node.append({'port':name,'description':description})
                    # else :
                    #     mark_name=name.split('_')[1]
                    #     if mark_name[0:2].upper() == 'S4':
                    #         if mark_name in LI_Rotary4Valve_node:
                    #             LI_Rotary4Valve_node[mark_name]['port'].append(name)
                    #             if LI_Rotary4Valve_node[mark_name]['description'] == '':
                    #                 LI_Rotary4Valve_node[mark_name]['description']=description
                    #         else:
                    #             LI_Rotary4Valve_node[mark_name] = {
                    #                 'port':[name],
                    #                 'description':description
                    #             }
                    #     elif mark_name[0:2].upper() == 'S5':
                    #         if mark_name in LI_Rotary5Valve_node:
                    #             LI_Rotary5Valve_node[mark_name]['port'].append(name)
                    #             if LI_Rotary5Valve_node[mark_name]['description'] == '':
                    #                 LI_Rotary5Valve_node[mark_name]['description'] = description
                    #         else:
                    #             LI_Rotary5Valve_node[mark_name] = {
                    #                 'port': [name],
                    #                 'description': description
                    #             }


        # #解析DO阀门
        # parseDOValve(root)
        #
        # #解析DI传感器
        # parseDISensor(root)·
        #
        #
        # parseSingleportValve(root)
        #
        # parseMultiportValve(root)

    root=parseDevice(DI_node, DO_node)
    # 美化并保存 XML
    xml_string = prettify_xml(root)
    with open("../DeviceModelCluster.xml", 'w', encoding='utf-8') as f:
        f.write(xml_string)

    print(f"✅ XML 文件已生成: output_file")
    return xml_string

#任意位置出现的
def remove_SW(name):
    return re.sub(r'_SW\d+', '', name)

def remove_prefix(name):
    return re.sub(r'^(DI_|DO_)','',name)

#以_bit加数字结尾
def remove_bit_suffix(name):
    return re.sub(r'_bit\d+$','',name)


def getExcel(url,paramMap,IO_List):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    # 📥 发起 GET 请求下载文件
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

    # 🧠 将二进制内容加载到内存（BytesIO）
    excel_data_in_memory = BytesIO(response.content)
    # 解析Excel，分别读取DI，DO,AI,AO表  paramMap：映射表，不同参数所在位置
    parseExcel(excel_data_in_memory, paramMap,IO_List)


if __name__ == '__main__':
    paramMap = {
        'DI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'DO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'AI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'AO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    }
    IO_List = OrderedDict()
    IO_List['DO'] = ["DO_LA", "DO_LT"]
    IO_List['DI'] = ["DI_LA", "DI_LT"]
    # IO_List['AI'] = ["AI"]
    # IO_List['AO'] = ["AO"]

    # url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

    # url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=b3b07016b09e4307b613ec348f862a24_1_1000757_app1&path_type=ent&from=&neid=30620652&rev=&aid=1&uid=1000757&nsid=1"

    # url = "https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=d38f0cd797224544bcd949a8e357fbff_1_1000757_app1&path_type=self&from=1000757&neid=33367651&rev&aid=1&uid=1000757&nsid=759"

    url = "https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=3e34d90977544eb6ae9d6afed789af13_1_1000757_app1&path_type=self&from=1000757&neid=33367651&rev&aid=1&uid=1000757&nsid=759"

    getExcel(url, paramMap,IO_List)
