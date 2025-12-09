import os
import ctypes
import tkinter as tk
from tkinter import ttk, scrolledtext, colorchooser, font
import re
from mpmath import mp

# 默认精度
mp.dps = 80

# ============================================
# 自动切换成英文输入法（需求2）
# ============================================
ENGLISH_IME = 0x04090409

def switch_to_english():
    """启动程序时自动切换到英文输入法"""
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.PostMessageW(0xffff, 0x0050, 0, ENGLISH_IME)

switch_to_english()



# ============================================
# 多阶乘函数
# ============================================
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



# ============================================
# 安全幂：超大幂自动 log10
# ============================================
def safe_power(a, b):
    try:
        if isinstance(a, complex) or isinstance(b, complex) or isinstance(a, mp.mpc) or isinstance(b, mp.mpc):
            return mp.power(a, b)

        if abs(b) > 1e6:
            return f"log10(result) = {b * mp.log10(a)}"

        return mp.power(a, b)
    except OverflowError:
        return f"log10(result) = {b * mp.log10(a)}"



# ============================================
# 表达式预处理
# ============================================
def replace_factorials(expr):
    expr = re.sub(r'(\([^()]*\)|\d+)!!!', r'multifactorial(\1,3)', expr)
    expr = re.sub(r'(\([^()]*\)|\d+)!!', r'multifactorial(\1,2)', expr)
    expr = re.sub(r'(\([^()]*\)|\d+)!', r'multifactorial(\1,1)', expr)
    return expr

def replace_power(expr):
    return expr.replace("^", "**")

def convert_numbers(expr):
    expr = expr.replace('j', '*_IMAG').replace('J', '*_IMAG')

    expr = re.sub(r'\b(\d+(\.\d+)?([eE][+-]?\d+)?)\b',
                  r'mp.mpf("\1")', expr)

    expr = expr.replace('*_IMAG', '*(1j)')
    return expr



# ============================================
# ALLOWED 命名空间
# ============================================
ALLOWED = {
    'mp': mp,
    'e': mp.e,
    'pi': mp.pi,
    'pi2': mp.pi / 2,
    'phi': (1 + mp.sqrt(5)) / 2,
    'gamma_const': mp.euler,
    'multifactorial': multifactorial,
    'power': safe_power,
    '__builtins__': {}
}

for name in dir(mp):
    if not name.startswith("_"):
        ALLOWED[name] = getattr(mp, name)



# ============================================
# GUI 构建（需求1）
# ============================================

root = tk.Tk()
root.title("高精度万能计算器  —  mpmath")

# 默认字体
current_font = font.Font(family="Consolas", size=12)


# ---------- 输入框 ----------
input_box = scrolledtext.ScrolledText(root, height=6, font=current_font, wrap=tk.WORD)
input_box.pack(fill=tk.BOTH, expand=False, padx=8, pady=8)

# ---------- 输出框 ----------
output_box = scrolledtext.ScrolledText(root, height=15, font=current_font, wrap=tk.WORD)
output_box.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)



# ============================================
# 执行计算
# ============================================
def calculate():
    expr = input_box.get("1.0", tk.END).strip()
    if not expr:
        return

    try:
        if expr.startswith("precision(") and expr.endswith(")"):
            n = int(expr[10:-1])
            mp.dps = n
            output_box.insert(tk.END, f"[精度已设置] mp.dps = {n}\n\n")
            return

        expr2 = replace_factorials(expr)
        expr2 = replace_power(expr2)
        expr2 = convert_numbers(expr2)

        result = eval(expr2, ALLOWED, {})
        output_box.insert(tk.END, f">>> {expr}\n{result}\n\n")

    except Exception as e:
        output_box.insert(tk.END, f">>> {expr}\n[错误] {e}\n\n")

    output_box.see(tk.END)



# ============================================
# 工具按钮
# ============================================
frame = tk.Frame(root)
frame.pack(fill=tk.X, pady=5)


# 运行按钮
ttk.Button(frame, text="计算 (Enter)", command=calculate).pack(side=tk.LEFT, padx=5)


# 选择背景颜色
def choose_bg():
    color = colorchooser.askcolor()[1]
    if color:
        input_box.config(bg=color)
        output_box.config(bg=color)

ttk.Button(frame, text="背景颜色", command=choose_bg).pack(side=tk.LEFT, padx=5)


# 选择字体颜色
def choose_fg():
    color = colorchooser.askcolor()[1]
    if color:
        input_box.config(fg=color)
        output_box.config(fg=color)

ttk.Button(frame, text="字体颜色", command=choose_fg).pack(side=tk.LEFT, padx=5)


# 字号调整
def increase_font():
    size = current_font["size"] + 1
    current_font.configure(size=size)

def decrease_font():
    size = current_font["size"] - 1
    if size >= 6:
        current_font.configure(size=size)

ttk.Button(frame, text="A+", command=increase_font).pack(side=tk.LEFT, padx=5)
ttk.Button(frame, text="A-", command=decrease_font).pack(side=tk.LEFT, padx=5)



# ============================================
# Enter 执行
# ============================================
def on_enter(event):
    calculate()
    return "break"

root.bind("<Return>", on_enter)



# ============================================
# 启动 GUI
# ============================================
root.mainloop()
