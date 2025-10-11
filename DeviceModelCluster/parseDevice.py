import xml.etree.ElementTree as ET
from typing import OrderedDict

from sympy import roots

from DeviceModelCluster.DeviceModelConfig import DI_node

'''
根据条件生成阀门
'''
def parseDevice(DI_node,DO_node):
    # 解析DI,DO,AI,AO
    root = ET.Element('DeviceModelDefine')
    root.set('ModelType', 'Cluster')

    parseDINode(root,DI_node)

    parseDONode(root,DO_node)

    return root


def parseDINode(root,DI_node):
    LI_DISensors=ET.SubElement(root,'LI_DISensors')
    LI_DISensors.set('Assembly', 'MECF.Framework.RT.EquipmentLibrary')
    LI_DISensors.set('ClassType','LIFramework.EquipmentLibrary.Unit.LI_DISensor')
    for symbol_name,node in DI_node.items():
        if len(node['DI_List'])!=1:
            print(symbol_name+"包括多个DI点位，需要检查:",node)
            continue
        if '*' in symbol_name:
            DI_List=node['DI_List']
            for i in range(1,6):
                cur_name=symbol_name.replace('*',str(i))
                cur_List=[]
                for DI in DI_List:
                    cur_List.append(DI.replace('*',str(i)))
                node['DI_List']=cur_List  #更新DI_List
                parseLI_DISensor(LI_DISensors,cur_name,node)
        else:
            parseLI_DISensor(LI_DISensors,symbol_name,node)

def parseLI_DISensor(LI_DISensors,symbol_name,node):
    DI=node['DI_List'][0]
    element = ET.SubElement(LI_DISensors, 'LI_DISensor')
    element.set("ID", symbol_name)  # 名称移除前缀
    element.set("Module", "PM")
    element.set("Display", node['desc'])
    element.set("SchematicID", "")
    element.set("DIID",DI)
    element.set("TextOutTrigValue","true")
    element.set("AlarmText","")


def parseDONode(root,DO_node):
    '''
    对DO_node进行分组
    1个DO点位 <=2个DI点位  LI_IOValves
    2个DO点位 3个DI点位    LI_Rotary4Valves
    3个DO点位 3个DI点位    LI_Rotary5Valve
    '''
    LI_IOValves=OrderedDict()
    LI_Rotary2Valves = OrderedDict()
    LI_Rotary4Valves=OrderedDict()
    LI_Rotary5Valves=OrderedDict()

    for symbol_name,node in DO_node.items():
        do_cnt=len(node.get('DO_List',[]))
        di_cnt=len(node.get('DI_List',[]))
        if do_cnt==1 and di_cnt<=1:
            LI_IOValves[symbol_name]=node
        elif do_cnt==1 and di_cnt==2:
            LI_Rotary2Valves[symbol_name]=node
        elif do_cnt==2 and (di_cnt==3 or di_cnt==2):
            LI_Rotary4Valves[symbol_name]=node
        elif do_cnt==3 and di_cnt==3:
            LI_Rotary5Valves[symbol_name]=node
        else:
            print("parseDONode: "+symbol_name+"不满足条件",node)

    if len(LI_IOValves)>0:
        valves=ET.SubElement(root,'LI_IOValves')
        valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
        valves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_IOValve")
        for symbol_name,node in LI_IOValves.items():
            if '*' in symbol_name:
                DI_List = node.get('DI_List',[])
                DO_List = node['DO_List']
                for i in range(1, 6):
                    cur_name = symbol_name.replace('*', str(i))
                    di_List = []
                    do_List = []
                    for DI in DI_List:
                        di_List.append(DI.replace('*', str(i)))
                    for DO in DO_List:
                        do_List.append(DO.replace('*', str(i)))
                    node['DI_List']=di_List
                    node['DO_List']=do_List
                    parseLI_IOValve(valves, cur_name, node)
            else:
                parseLI_IOValve(valves, symbol_name, node)

    if len(LI_Rotary2Valves)>0:
        valves=ET.SubElement(root,'LI_Rotary2Valves')
        valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
        valves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_Rotary2Valve")
        for symbol_name,node in LI_Rotary2Valves.items():
            if '*' in symbol_name:
                DI_List = node.get('DI_List',[])
                DO_List = node['DO_List']
                for i in range(1, 6):
                    cur_name = symbol_name.replace('*', str(i))
                    di_List = []
                    do_List = []
                    for DI in DI_List:
                        di_List.append(DI.replace('*', str(i)))
                    for DO in DO_List:
                        do_List.append(DO.replace('*', str(i)))
                    node['DI_List']=di_List
                    node['DO_List']=do_List
                    parseLI_RotaryValves(valves, cur_name, node)
            else:
                parseLI_RotaryValves(valves, symbol_name, node)

    if len(LI_Rotary4Valves)>0:
        valves = ET.SubElement(root, "LI_Rotary4Valves")
        valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
        valves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_Rotary4Valve")
        for symbol_name,node in LI_Rotary4Valves.items():
            if '*' in symbol_name:
                DI_List = node['DI_List']
                DO_List = node['DO_List']
                for i in range(1, 6):
                    cur_name = symbol_name.replace('*', str(i))
                    di_List = []
                    do_List = []
                    for DI in DI_List:
                        di_List.append(DI.replace('*', str(i)))
                    for DO in DO_List:
                        do_List.append(DO.replace('*', str(i)))
                    node['DI_List']=di_List
                    node['DO_List']=do_List
                    parseLI_RotaryValves(valves, cur_name, node)
            else:
                parseLI_RotaryValves(valves,symbol_name,node)

    if len(LI_Rotary5Valves)>0:
        valves = ET.SubElement(root, "LI_Rotary5Valves")
        valves.set("Assembly", "MECF.Framework.RT.EquipmentLibrary")
        valves.set("ClassType", "LIFramework.EquipmentLibrary.Unit.LI_Rotary5Valve")
        for symbol_name,node in LI_Rotary5Valves.items():
            if '*' in symbol_name:
                DI_List = node['DI_List']
                DO_List = node['DO_List']
                for i in range(1, 6):
                    cur_name = symbol_name.replace('*', str(i))
                    di_List = []
                    do_List = []
                    for DI in DI_List:
                        di_List.append(DI.replace('*', str(i)))
                    for DO in DO_List:
                        do_List.append(DO.replace('*', str(i)))
                    node['DI_List']=di_List
                    node['DO_List']=do_List
                    parseLI_RotaryValves(valves, cur_name, node)
            else:
                parseLI_RotaryValves(valves,symbol_name,node)



