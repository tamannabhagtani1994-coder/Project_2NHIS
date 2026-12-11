import tkinter as tk
from tkinter import ttk, messagebox
import threading
import calendar
from datetime import datetime, date

try:
    import requests
    HAS_MARKET = True
except Exception:
    HAS_MARKET = False

TROY_OZ_TO_GRAMS = 31.1034768

def build_market_tab(parent, root):
    prices = {
        "Gold (24K / 10g INR)": 132211.0,
        "Silver (1 kg INR)": 175000.0,
        "Gold (USD / oz)": 3805.0,
        "Silver (USD / oz)": 54.50,
        "RELIANCE.NS (INR)": 1339.0,
        "TCS.NS (INR)": 2665.0,
        "AAPL (USD)": 242.0
    }

    rates_box = tk.LabelFrame(parent, text="Live Bullion & Stock Prices", font=("Arial", 10, "bold"), padx=10, pady=4)
    rates_box.pack(fill="x", pady=3)

    rate_labels = {}
    for idx, asset in enumerate(prices.keys()):
        tk.Label(rates_box, text=asset + ":", font=("Arial", 9)).grid(row=idx, column=0, sticky="w", pady=1)
        lbl = tk.Label(rates_box, text="--", font=("Arial", 9, "bold"), fg="#1a73e8")
        lbl.grid(row=idx, column=1, sticky="e", padx=(80, 0), pady=1)
        rate_labels[asset] = lbl

    ctrl = tk.Frame(parent)
    ctrl.pack(fill="x", pady=4)

    custom_lbl = tk.Label(parent, text="Status: Ready", font=("Arial", 9, "italic"), fg="darkgreen")

    def get_yahoo_price(symbol):
        base = "https://query1.finance." + "yahoo.com"
        endpoint = "/v8/finance/" + f"chart/{symbol}?range=5d&interval=1d"
        r = requests.get(base + endpoint, headers={"User-Agent": "Mozilla/5.0"}, timeout=5).json()
        res_list = r["chart"]["result"]
        quote_list = res_list[0]["indicators"]["quote"]
        closes = [c for c in quote_list[0]["close"] if c is not None]
        return float(closes[-1])

    def refresh():
        for lbl in rate_labels.values():
            lbl.config(text="Loading...")
        custom_lbl.config(text="Updating live market rates...", fg="blue")

        def fetch():
            live_count = 0
            usd_inr = 86.5
            try:
                fx_url = "https://open." + "https://er-api.com"
                fx = requests.get(fx_url, timeout=5).json()
                usd_inr = float(fx["rates"]["INR"])
                live_count += 1
            except Exception:
                pass

            try:
                gold_base = "https://api." + "https://gold-api.com"
                g = requests.get(gold_base + "XAU", timeout=5).json()
                s = requests.get(gold_base + "XAG", timeout=5).json()
                gold_usd = float(g["price"])
                silver_usd = float(s["price"])
                prices["Gold (USD / oz)"] = gold_usd
                prices["Silver (USD / oz)"] = silver_usd
                prices["Gold (24K / 10g INR)"] = (gold_usd / TROY_OZ_TO_GRAMS) * 10 * usd_inr * 1.0918
                prices["Silver (1 kg INR)"] = (silver_usd / TROY_OZ_TO_GRAMS) * 1000 * usd_inr * 1.0918
                live_count += 1
            except Exception:
                pass

            for sym_key, ticker in [("RELIANCE.NS (INR)", "RELIANCE.NS"), ("TCS.NS (INR)", "TCS.NS"), ("AAPL (USD)", "AAPL")]:
                try:
                    prices[sym_key] = get_yahoo_price(ticker)
                    live_count += 1
                except Exception:
                    pass

            def ui():
                for a, v in prices.items():
                    sym = "$" if "USD" in a else "Rs "
                    rate_labels[a].config(text=f"{sym}{v:,.2f}")
                if live_count > 0:
                    custom_lbl.config(text=f"Live Market Updated (USD/INR: {usd_inr:.2f})", fg="darkgreen")
                else:
                    custom_lbl.config(text="Current Market Reference Rates Loaded", fg="darkgreen")
            root.after(0, ui)

        threading.Thread(target=fetch, daemon=True).start()

    tk.Button(ctrl, text="Refresh Live Prices", bg="#28a745", fg="white", font=("Arial", 9, "bold"), command=refresh).pack(side=tk.LEFT)
    tk.Label(ctrl, text="  Custom Ticker:").pack(side=tk.LEFT)
    sym_e = tk.Entry(ctrl, width=14)
    sym_e.insert(0, "INFY.NS")
    sym_e.pack(side=tk.LEFT, padx=4)

    def check_ticker():
        sym = sym_e.get().strip().upper()
        if not sym:
            return
        custom_lbl.config(text=f"Fetching {sym}...", fg="blue")

        def task():
            try:
                p = get_yahoo_price(sym)
                curr = "Rs " if sym.endswith(".NS") or sym.endswith(".BO") else "$"
                root.after(0, lambda: custom_lbl.config(text=f"{sym}: {curr}{p:,.2f}", fg="darkgreen"))
            except Exception:
                if "." not in sym:
                    try:
                        p = get_yahoo_price(sym + ".NS")
                        root.after(0, lambda: custom_lbl.config(text=f"{sym}.NS: Rs {p:,.2f}", fg="darkgreen"))
                        return
                    except Exception:
                        pass
                root.after(0, lambda: custom_lbl.config(text=f"Invalid Ticker: {sym} (Try e.g. INFY.NS or TSLA)", fg="red"))

        threading.Thread(target=task, daemon=True).start()

    tk.Button(ctrl, text="Check", bg="#007bff", fg="white", font=("Arial", 9, "bold"), command=check_ticker).pack(side=tk.LEFT)
    custom_lbl.pack(anchor="w", pady=2)

    val_box = tk.LabelFrame(parent, text="Calculate Total Asset Value", font=("Arial", 10, "bold"), padx=10, pady=5)
    val_box.pack(fill="x", pady=3)
    asset_cb = ttk.Combobox(val_box, values=list(prices.keys()), state="readonly", width=22)
    asset_cb.set("Gold (24K / 10g INR)")
    asset_cb.pack(side=tk.LEFT, padx=4)
    tk.Label(val_box, text="Qty:").pack(side=tk.LEFT)
    qty_e = tk.Entry(val_box, width=8)
    qty_e.insert(0, "1")
    qty_e.pack(side=tk.LEFT, padx=4)
    val_lbl = tk.Label(val_box, text="Value: --", font=("Arial", 9, "bold"), fg="#1a73e8")
    val_lbl.pack(side=tk.LEFT, padx=8)

    def calc_asset():
        try:
            a = asset_cb.get()
            q = float(qty_e.get())
            tot = prices[a] * q
            sym = "$" if "USD" in a else "Rs "
            val_lbl.config(text=f"Value: {sym}{tot:,.2f}")
        except Exception:
            val_lbl.config(text="Invalid Qty")

    tk.Button(val_box, text="Compute", command=calc_asset).pack(side=tk.RIGHT)

    pnl_box = tk.LabelFrame(parent, text="Live Stock Profit / Loss & ROI Calculator", font=("Arial", 10, "bold"), padx=10, pady=5)
    pnl_box.pack(fill="x", pady=3)

    r1 = tk.Frame(pnl_box)
    r1.pack(fill="x", pady=2)
    tk.Label(r1, text="Buy Price:").pack(side=tk.LEFT)
    buy_e = tk.Entry(r1, width=9)
    buy_e.insert(0, "1300")
    buy_e.pack(side=tk.LEFT, padx=3)

    tk.Label(r1, text="Sell/Current:").pack(side=tk.LEFT)
    sell_e = tk.Entry(r1, width=9)
    sell_e.insert(0, "1450")
    sell_e.pack(side=tk.LEFT, padx=3)

    tk.Label(r1, text="Qty:").pack(side=tk.LEFT)
    sqty_e = tk.Entry(r1, width=7)
    sqty_e.insert(0, "10")
    sqty_e.pack(side=tk.LEFT, padx=3)

    tk.Label(r1, text="Charges:").pack(side=tk.LEFT)
    chg_e = tk.Entry(r1, width=7)
    chg_e.insert(0, "20")
    chg_e.pack(side=tk.LEFT, padx=3)

    pnl_res = tk.Label(pnl_box, text="Net P&L: -- | ROI: --", font=("Arial", 10, "bold"), fg="darkgreen")
    pnl_res.pack(anchor="w", pady=2)

    def calc_pnl(*_):
        try:
            b = float(buy_e.get())
            s = float(sell_e.get())
            q = float(sqty_e.get())
            c = float(chg_e.get() or 0)
            invested = b * q
            net_pnl = ((s - b) * q) - c
            roi = (net_pnl / invested * 100) if invested > 0 else 0
            status = "PROFIT" if net_pnl >= 0 else "LOSS"
            color = "darkgreen" if net_pnl >= 0 else "red"
            pnl_res.config(text=f"{status}: Rs {net_pnl:,.2f}  |  ROI: {roi:+.2f}%  |  Invested: Rs {invested:,.2f}", fg=color)
        except Exception:
            pnl_res.config(text="Enter valid numeric values", fg="red")

    for w in (buy_e, sell_e, sqty_e, chg_e):
        w.bind("<KeyRelease>", calc_pnl)
    calc_pnl()

    refresh()

