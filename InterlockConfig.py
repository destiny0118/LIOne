import pandas as pd
import requests
from io import BytesIO
from xml.dom import minidom

from sympy import limit

import StandardizeExpr as std
import xml.etree.ElementTree as ET

'''
互锁文件生成
'''
InterLock_List=['普通PLC互锁']
# 解析excel互锁文件，
def parseInterlock(excel_data_in_memory,paramMap):
    interlock = ET.Element('Interlock')
    interlock.set('xmlns:xsi','http://www.w3.org/2001/XMLSchema-instance')
    interlock.set('xmlns:xsd','http://www.w3.org/2001/XMLSchema')
    for sheet in paramMap.keys():
        df = pd.read_excel(excel_data_in_memory, sheet_name=sheet,engine='openpyxl')
        # row=df.iloc[1][3]
        # print(row)
        # print(" ".join(str(x) for x in row.values))

        for col in range(ord(paramMap[sheet]['startCol'].upper())-ord('A'),ord(paramMap[sheet]['endCol'].upper())-ord('A')+1):
            # 获取每一列actionName名称
            actionName= df.iloc[paramMap[sheet]['actionIndex']-2,col]
            action=ET.SubElement(interlock, 'Action')
            action.set('do',actionName)
            action.set('value',"true")
            action.set('tip',actionName[3:].replace('_',' ')+" open failed")
            action.set("tip.zh-CN",'')
            action.set("tip.en-US",'')
            print("*****************",actionName,paramMap[sheet]['actionIndex']-2,col,"**************")
            # 记录当前列的所有限制条件标志
            flag2IO={}
            for row in range(paramMap[sheet]['startRow']-2,paramMap[sheet]['endRow']-2):
                flag=df.iloc[row,col]
                if str(flag) not in ('nan', 'NaN', 'N/A'):
                    limitName=df.iloc[row,ord(paramMap[sheet]['limitIndex'].upper())-ord('A')]
                    limitName=limitName.strip().replace('-','_')
                    flag2IO[flag.replace('!','')]=limitName
            # 解析logic
            logic = df.iloc[paramMap[sheet]['logicIndex'] - 2,col]
            logic = logic.replace('！', '!')
            try:
                # logic标准化，统一与或非表达
                logic=std.standardize_boolean_expr(logic)

                # logic标准化，转化为和之积形式
                logic=std.expression_to_pos(logic)

                # 进行flag分组
                groups=std.parse_pos_expression(logic)
            except:
                print(actionName+"解析失败")
            

            # 解析构建limit条件
            id=0
            for group in groups:
                #同一组具有同一id
                for flag,value in group.items():
                    limit=ET.SubElement(action, 'Limit')
                    limit.set('di',flag2IO[flag])
                    limit.set('value', 'true' if value==1  else 'false')
                    limit.set('tip',flag2IO[flag]+" fails condition check")
                    limit.set("tip.zh-CN", '')
                    limit.set("tip.en-US", '')
                    if len(group) > 1:
                        limit.set('group',str(id))
                if len(group) > 1:
                    id+=1
    return interlock


def prettify_xml(element):
    """返回美化后的 XML 字符串（带缩进）"""
    rough_string = ET.tostring(element, encoding='utf-8', xml_declaration=False)
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ", encoding="utf-8").decode('utf-8')





def getExcel(paramMap):
    url = "https://pan.leuven-instruments.com:8884/v2/delivery/data/70fc67f5b1414c25bbe9748f46663915/?LBC=app1&token=&aid=1&neid=30272598&nsid=1&X-LENOVO-SESS-ID=6fc9ca0e47ad4757b8e77c7a29a74667_1_1000757_app1&rec_log=true"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    # 📥 发起 GET 请求下载文件
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # 检查 HTTP 错误（如 404、500）

    # 🧠 将二进制内容加载到内存（BytesIO）
    excel_data_in_memory = BytesIO(response.content)

    # paramMap = {
    #     '普通PLC互锁':{'startCol':'D','endCol':'X','actionIndex':3,'startRow':5,'endRow':80,'logicIndex':83,'limitIndex':'B'}
    # #     '安全PLC互锁':{'startCol':'D','endCol':'X','actionIndex':3,'startRow':5,'endRow':80,'logicIndex':83,'limitIndex':'B'},
    # #     '普通PLC-气柜互锁':{'startCol':'D','endCol':'X','actionIndex':3,'startRow':5,'endRow':80,'logicIndex':83,'limitIndex':'B'}
    # }

    interlock=parseInterlock(excel_data_in_memory, paramMap)

    # 美化并保存 XML
    xml_string = prettify_xml(interlock)
    with open("interlock.xml", 'w', encoding='utf-8') as f:
        f.write(xml_string)

    print(f"✅ XML 文件已生成: output_file")
    return xml_string

if __name__ == '__main__':
    getExcel()