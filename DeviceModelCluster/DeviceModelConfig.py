import pandas as pd
import requests
from io import BytesIO
import xml.etree.ElementTree as ET
from xml.dom import minidom
from utils.nameStandardization import clean_signal_name
from utils.xmlUtils import *
import re

def row_to_singlePort_xml_item(parent_element, name, description):
    element = ET.SubElement(parent_element, 'LI_IOValve')
    ID = name.split('_',1)[1]
    element.set("ID", ID)     #名称移除前缀
    element.set("Module", "PM")
    element.set("Display", description)
    element.set("SchematicID", "")
    element.set("unit", "")
    element.set("isNc","true")
    element.set("DefaultSts","")
    element.set("Timeout","2")
    element.set("DOOpen",name)
    element.set("DICloseSensor","")
    element.set("DIOpenSensor", "")

'''
多通阀处理：四通阀、五通阀
name: 阀门标准名称 DO_S4A_1_LA DO_S4A_2_LA 两个点位构成四通阀，标准名称S4A
'''
def row_to_multiPort_xml_item(parent_element, name,ports, description):
    element = ET.SubElement(parent_element,"LI_Rotary4Valve" if parent_element.tag == "LI_Rotary4Valves" else
                         "LI_Rotary5Valve" )
    element.set("ID", name)     #名称移除前缀
    element.set("Module", "PM")
    element.set("Display", description)
    element.set("SchematicID", "")
    element.set("unit", "")
    element.set("isNc","true")
    element.set("DefaultSts","")
    element.set("ScTimeout","2")
    element.set("DOChannel1",'' if len(ports)<1 else ports[0])
    element.set("DIChannel1Sensor","")
    element.set("DOChannel2", '' if len(ports) < 2 else ports[1])
    element.set("DIChannel2Sensor", "")
    if parent_element.tag == "LI_Rotary5Valve":
        element.set("DOChannel3", '' if len(ports) < 3 else ports[2])
        element.set("DIChannel3Sensor", "")



LI_IOValve_node=[]
LI_Rotary4Valve_node={}
LI_Rotary5Valve_node={}
'''
解析多通阀
'''
def parseMultiportValve(root):
    LI_Rotary4Valves=ET.SubElement(root, "LI_Rotary4Valves")
    LI_Rotary4Valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
    LI_Rotary4Valves.set("ClassType","LIFramework.EquipmentLibrary.Unit.LI_Rotary4Valve")
    for key,val in LI_Rotary4Valve_node.items():
        #每个node是一个字典,其中port是一个列表，descritpion是字符串描述
        row_to_multiPort_xml_item(LI_Rotary4Valves,key,val['port'],val['description'])

    LI_Rotary5Valves = ET.SubElement(root, "LI_Rotary5Valves")
    LI_Rotary5Valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
    LI_Rotary5Valves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_Rotary5Valve")
    for key, val in LI_Rotary5Valve_node.items():
        # 每个node是一个字典,其中port是一个列表，descritpion是字符串描述
        row_to_multiPort_xml_item(LI_Rotary5Valves, key, val['port'], val['description'])


'''
解析单个DO阀门
'''
def parseSingleportValve(root):
    LI_IOValves=ET.SubElement(root, "LI_IOValves")
    LI_IOValves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
    LI_IOValves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_IOValve")
    for node in LI_IOValve_node:
        row_to_singlePort_xml_item(LI_IOValves, node["port"], node["description"])



def parseExcel(excel_data_in_memory, paramMap,IO_List):
    # 解析DI,DO,AI,AO
    root = ET.Element('DeviceModelDefine')
    root.set('ModelType', 'Cluster')

    for io_type in IO_List:
        df = pd.read_excel(excel_data_in_memory, sheet_name=io_type, skiprows=paramMap[io_type]['start_row'] - 2,
                           engine='openpyxl')

        for _, row in df.iterrows():
            name = row.iloc[paramMap[io_type]['Name']]
            addr = row.iloc[paramMap[io_type]['Addr']]
            description = row.iloc[paramMap[io_type]['Description']]

            # Name格式化
            name = clean_signal_name(name)
            # Desc格式化
            description = description.replace('\n', '').replace('\r', '')

            if str(addr) in ('', 'nan', 'NaN', 'N/A', 'none'):
                continue

            if str(name) in ('nan', 'NaN', 'N/A') or str(name).lower() == 'spare' or str(name).lower() == 'sapre':
                # 空行跳过处理
                continue
                # row_to_xml_item(root, index, '', index, addr, '')
            else:
                description= '' if str(description) in ('', 'nan', 'NaN', 'N/A', 'none') else description
                flag=name.split('_')[1][0] #标识字母

                if flag.upper() == 'W':
                    LI_IOValve_node.append({'port':name,'description':description})
                else :
                    mark_name=name.split('_')[1]
                    if mark_name[0:2].upper() == 'S4':
                        if mark_name in LI_Rotary4Valve_node:
                            LI_Rotary4Valve_node[mark_name]['port'].append(name)
                            if LI_Rotary4Valve_node[mark_name]['description'] == '':
                                LI_Rotary4Valve_node[mark_name]['description']=description
                        else:
                            LI_Rotary4Valve_node[mark_name] = {
                                'port':[name],
                                'description':description
                            }
                    elif mark_name[0:2].upper() == 'S5':
                        if mark_name in LI_Rotary5Valve_node:
                            LI_Rotary5Valve_node[mark_name]['port'].append(name)
                            if LI_Rotary5Valve_node[mark_name]['description'] == '':
                                LI_Rotary5Valve_node[mark_name]['description'] = description
                        else:
                            LI_Rotary5Valve_node[mark_name] = {
                                'port': [name],
                                'description': description
                            }

        parseSingleportValve(root)

        parseMultiportValve(root)

    # 美化并保存 XML
    xml_string = prettify_xml(root)
    with open("../DeviceModelCluster.xml", 'w', encoding='utf-8') as f:
        f.write(xml_string)

    print(f"✅ XML 文件已生成: output_file")
    return xml_string


def getExcel(url,paramMap):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    # 📥 发起 GET 请求下载文件
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

    # 🧠 将二进制内容加载到内存（BytesIO）
    excel_data_in_memory = BytesIO(response.content)
    # 解析Excel，分别读取DI，DO,AI,AO表  paramMap：映射表，不同参数所在位置
    IO_List = ['DO']
    parseExcel(excel_data_in_memory, paramMap,IO_List)


if __name__ == '__main__':
    paramMap = {
        'DI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'DO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'AI': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
        'AO': {'Name': 3, 'Addr': 2, 'Description': 4, 'start_row': 4},
    }
    # url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

    url="https://pan.leuven-instruments.com:8884/v2/files/databox/?X-LENOVO-SESS-ID=b3b07016b09e4307b613ec348f862a24_1_1000757_app1&path_type=ent&from=&neid=30620652&rev=&aid=1&uid=1000757&nsid=1"
    getExcel(url, paramMap)