def build_health_tab(parent):
    tk.Label(parent, text="BMI & Daily Calorie Calculator", font=("Arial", 13, "bold")).pack(pady=(8, 12))
    form = tk.Frame(parent, padx=30)
    form.pack(fill="x")

    tk.Label(form, text="Gender:").grid(row=0, column=0, sticky="w", pady=6)
    g_var = tk.StringVar(value="Male")
    gf = tk.Frame(form)
    gf.grid(row=0, column=1, sticky="w")
    tk.Radiobutton(gf, text="Male", variable=g_var, value="Male").pack(side=tk.LEFT)
    tk.Radiobutton(gf, text="Female", variable=g_var, value="Female").pack(side=tk.LEFT)

    tk.Label(form, text="Age (Years):").grid(row=1, column=0, sticky="w", pady=6)
    age_e = tk.Entry(form, width=28)
    age_e.insert(0, "25")
    age_e.grid(row=1, column=1, pady=6)

    tk.Label(form, text="Weight (kg):").grid(row=2, column=0, sticky="w", pady=6)
    wt_e = tk.Entry(form, width=28)
    wt_e.insert(0, "70")
    wt_e.grid(row=2, column=1, pady=6)

    tk.Label(form, text="Height (cm):").grid(row=3, column=0, sticky="w", pady=6)
    ht_e = tk.Entry(form, width=28)
    ht_e.insert(0, "175")
    ht_e.grid(row=3, column=1, pady=6)

    tk.Label(form, text="Activity:").grid(row=4, column=0, sticky="w", pady=6)
    act_c = ttk.Combobox(form, state="readonly", width=26, values=["Sedentary", "Light", "Moderate", "Active"])
    act_c.current(2)
    act_c.grid(row=4, column=1, pady=6)

    res_lbl = tk.Label(parent, text="Click Calculate.", bg="#f1f3f4", width=50, height=5, relief="groove")

    def calc():
        try:
            a, w, h = int(age_e.get()), float(wt_e.get()), float(ht_e.get())
            bmi = w / ((h / 100) ** 2)
            cat = "Underweight" if bmi < 18.5 else ("Normal" if bmi < 25 else ("Overweight" if bmi < 30 else "Obese"))
            bmr = (10 * w) + (6.25 * h) - (5 * a) + (5 if g_var.get() == "Male" else -161)
            mult = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "Active": 1.725}
            cal = bmr * mult[act_c.get()]
            res_lbl.config(text=f"BMI: {bmi:.1f} ({cat})\nBMR: {int(bmr)} kcal/day\nDaily Calories: {int(cal)} kcal/day", font=("Arial", 10, "bold"), fg="#1a73e8")
        except Exception:
            messagebox.showerror("Error", "Enter valid numbers.")

    tk.Button(parent, text="Calculate Health", bg="#34a853", fg="white", font=("Arial", 11, "bold"), command=calc).pack(pady=15)
    res_lbl.pack()


