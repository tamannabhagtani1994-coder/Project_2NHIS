import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import calendar
import threading
import platform

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    import sympy as sp
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_GRAPH = True
except ImportError:
    HAS_GRAPH = False

try:
    import yfinance as yf
    import requests
    HAS_MARKET = True
except ImportError:
    HAS_MARKET = False

IS_WINDOWS = platform.system() == "Windows"
if IS_WINDOWS:
    import winsound

TROY_OZ_TO_GRAMS = 31.1034768


def build_graphing_tab(parent):
    if not (HAS_GRAPH and HAS_NUMPY):
        tk.Label(parent, text="Run: pip install sympy numpy matplotlib", fg="red").pack(pady=40)
        return

    top = tk.Frame(parent)
    top.pack(pady=4)
    tk.Label(top, text="y =", font=("Arial", 12, "bold")).pack(side=tk.LEFT)
    eq_entry = tk.Entry(top, font=("Arial", 12), width=26)
    eq_entry.insert(0, "x**2 - 4")
    eq_entry.pack(side=tk.LEFT, padx=5)

    root_lbl = tk.Label(parent, text="Roots: ", font=("Arial", 10, "bold"), fg="darkgreen")
    root_lbl.pack()

    fig = Figure(figsize=(5.5, 3.6), dpi=95)
    ax = fig.add_subplot(111)
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.get_tk_widget().pack()

    def plot():
        x = sp.Symbol('x')
        try:
            expr = sp.sympify(eq_entry.get())
            roots = sp.solve(expr, x)
            root_lbl.config(text=f"Roots (y=0): {roots}")
            f = sp.lambdify(x, expr, "numpy")
            xv = np.linspace(-10, 10, 400)
            ax.clear()
            ax.axhline(0, color='black', lw=1)
            ax.axvline(0, color='black', lw=1)
            ax.grid(True, ls='--')
            ax.plot(xv, f(xv), color="blue")
            canvas.draw()
        except Exception as e:
            root_lbl.config(text=f"Invalid Equation: {e}")

    tk.Button(top, text="Plot & Solve", command=plot, bg="#34a853", fg="white").pack(side=tk.LEFT)
    plot()


def build_matrix_tab(parent):
    if not HAS_NUMPY:
        tk.Label(parent, text="Run: pip install numpy", fg="red").pack(pady=40)
        return

    tk.Label(parent, text="2x2 Matrix Operations", font=("Arial", 13, "bold")).pack(pady=10)
    frame = tk.Frame(parent)
    frame.pack(pady=8)

    tk.Label(frame, text="Matrix A", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2)
    tk.Label(frame, text="Matrix B", font=("Arial", 11, "bold")).grid(row=0, column=3, columnspan=2)

    mat_a = [[tk.Entry(frame, width=7, font=("Arial", 12), justify="center") for _ in range(2)] for _ in range(2)]
    mat_b = [[tk.Entry(frame, width=7, font=("Arial", 12), justify="center") for _ in range(2)] for _ in range(2)]

    for r in range(2):
        for c in range(2):
            mat_a[r][c].grid(row=r + 1, column=c, padx=4, pady=4)
            mat_a[r][c].insert(0, "1")
            mat_b[r][c].grid(row=r + 1, column=c + 3, padx=4, pady=4)
            mat_b[r][c].insert(0, "2")

    res_lbl = tk.Label(parent, text="Result:\n", font=("Consolas", 13), pady=12)

    def compute(op):
        try:
            A = np.array([[float(mat_a[r][c].get()) for c in range(2)] for r in range(2)])
            B = np.array([[float(mat_b[r][c].get()) for c in range(2)] for r in range(2)])
            if op == "add":
                res = A + B
            elif op == "mul":
                res = np.dot(A, B)
            else:
                res = round(np.linalg.det(A), 4)
            res_lbl.config(text=f"Result:\n{res}")
        except Exception:
            res_lbl.config(text="Enter valid numbers in all boxes.")

    btns = tk.Frame(parent)
    btns.pack(pady=8)
    tk.Button(btns, text="A + B", width=11, command=lambda: compute("add")).pack(side=tk.LEFT, padx=5)
    tk.Button(btns, text="A x B", width=11, command=lambda: compute("mul")).pack(side=tk.LEFT, padx=5)
    tk.Button(btns, text="Det(A)", width=11, command=lambda: compute("detA")).pack(side=tk.LEFT, padx=5)
    res_lbl.pack()


