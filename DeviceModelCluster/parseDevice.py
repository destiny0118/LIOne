import xml.etree.ElementTree as ET



'''
根据条件生成阀门
'''

# 单一DO，两个IO阀门
def parseSinglePortValve():
    return 0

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