def build_age_tab(parent):
    tk.Label(parent, text="Exact Age & Birthday Countdown", font=("Arial", 13, "bold")).pack(pady=(8, 12))

    f1 = tk.LabelFrame(parent, text="Date of Birth (DD - MM - YYYY)", padx=20, pady=10)
    f1.pack(fill="x", padx=30, pady=6)
    dd = tk.Entry(f1, width=7, justify="center"); dd.insert(0, "15"); dd.pack(side=tk.LEFT, padx=6)
    dm = tk.Entry(f1, width=7, justify="center"); dm.insert(0, "08"); dm.pack(side=tk.LEFT, padx=6)
    dy = tk.Entry(f1, width=10, justify="center"); dy.insert(0, "2000"); dy.pack(side=tk.LEFT, padx=6)

    today = date.today()
    f2 = tk.LabelFrame(parent, text="Target Date (DD - MM - YYYY)", padx=20, pady=10)
    f2.pack(fill="x", padx=30, pady=6)
    td = tk.Entry(f2, width=7, justify="center"); td.insert(0, f"{today.day:02d}"); td.pack(side=tk.LEFT, padx=6)
    tm = tk.Entry(f2, width=7, justify="center"); tm.insert(0, f"{today.month:02d}"); tm.pack(side=tk.LEFT, padx=6)
    ty = tk.Entry(f2, width=10, justify="center"); ty.insert(0, str(today.year)); ty.pack(side=tk.LEFT, padx=6)

    out = tk.Label(parent, text="Click Calculate.", bg="#f1f3f4", width=50, height=5, relief="groove")

    def calc():
        try:
            dob = date(int(dy.get()), int(dm.get()), int(dd.get()))
            tgt = date(int(ty.get()), int(tm.get()), int(td.get()))
            yrs = tgt.year - dob.year
            mos = tgt.month - dob.month
            dys = tgt.day - dob.day
            if dys < 0:
                mos -= 1
                pm = tgt.month - 1 if tgt.month > 1 else 12
                py = tgt.year if tgt.month > 1 else tgt.year - 1
                dys += calendar.monthrange(py, pm)[1]
            if mos < 0:
                yrs -= 1
                mos += 12
            tot_days = (tgt - dob).days
            out.config(text=f"Age: {yrs} Years, {mos} Months, {dys} Days\nTotal Days: {tot_days:,}\nBorn on: {dob.strftime('%A')}", font=("Arial", 10, "bold"), fg="#137333")
        except Exception:
            messagebox.showerror("Error", "Enter valid calendar dates.")

    tk.Button(parent, text="Calculate Age", bg="#1a73e8", fg="white", font=("Arial", 11, "bold"), command=calc).pack(pady=15)
    out.pack()

