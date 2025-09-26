import xml.etree.ElementTree as ET
from xml.dom import minidom


def prettify_xml(element):
    """返回美化后的 XML 字符串（带缩进）"""
    rough_string = ET.tostring(element, encoding='utf-8', xml_declaration=False)
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ", encoding="utf-8").decode('utf-8')