def parseLI_IOValve(LI_IOValves,symbol_name,node):
    element = ET.SubElement(LI_IOValves, 'LI_IOValve')
    di_cnt=len(node.get('DI_List',[]))
    element.set("ID", symbol_name)  # 名称移除前缀
    element.set("Module", "PM")
    element.set("Display", node.get('desc',''))
    element.set("SchematicID", "")
    element.set("unit", "")
    element.set("isNc", "true")
    element.set("DefaultSts", "")
    element.set("Timeout", "2")
    element.set("DOOpen", node['DO_List'][0])
    element.set("DICloseSensor", "")
    element.set("DIOpenSensor", "" if di_cnt<1 else node['DI_List'][0])
    # element.set("DIOpenSensor2", "" if di_cnt<2 else node['DI_List'][1])


def parseLI_RotaryValves(LI_RotaryValves,symbol_name,node):
    tag=LI_RotaryValves.tag
    tag=tag[:len(tag)-1]
    element = ET.SubElement(LI_RotaryValves,  tag)
    do_cnt=len(node.get('DO_List',[]))
    di_cnt=len(node.get('DI_List',[]))
    element.set("ID", symbol_name)  # 名称移除前缀
    element.set("Module", "PM")
    element.set("Display", node.get('desc',''))
    element.set("SchematicID", "")
    element.set("unit", "")
    element.set("isNc", "true")
    element.set("DefaultSts", "")
    element.set("ScTimeout", "2")
    element.set("DOChannel1", node['DO_List'][0])
    element.set("DIChannel1Sensor", node['DI_List'][0])
    # 四通阀、五通阀有两个DO
    if LI_RotaryValves.tag == 'LI_Rotary5Valves' or LI_RotaryValves.tag == 'LI_Rotary4Valves':
        element.set("DOChannel2", node['DO_List'][1])
    element.set("DIChannel2Sensor", node['DI_List'][1])
    if LI_RotaryValves.tag == "LI_Rotary5Valves":
        element.set("DOChannel3", node['DO_List'][2])
    element.set("DIChannel3Sensor",'' if di_cnt<=2 else node['DI_List'][2])





# '''
# 解析多通阀
# '''
# def parseMultiportValve(root):
#
#     for key,val in LI_Rotary4Valve_node.items():
#         #每个node是一个字典,其中port是一个列表，descritpion是字符串描述
#         row_to_multiPort_xml_item(LI_Rotary4Valves,key,val['port'],val['description'])
#
#
#     for key, val in LI_Rotary5Valve_node.items():
#         # 每个node是一个字典,其中port是一个列表，descritpion是字符串描述
#         row_to_multiPort_xml_item(LI_Rotary5Valves, key, val['port'], val['description'])



'''
多通阀处理：四通阀、五通阀
name: 阀门标准名称 DO_S4A_1_LA DO_S4A_2_LA 两个点位构成四通阀，标准名称S4A
'''