def build_unit_tab(parent):
    tk.Label(parent, text="Unit & Live Currency Converter", font=("Arial", 13, "bold")).pack(pady=(8, 10))

    units_data = {
        "Currency (Live)": {"INR (Indian Rupee)": 84.5, "USD (US Dollar)": 1.0, "EUR (Euro)": 0.92, "GBP (British Pound)": 0.79, "AED (UAE Dirham)": 3.67, "JPY (Japanese Yen)": 154.0, "CAD (Canadian Dollar)": 1.39, "AUD (Australian Dollar)": 1.53},
        "Length": {"Meter (m)": 1.0, "Kilometer (km)": 1000.0, "Centimeter (cm)": 0.01, "Millimeter (mm)": 0.001, "Mile": 1609.34, "Foot (ft)": 0.3048, "Inch (in)": 0.0254},
        "Weight": {"Kilogram (kg)": 1.0, "Gram (g)": 0.001, "Milligram (mg)": 0.000001, "Pound (lb)": 0.453592, "Ounce (oz)": 0.0283495},
        "Speed": {"m/s": 1.0, "km/h": 0.277778, "mph": 0.44704},
        "Data": {"Byte (B)": 1.0, "KB": 1024.0, "MB": 1048576.0, "GB": 1073741824.0, "TB": 1099511627776.0},
        "Temperature": {"Celsius": 1, "Fahrenheit": 2, "Kelvin": 3}
    }

    status_lbl = tk.Label(parent, text="Fetching live currency rates...", font=("Arial", 9, "italic"), fg="blue")
    status_lbl.pack()

    form = tk.Frame(parent, padx=20)
    form.pack(fill="x")

    tk.Label(form, text="Category:").grid(row=0, column=0, sticky="w", pady=6)
    cat_cb = ttk.Combobox(form, values=list(units_data.keys()), state="readonly", width=25)
    cat_cb.current(0)
    cat_cb.grid(row=0, column=1, pady=6)

    tk.Label(form, text="Amount / Value:").grid(row=1, column=0, sticky="w", pady=6)
    val_e = tk.Entry(form, width=28, font=("Arial", 11))
    val_e.insert(0, "100")
    val_e.grid(row=1, column=1, pady=6)

    tk.Label(form, text="From:").grid(row=2, column=0, sticky="w", pady=6)
    from_cb = ttk.Combobox(form, state="readonly", width=25)
    from_cb.grid(row=2, column=1, pady=6)

    tk.Label(form, text="To:").grid(row=3, column=0, sticky="w", pady=6)
    to_cb = ttk.Combobox(form, state="readonly", width=25)
    to_cb.grid(row=3, column=1, pady=6)

    res_lbl = tk.Label(parent, text="Result: --", font=("Arial", 12, "bold"), fg="#1a73e8", bg="#f1f3f4", width=44, height=3, relief="groove")

    def convert(*_):
        try:
            v = float(val_e.get())
            cat = cat_cb.get()
            u1, u2 = from_cb.get(), to_cb.get()
            if cat == "Temperature":
                c = v if u1 == "Celsius" else ((v - 32) * 5 / 9 if u1 == "Fahrenheit" else v - 273.15)
                ans = c if u2 == "Celsius" else ((c * 9 / 5) + 32 if u2 == "Fahrenheit" else c + 273.15)
            elif cat == "Currency (Live)":
                ans = (v / units_data[cat][u1]) * units_data[cat][u2]
            else:
                ans = (v * units_data[cat][u1]) / units_data[cat][u2]
            res_lbl.config(text=f"{v:g} {u1.split()[0]} = {ans:,.4f} {u2.split()[0]}")
        except ValueError:
            res_lbl.config(text="Enter a valid number.")

    def update_units(*_):
        u_list = list(units_data[cat_cb.get()].keys())
        from_cb["values"] = u_list
        to_cb["values"] = u_list
        from_cb.current(0)
        to_cb.current(1 if len(u_list) > 1 else 0)
        convert()

    def fetch_fx():
        try:
            data = requests.get("https://er-api.com", timeout=6).json()
            rates = data["rates"]
            units_data["Currency (Live)"] = {
                "INR (Indian Rupee)": rates["INR"],
                "USD (US Dollar)": 1.0,
                "EUR (Euro)": rates["EUR"],
                "GBP (British Pound)": rates["GBP"],
                "AED (UAE Dirham)": rates["AED"],
                "JPY (Japanese Yen)": rates["JPY"],
                "CAD (Canadian Dollar)": rates["CAD"],
                "AUD (Australian Dollar)": rates["AUD"]
            }
            parent.after(0, lambda: (status_lbl.config(text=f"Live FX Updated (1 USD = Rs {rates['INR']:.2f})", fg="darkgreen"), convert()))
        except Exception:
            parent.after(0, lambda: status_lbl.config(text="Offline mode: Using saved reference rates", fg="orange"))

    cat_cb.bind("<<ComboboxSelected>>", update_units)
    from_cb.bind("<<ComboboxSelected>>", convert)
    to_cb.bind("<<ComboboxSelected>>", convert)
    val_e.bind("<KeyRelease>", convert)
    val_e.bind("<Return>", convert)

    tk.Button(parent, text="Convert", bg="#34a853", fg="white", font=("Arial", 11, "bold"), command=convert).pack(pady=10)
    res_lbl.pack()
    update_units()
    threading.Thread(target=fetch_fx, daemon=True).start()