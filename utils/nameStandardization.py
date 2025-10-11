import re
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