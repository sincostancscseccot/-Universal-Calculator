import re
from mpmath import mp

mp.dps = 80  # 默认精度

# ============================
# 多阶乘（任意阶）
# ============================
def multifactorial(n, step=1):
    n = mp.mpf(n)
    if n < 0:
        raise ValueError("多阶乘必须非负")
    if int(n) != n:
        raise ValueError("多阶乘必须整数")
    n = int(n)

    result = mp.mpf(1)
    while n > 0:
        result *= n
        n -= step
    return result

# ============================
# 大数安全幂运算 —— 自动切换 log 域
# ============================
def safe_power(a, b):
    try:
        # 复数直接做
        if isinstance(a, complex) or isinstance(b, complex) or isinstance(a, mp.mpc) or isinstance(b, mp.mpc):
            return mp.power(a, b)

        # 超大实数幂 → 进入 log 模式
        if abs(b) > 1e6:
            print("  [警告] 幂太大，已进入对数模式 log10(a^b) = b*log10(a)")
            return f"log10(result) = {b * mp.log10(a)}"

        return mp.power(a, b)
    except OverflowError:
        return f"log10(result) = {b * mp.log10(a)}"

# ============================
# 将 n! / n!! / n!!! 转换为 multifactorial(n, step)
# ============================
def replace_factorials(expr):
    # 先处理 !!!（step=3）
    expr = re.sub(r'(\([^()]*\)|\d+)!!!', r'multifactorial(\1,3)', expr)
    # 再处理 !!（step=2）
    expr = re.sub(r'(\([^()]*\)|\d+)!!', r'multifactorial(\1,2)', expr)
    # 最后处理 !（step=1）
    expr = re.sub(r'(\([^()]*\)|\d+)!', r'multifactorial(\1,1)', expr)
    return expr

# ============================
# 将 ^ 转成 **
# ============================
def replace_power(expr):
    return expr.replace("^", "**")

# ============================
# 数字转换：让数字变 mp.mpf(...)，复数支持 j
# ============================
def convert_numbers(expr):

    # 暂时替换 j → *_IMAG
    expr = expr.replace('j', '*_IMAG').replace('J', '*_IMAG')

    # 仅替换纯数字：整数、小数、科学计数法
    expr = re.sub(
        r'\b(\d+(\.\d+)?([eE][+-]?\d+)?)\b',
        r'mp.mpf("\1")',
        expr
    )

    # 恢复虚数单位
    expr = expr.replace('*_IMAG', '*(1j)')

    return expr

# ============================
# 允许使用的函数与常量
# ============================
ALLOWED = {
    'mp': mp,
    'e': mp.e,
    'pi': mp.pi,
    'pi2': mp.pi / 2,
    'phi': (1 + mp.sqrt(5)) / 2,
    'gamma_const': mp.euler,
    'multifactorial': multifactorial,
    'power': safe_power,
    '__builtins__': {},
}

# 加载所有 mpmath 函数
for name in dir(mp):
    if not name.startswith("_"):
        ALLOWED[name] = getattr(mp, name)

# ============================
# 主循环
# ============================
print("mpmath 表达式计算器（输入空行或 Ctrl-C 退出）。mp.dps =", mp.dps)
print("示例: 56!, (3+2j)!, (435-324j)^(2343+565j), digits(33550336^33550336!), zeta(0.5+14j)")

while True:
    try:
        expr = input(">>> ")
        if not expr.strip():
            break

        # 允许用户设置精度
        if expr.startswith("precision(") and expr.endswith(")"):
            n = int(expr[10:-1])
            mp.dps = n
            print("精度已设置为 mp.dps =", n)
            continue

        expr = replace_factorials(expr)
        expr = replace_power(expr)
        expr = convert_numbers(expr)

        result = eval(expr, ALLOWED, {})
        print(result)

    except Exception as e:
        print("表达式解析/计算失败：", e)