def build_emi_tab(parent):
    tk.Label(parent, text="Loan EMI Calculator", font=("Arial", 13, "bold")).pack(pady=10)

    tk.Label(parent, text="Loan Amount (INR):").pack()
    amt = tk.Entry(parent, font=("Arial", 12), justify="center")
    amt.insert(0, "500000")
    amt.pack(pady=4)

    tk.Label(parent, text="Annual Interest Rate (%):").pack()
    rate = tk.Entry(parent, font=("Arial", 12), justify="center")
    rate.insert(0, "8.5")
    rate.pack(pady=4)

    tk.Label(parent, text="Tenure (Years):").pack()
    yrs = tk.Entry(parent, font=("Arial", 12), justify="center")
    yrs.insert(0, "5")
    yrs.pack(pady=4)

    out = tk.Label(parent, text="", font=("Arial", 11, "bold"), fg="#1a73e8", pady=12)

    def calc_emi():
        try:
            P = float(amt.get())
            r = float(rate.get()) / (12 * 100)
            n = float(yrs.get()) * 12
            emi = P / n if r == 0 else (P * r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)
            tot = emi * n
            out.config(text=f"Monthly EMI: Rs {emi:,.2f}\nTotal Interest: Rs {tot - P:,.2f}\nTotal Payment: Rs {tot:,.2f}")
        except Exception:
            out.config(text="Invalid numeric input.")

    tk.Button(parent, text="Calculate EMI", bg="#34a853", fg="white", font=("Arial", 11, "bold"), command=calc_emi).pack(pady=10)
    out.pack()


def build_programmer_tab(parent):
    tk.Label(parent, text="Base Converter & Bitwise Calculator", font=("Arial", 13, "bold")).pack(pady=8)
    tk.Label(parent, text="Enter Decimal Number:").pack()
    dec = tk.Entry(parent, font=("Arial", 12), justify="center")
    dec.pack(pady=4)

    b_var, o_var, h_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    for lbl, var in [("Binary:", b_var), ("Octal:", o_var), ("Hex:", h_var)]:
        row = tk.Frame(parent)
        row.pack(pady=2)
        tk.Label(row, text=lbl, width=8, anchor="w").pack(side=tk.LEFT)
        tk.Entry(row, textvariable=var, state="readonly", width=30).pack(side=tk.LEFT)

    def update_bases(*_):
        val = dec.get().strip()
        if not val:
            b_var.set("")
            o_var.set("")
            h_var.set("")
            return
        try:
            n = int(val)
            b_var.set(bin(n)[2:])
            o_var.set(oct(n)[2:])
            h_var.set(hex(n)[2:].upper())
        except ValueError:
            b_var.set("Invalid")
            o_var.set("Invalid")
            h_var.set("Invalid")

    dec.bind("<KeyRelease>", update_bases)

    tk.Label(parent, text="Bitwise Operations (Integers)", font=("Arial", 11, "bold")).pack(pady=(14, 4))
    bf = tk.Frame(parent)
    bf.pack()
    ba = tk.Entry(bf, width=12)
    ba.pack(side=tk.LEFT, padx=5)
    bb = tk.Entry(bf, width=12)
    bb.pack(side=tk.LEFT, padx=5)
    bres = tk.Label(parent, text="Result: ", font=("Arial", 11))

    def bit_op(op):
        try:
            a, b = int(ba.get()), int(bb.get())
            r = (a & b) if op == "AND" else ((a | b) if op == "OR" else (a ^ b))
            bres.config(text=f"Result: {r}  (Binary: {bin(r)[2:]})")
        except ValueError:
            bres.config(text="Enter valid integers.")

    btn_row = tk.Frame(parent)
    btn_row.pack(pady=6)
    for op in ["AND", "OR", "XOR"]:
        tk.Button(btn_row, text=op, width=8, command=lambda o=op: bit_op(o)).pack(side=tk.LEFT, padx=4)
    bres.pack()