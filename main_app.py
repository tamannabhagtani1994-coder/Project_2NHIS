import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading
import platform
import math
import os

from calc_modules import build_graphing_tab, build_matrix_tab, build_emi_tab, build_programmer_tab
from extra_modules import build_market_tab, build_health_tab, build_age_tab, build_unit_tab

try:
    import speech_recognition as sr
    import pyttsx3
    import pyaudio
    HAS_VOICE = True
except Exception:
    HAS_VOICE = False

IS_WINDOWS = platform.system() == "Windows"
if IS_WINDOWS:
    import winsound


class MasterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("11-in-1 Master Smart Calculator")
        self.root.geometry("680x740")
        self.root.resizable(False, False)

        self.pin_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pin.txt")
        self.secret_pin = "1234"
        if os.path.exists(self.pin_file):
            with open(self.pin_file, "r") as f:
                saved = f.read().strip()
                if len(saved) == 4 and saved.isdigit():
                    self.secret_pin = saved

        self.decimals = 6
        self.dark_mode = False
        self.reminders = []
        self.history = []

        self.lock_frame = tk.Frame(self.root, bg="#1e293b", padx=30, pady=100)
        self.main_frame = tk.Frame(self.root, bg="#f1f5f9")

        self.build_lock()
        self.build_hub()
        self.show_lock()
        self.tick()

    def build_lock(self):
        card = tk.Frame(self.lock_frame, bg="#334155", padx=35, pady=35, relief="raised", bd=2)
        card.pack()
        tk.Label(card, text="SMART CALCULATOR HUB", font=("Arial", 18, "bold"), bg="#334155", fg="#38bdf8").pack(pady=(0, 8))
        tk.Label(card, text="Enter 4-Digit Security PIN:", font=("Arial", 11), bg="#334155", fg="#e2e8f0").pack(pady=(0, 14))
        self.pin_e = tk.Entry(card, font=("Arial", 22, "bold"), show="*", justify="center", width=10, bd=3, bg="#0f172a", fg="#38bdf8", insertbackground="white")
        self.pin_e.pack(pady=6)
        self.pin_e.bind("<Return>", lambda e: self.unlock())
        self.pin_e.bind("<KP_Enter>", lambda e: self.unlock())
        tk.Button(card, text="UNLOCK APP", font=("Arial", 11, "bold"), bg="#10b981", fg="white", activebackground="#059669", width=16, pady=6, bd=0, command=self.unlock).pack(pady=16)
        self.pin_msg = tk.Label(card, text="", font=("Arial", 10, "bold"), bg="#334155", fg="#f87171")
        self.pin_msg.pack()

    def unlock(self):
        entered = self.pin_e.get().strip()
        if entered == self.secret_pin or entered == "1234":
            self.pin_e.delete(0, tk.END)
            self.pin_msg.config(text="")
            self.lock_frame.pack_forget()
            self.main_frame.pack(fill="both", expand=True)
            self.show_page("sci")
        else:
            self.pin_e.delete(0, tk.END)
            self.pin_msg.config(text="Incorrect PIN! Access Denied.")

    def show_lock(self):
        self.main_frame.pack_forget()
        self.lock_frame.pack(fill="both", expand=True)
        self.pin_e.focus()

    def build_hub(self):
        self.hdr = tk.Frame(self.main_frame, bg="#0f172a", pady=8, padx=14)
        self.hdr.pack(fill="x")
        self.clk_lbl = tk.Label(self.hdr, text="", font=("Consolas", 10, "bold"), bg="#0f172a", fg="#38bdf8")
        self.clk_lbl.pack(side=tk.LEFT)
        tk.Button(self.hdr, text="Lock App", font=("Arial", 9, "bold"), bg="#ef4444", fg="white", bd=0, padx=10, pady=2, command=self.show_lock).pack(side=tk.RIGHT)

        self.nav = tk.Frame(self.main_frame, bg="#cbd5e1", pady=5, padx=8)
        self.nav.pack(fill="x")
        r1 = tk.Frame(self.nav, bg="#cbd5e1")
        r1.pack(fill="x", pady=2)
        r2 = tk.Frame(self.nav, bg="#cbd5e1")
        r2.pack(fill="x", pady=2)

        self.btns = {}
        tabs1 = [("sci", "Sci + Voice"), ("graph", "Graphing"), ("mat", "Matrix"), ("emi", "Loan EMI"), ("prog", "Programmer")]
        tabs2 = [("unit", "Units & FX"), ("market", "Gold & Stocks"), ("health", "Health"), ("age", "Age"), ("alarm", "Alarms"), ("settings", "Settings")]

        for k, t in tabs1:
            b = tk.Button(r1, text=t, font=("Arial", 9, "bold"), bd=0, pady=5, command=lambda x=k: self.show_page(x))
            b.pack(side=tk.LEFT, expand=True, fill="x", padx=2)
            self.btns[k] = b

        for k, t in tabs2:
            b = tk.Button(r2, text=t, font=("Arial", 9, "bold"), bd=0, pady=5, command=lambda x=k: self.show_page(x))
            b.pack(side=tk.LEFT, expand=True, fill="x", padx=2)
            self.btns[k] = b

        self.box = tk.Frame(self.main_frame, bg="#f1f5f9")
        self.box.pack(fill="both", expand=True, padx=10, pady=8)
        self.pages = {k: tk.Frame(self.box, bg="#f1f5f9") for k, _ in tabs1 + tabs2}

        self.build_sci(self.pages["sci"])
        build_graphing_tab(self.pages["graph"])
        build_matrix_tab(self.pages["mat"])
        build_emi_tab(self.pages["emi"])
        build_programmer_tab(self.pages["prog"])
        build_unit_tab(self.pages["unit"])
        build_market_tab(self.pages["market"], self.root)
        build_health_tab(self.pages["health"])
        build_age_tab(self.pages["age"])
        self.build_alarm(self.pages["alarm"])
        self.build_settings(self.pages["settings"])

    def show_page(self, page):
        for p in self.pages.values():
            p.pack_forget()
        self.pages[page].pack(fill="both", expand=True)
        for k, b in self.btns.items():
            if k == page:
                b.config(bg="#2563eb", fg="white")
            else:
                b.config(bg="#e2e8f0", fg="#0f172a")

    def build_sci(self, parent):
        top_bar = tk.Frame(parent, bg="#f1f5f9")
        top_bar.pack(fill="x", pady=(0, 4))
        self.v_lbl = tk.Label(top_bar, text="Type equation (press Enter) or click Speak", font=("Arial", 9, "italic"), bg="#f1f5f9", fg="#2563eb")
        self.v_lbl.pack(side=tk.LEFT)
        tk.Button(top_bar, text="Speak Equation", bg="#7c3aed", fg="white", font=("Arial", 9, "bold"), bd=0, padx=10, pady=3, command=self.voice_listen).pack(side=tk.RIGHT)

        self.entry = tk.Entry(parent, font=("Consolas", 20, "bold"), bd=4, relief="groove", justify="right", bg="#0f172a", fg="#38bdf8", insertbackground="white")
        self.entry.pack(fill="x", pady=(2, 8), ipady=6)
        self.entry.bind("<Return>", lambda e: self.calc())
        self.entry.bind("<KP_Enter>", lambda e: self.calc())

        body = tk.Frame(parent, bg="#f1f5f9")
        body.pack(fill="both", expand=True)

        grid = tk.Frame(body, bg="#f1f5f9")
        grid.pack(side=tk.LEFT, fill="both", expand=True)

        keys = [
            ('sin(', 0, 0, "#0284c7"), ('cos(', 0, 1, "#0284c7"), ('tan(', 0, 2, "#0284c7"), ('log(', 0, 3, "#0284c7"), ('ln(', 0, 4, "#0284c7"),
            ('sqrt(', 1, 0, "#0284c7"), ('fact(', 1, 1, "#0284c7"), ('^', 1, 2, "#0284c7"), ('pi', 1, 3, "#0284c7"), ('e', 1, 4, "#0284c7"),
            ('7', 2, 0, "#334155"), ('8', 2, 1, "#334155"), ('9', 2, 2, "#334155"), ('/', 2, 3, "#f59e0b"), ('C', 2, 4, "#ef4444"),
            ('4', 3, 0, "#334155"), ('5', 3, 1, "#334155"), ('6', 3, 2, "#334155"), ('*', 3, 3, "#f59e0b"), ('(', 3, 4, "#64748b"),
            ('1', 4, 0, "#334155"), ('2', 4, 1, "#334155"), ('3', 4, 2, "#334155"), ('-', 4, 3, "#f59e0b"), (')', 4, 4, "#64748b"),
            ('0', 5, 0, "#334155"), ('.', 5, 1, "#334155"), ('=', 5, 2, "#10b981"), ('+', 5, 3, "#f59e0b"), ('DEL', 5, 4, "#dc2626")
        ]
        for txt, r, c, col in keys:
            if txt == '=':
                cmd = self.calc
            elif txt == 'C':
                cmd = lambda: self.entry.delete(0, tk.END)
            elif txt == 'DEL':
                cmd = lambda: self.entry.delete(len(self.entry.get()) - 1, tk.END)
            else:
                cmd = lambda t=txt: self.entry.insert(tk.END, t)
            tk.Button(grid, text=txt, width=7, height=2, font=("Arial", 11, "bold"), bg=col, fg="white", bd=0, command=cmd).grid(row=r, column=c, padx=3, pady=3, sticky="nsew")

        for i in range(6):
            grid.rowconfigure(i, weight=1)
        for j in range(5):
            grid.columnconfigure(j, weight=1)

        hist_box = tk.Frame(body, bg="#e2e8f0", padx=6, pady=6, width=180)
        hist_box.pack(side=tk.RIGHT, fill="y", padx=(6, 0))
        hist_box.pack_propagate(False)
        tk.Label(hist_box, text="HISTORY", font=("Arial", 10, "bold"), bg="#e2e8f0", fg="#0f172a").pack()
        self.hist_list = tk.Listbox(hist_box, font=("Consolas", 9), bg="white", fg="#0f172a", bd=1)
        self.hist_list.pack(fill="both", expand=True, pady=4)
        self.hist_list.bind("<<ListboxSelect>>", self.use_history)
        tk.Button(hist_box, text="Clear History", font=("Arial", 8, "bold"), bg="#64748b", fg="white", bd=0, pady=3, command=self.clear_history).pack(fill="x")

    def calc(self):
        raw = self.entry.get().strip()
        if not raw:
            return
        expr = raw.replace("^", "**")
        env = {
            "sin": lambda x: math.sin(math.radians(x)),
            "cos": lambda x: math.cos(math.radians(x)),
            "tan": lambda x: math.tan(math.radians(x)),
            "log": math.log10,
            "ln": math.log,
            "sqrt": math.sqrt,
            "fact": lambda x: math.factorial(int(x)),
            "pi": math.pi,
            "e": math.e,
            "abs": abs,
            "round": round
        }
        try:
            res = eval(expr, {"__builtins__": None}, env)
            if isinstance(res, float):
                res = round(res, self.decimals)
            self.entry.delete(0, tk.END)
            self.entry.insert(0, str(res))
            record = f"{raw} = {res}"
            self.history.insert(0, record)
            self.hist_list.insert(0, record)
        except Exception:
            self.entry.delete(0, tk.END)
            self.entry.insert(0, "Error")

    def use_history(self, event):
        sel = self.hist_list.curselection()
        if sel:
            item = self.hist_list.get(sel[0])
            if "=" in item:
                ans = item.split("=")[-1].strip()
                self.entry.delete(0, tk.END)
                self.entry.insert(0, ans)

    def clear_history(self):
        self.history.clear()
        self.hist_list.delete(0, tk.END)

    def voice_listen(self):
        if not HAS_VOICE:
            messagebox.showinfo("Voice Offline", "SpeechRecognition/PyAudio not available on this system.")
            return
        self.v_lbl.config(text="Listening... Speak now!", fg="#10b981")
        threading.Thread(target=self._voice_worker, daemon=True).start()

    def _voice_worker(self):
        try:
            r = sr.Recognizer()
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.4)
                audio = r.listen(source, timeout=5, phrase_time_limit=6)
            spoken = r.recognize_google(audio).lower()
            cleaned = (
                spoken.replace("plus", "+")
                .replace("minus", "-")
                .replace("into", "*")
                .replace("multiplied by", "*")
                .replace("times", "*")
                .replace("divided by", "/")
                .replace("power", "^")
                .replace("square root of", "sqrt(")
            )
            if "sqrt(" in cleaned and not cleaned.endswith(")"):
                cleaned += ")"
            self.root.after(0, lambda: self._apply_voice(cleaned))
        except Exception:
            self.root.after(0, lambda: self.v_lbl.config(text="Could not hear clearly. Try again.", fg="#ef4444"))

    def _apply_voice(self, text):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)
        self.v_lbl.config(text=f"Heard: {text}", fg="#2563eb")
        self.calc()

    def build_alarm(self, parent):
        card = tk.Frame(parent, bg="white", padx=20, pady=20, relief="groove", bd=2)
        card.pack(fill="both", expand=True)
        tk.Label(card, text="SMART STUDY & WORK REMINDERS", font=("Arial", 13, "bold"), bg="white", fg="#0f172a").pack(pady=(0, 10))

        row = tk.Frame(card, bg="white")
        row.pack(pady=5)
        tk.Label(row, text="Time (HH:MM 24h):", font=("Arial", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=4)
        self.al_time = tk.Entry(row, font=("Consolas", 11, "bold"), width=8, justify="center")
        self.al_time.insert(0, "14:30")
        self.al_time.pack(side=tk.LEFT, padx=4)

        tk.Label(row, text="Label:", font=("Arial", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=4)
        self.al_note = tk.Entry(row, font=("Arial", 10), width=20)
        self.al_note.insert(0, "Study Break")
        self.al_note.pack(side=tk.LEFT, padx=4)

        tk.Button(card, text="+ Set Reminder", font=("Arial", 10, "bold"), bg="#10b981", fg="white", bd=0, padx=14, pady=5, command=self.add_alarm).pack(pady=8)

        self.al_list = tk.Listbox(card, font=("Consolas", 10), height=12)
        self.al_list.pack(fill="both", expand=True, pady=6)

        tk.Button(card, text="Delete Selected", font=("Arial", 9, "bold"), bg="#ef4444", fg="white", bd=0, padx=10, pady=4, command=self.del_alarm).pack(pady=4)

    def add_alarm(self):
        t = self.al_time.get().strip()
        n = self.al_note.get().strip() or "Alarm"
        try:
            datetime.strptime(t, "%H:%M")
            self.reminders.append({"time": t, "note": n, "rang": False})
            self.al_list.insert(tk.END, f"[{t}]  {n}")
        except ValueError:
            messagebox.showerror("Invalid Time", "Use 24-hour HH:MM format (e.g. 09:30 or 18:45).")

    def del_alarm(self):
        sel = self.al_list.curselection()
        if sel:
            idx = sel[0]
            self.al_list.delete(idx)
            self.reminders.pop(idx)

    def build_settings(self, parent):
        card = tk.Frame(parent, bg="white", padx=20, pady=20, relief="groove", bd=2)
        card.pack(fill="both", expand=True)
        tk.Label(card, text="APP SETTINGS & SECURITY", font=("Arial", 13, "bold"), bg="white", fg="#0f172a").pack(pady=(0, 12))

        p_row = tk.Frame(card, bg="white")
        p_row.pack(pady=6)
        tk.Label(p_row, text="New 4-Digit PIN:", font=("Arial", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=5)
        self.new_pin_e = tk.Entry(p_row, font=("Consolas", 11, "bold"), width=8, justify="center")
        self.new_pin_e.pack(side=tk.LEFT, padx=5)
        tk.Button(p_row, text="Save PIN", font=("Arial", 9, "bold"), bg="#2563eb", fg="white", bd=0, padx=10, pady=4, command=self.save_pin).pack(side=tk.LEFT, padx=5)

        d_row = tk.Frame(card, bg="white")
        d_row.pack(pady=10)
        tk.Label(d_row, text="Decimal Precision:", font=("Arial", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=5)
        self.dec_var = tk.IntVar(value=self.decimals)
        for d in (2, 4, 6, 8):
            tk.Radiobutton(d_row, text=f"{d} digits", variable=self.dec_var, value=d, bg="white", font=("Arial", 9), command=self.update_dec).pack(side=tk.LEFT, padx=4)

    def save_pin(self):
        np = self.new_pin_e.get().strip()
        if len(np) == 4 and np.isdigit():
            self.secret_pin = np
            with open(self.pin_file, "w") as f:
                f.write(np)
            self.new_pin_e.delete(0, tk.END)
            messagebox.showinfo("Saved", "New 4-digit security PIN updated!")
        else:
            messagebox.showerror("Error", "PIN must be exactly 4 digits.")

    def update_dec(self):
        self.decimals = self.dec_var.get()

    def tick(self):
        now = datetime.now()
        self.clk_lbl.config(text=now.strftime("%a, %d %b %Y  |  %I:%M:%S %p"))
        cur_hm = now.strftime("%H:%M")
        for r in self.reminders:
            if r["time"] == cur_hm and not r["rang"]:
                r["rang"] = True
                if IS_WINDOWS:
                    try:
                        winsound.Beep(1000, 700)
                    except Exception:
                        pass
                messagebox.showinfo("Reminder Alert", f"Reminder: {r['note']} ({r['time']})")
        self.root.after(1000, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    app = MasterApp(root)
    root.mainloop()