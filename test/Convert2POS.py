#逻辑表达式转换为和之积形式
from sympy import symbols, simplify_logic, to_dnf, to_cnf
from sympy.abc import *

def expression_to_pos(expr_str):
    """
    将输入的布尔表达式字符串转换为和之积 (POS) 形式（即 CNF）
    支持变量名如 x, y, x1, x2 等，以及 not, +, *, (), 数字（将被视为常量）
    """
    # 动态提取变量名：支持 x, x1, x2, y 等
    import re
    var_names = re.findall(r'[a-zA-Z][\w]*', expr_str)
    # 过滤掉 not, 和可能的数字
    reserved = {'not'}
    variables = {}
    for v in set(var_names):
        if not v.isdigit() and v not in reserved:
            variables[v] = symbols(v)
    
    # 将 not 转换为 ~，+ 转换为 |，* 转换为 &
    # 注意：在 Python 字符串中，我们需要替换
    expr_py = expr_str.replace('not ', '~')
    expr_py = expr_py.replace('+', '|')
    expr_py = expr_py.replace('*', '&')
    
    # 替换变量
    for var_name, sym in variables.items():
        expr_py = expr_py.replace(var_name, str(sym))
    
    # 替换常量
    expr_py = expr_py.replace('0', 'False')
    expr_py = expr_py.replace('1', 'True')
    
    # 使用 sympy 解析表达式
    try:
        expr = eval(expr_py)
    except Exception as e:
        raise ValueError(f"无法解析表达式: {e}")
    
    # 转换为合取范式（CNF）——即“和之积”（Product of Sums）
    pos_expr = to_cnf(expr, simplify=True)
    
    return pos_expr

# 示例使用
if __name__ == "__main__":
    # 示例输入
    expr_input = "x + not y * z"  # 表示: x + (~y * z)
    result = expression_to_pos(expr_input)
    print(f"原表达式: {expr_input}")
    print(f"和之积 (POS) 形式: {result}")
    
    # 更多例子
    examples = [
        "x * y + z",
        "not x * y + x * not z",
        "(a + b) * (not c + d)"
    ]
    
    for ex in examples:
        pos = expression_to_pos(ex)
        print(f"原式: {ex}  =>  POS: {pos}")