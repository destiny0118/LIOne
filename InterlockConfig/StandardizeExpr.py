import re
from sympy import symbols, to_cnf
from sympy.logic.boolalg import Or, And, Not

# ✅ 只在这里定义：输入操作符 到 标准操作名 的映射
INPUT_TOKENS = {
    r'not': 'not',  # 匹配单词边界
    r'NOT': 'not',  # 匹配单词边界
    r'!': 'not',
    r'and': 'and',
    r'\*': 'and',
    r'or': 'or',
    r'\+': 'or'
}

# ✅ 只改这里即可改变输出符号！
DEFAULT_SYMBOLS = {
    'not': '!',
    'and': '&',
    'or': '|'
}


def standardize_boolean_expr(expr, symbols=None):
    """
    标准化布尔表达式，replacements 根据 symbols 自动生成。
    """
    if symbols is None:
        symbols = DEFAULT_SYMBOLS

    expr=expr.replace('[','(')
    expr=expr.replace(']',')')
    # ✅ 自动生成 replacements：输入正则 → 对应输出符号
    replacements = {
        pattern: symbols[op_type] for pattern, op_type in INPUT_TOKENS.items()
    }

    result = expr
    # 按模式长度降序替换（确保 'or' 在 'o' 前等）
    sorted_patterns = sorted(replacements.keys(), key=len, reverse=True)
    for pattern in sorted_patterns:
        result = re.sub(pattern, replacements[pattern], result)

    return result.strip()

#'X1&X2&X3&X4&!X5& X6&!X8&((X9 & !X11) | X7)=1'
def expression_to_pos(expr_str):
    """
    将包含 x数字, !, &, | 的逻辑表达式转换为 和之积（POS）形式
    """
    # 提取所有变量：x1, x2, x10 等
    vars_found = sorted(set(re.findall(r'[xX]\d+', expr_str)), key=lambda x: int(x[1:]))

    # 在 sympy 中定义这些变量
    vars_map = {var: symbols(var) for var in vars_found}

    # 替换操作符：! -> ~, & -> &, | -> |
    expr_py = expr_str.replace('!', '~').replace('&', '&').replace('|', '|')

    try:
        # 使用 eval 安全解析（限制命名空间）
        expr_py = re.sub(r'\s*=\s*1\s*$', '', expr_py)
        expr = eval(expr_py, {"__builtins__": {}}, {**vars_map})

        # 转换为 CNF（合取范式，即 和之积 POS）
        cnf_expr = to_cnf(expr, simplify=False,force=True)

        # 转为字符串
        result = str(cnf_expr)

        # 还原操作符
        result = result.replace('~', '!').replace('&', ' & ').replace('|', ' | ')

        # 清理多余空格
        result = ' '.join(result.split())

        return result

    except Exception as e:
        return f"解析错误: {e}"

def parse_pos_expression(expr):
    """
    解析已经是 和之积（POS）形式的表达式
    每个子句是 | 连接的和项，整体用 & 连接
    输出：每个子句的 {变量: 值} 字典列表，!x -> 0, x -> 1
    """
    # 移除空格和多余字符
    expr = re.sub(r'\s+', '', expr.strip())

    # 使用正则按 & 分割，但不破坏括号结构
    # 这里假设每个子句都被括号包围：(...) & (...) & (...)

    # 如果没有括号，尝试直接分割（谨慎使用）
    clauses = [f"({part})" for part in expr.split('&')]

    groups = []

    for clause in clauses:
        # 去掉括号
        inner = clause.strip('()')
        # 按 | 分割变量
        literals = inner.split('|')

        group = {}
        for lit in literals:
            lit = lit.strip()
            if lit.startswith('!'):
                var_name = lit[1:]
                group[var_name] = 0
            else:
                var_name = lit
                group[var_name] = 1

        groups.append(group)

    return groups

if __name__ == '__main__':
    # expr = "a and not (b or c * !d) + e"
    # result = standardize_boolean_expr(expr)
    # print(result)
    # # 输出：a & ! (b | c & !d) | e

    print(expression_to_pos('X1&X2&X3&X4&!X5& X6&!X8&((X9 & !X11) | X7)=1'))
    # 示例 1
    # expr1 = "(x1 | !x2 | x3) & (!x1 | x2) & (x3 | !x4)"
    # print("表达式:", expr1)
    # print("分组:", parse_pos_expression(expr1))
    # print()
