"""
KLINIK ROSÉ - Aplikasi desktop klinik berbasis Python Tkinter.
- Klik Run di VS Code: jendela aplikasi langsung terbuka.
- Tidak memakai Flask, browser, SQLite, atau MySQL.
- Data disimpan otomatis di klinik_rose_data.json di folder file ini.
Catatan: aplikasi demo/pembelajaran, bukan untuk operasional medis nyata.
"""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import date, datetime

DATA_FILE = Path(__file__).with_name("klinik_rose_data.json")

PINK = "#D95F8D"
PINK_DARK = "#A83D69"
PINK_LIGHT = "#FCE8F0"
PINK_PALE = "#FFF6F9"
ROSE = "#F4B7CC"
BG = "#FFF8FA"
WHITE = "#FFFFFF"
TEXT = "#493642"
MUTED = "#927D89"
GREEN = "#3E9B78"
GOLD = "#C18A42"
RED = "#C85B67"
PURPLE = "#8872B8"

def default_data():
    return {
        "patients": [],
        "doctors": [
            {"id": 1, "name": "dr. Nadia Putri", "specialty": "Dokter Umum", "schedule": "Senin–Jumat · 08.00–14.00"},
            {"id": 2, "name": "dr. Raka Pratama", "specialty": "Dokter Anak", "schedule": "Senin–Rabu · 09.00–13.00"},
            {"id": 3, "name": "dr. Salsabila", "specialty": "Dokter Gigi", "schedule": "Selasa–Sabtu · 10.00–16.00"},
        ],
        "visits": [],
        "medicines": [
            {"id": 1, "name": "Paracetamol 500 mg", "category": "Tablet", "stock": 100, "unit": "tablet"},
            {"id": 2, "name": "Vitamin C", "category": "Vitamin", "stock": 60, "unit": "tablet"},
            {"id": 3, "name": "Oralit", "category": "Obat cair", "stock": 40, "unit": "sachet"},
        ],
        "dispensing": [],
        "transactions": []
    }

def load_data():
    if DATA_FILE.exists():
        try:
            saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            base = default_data()
            for key in base:
                if key not in saved:
                    saved[key] = base[key]
            return saved
        except Exception:
            messagebox.showwarning("Data", "File data tidak terbaca. Aplikasi memakai data awal.")
    return default_data()

def save_data():
    try:
        DATA_FILE.write_text(json.dumps(DATA, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as exc:
        messagebox.showerror("Gagal menyimpan", str(exc))

DATA = load_data()

def next_id(items):
    return max([x.get("id", 0) for x in items] or [0]) + 1

class KlinikRose:
    def __init__(self, root):
        self.root = root
        self.root.title("Klinik Rosé | Sistem Informasi Klinik")
        self.root.geometry("1220x760")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BG)
        self.current_page = "Dashboard"
        self.setup_style()
        self.build_shell()
        self.show_page("Dashboard")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", background=WHITE, foreground=TEXT, fieldbackground=WHITE,
                        rowheight=34, font=("Segoe UI", 10), borderwidth=0)
        style.configure("Treeview.Heading", background=PINK_LIGHT, foreground=PINK_DARK,
                        font=("Segoe UI", 9, "bold"), relief="flat", padding=(9, 10))
        style.map("Treeview", background=[("selected", "#F8D6E3")], foreground=[("selected", TEXT)])
        style.configure("TCombobox", padding=7, fieldbackground=WHITE, background=WHITE)
        style.configure("Vertical.TScrollbar", background=PINK_LIGHT, troughcolor=BG, arrowcolor=PINK_DARK)

    def build_shell(self):
        self.sidebar = tk.Frame(self.root, bg="#542D43", width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo = tk.Frame(self.sidebar, bg="#542D43")
        logo.pack(fill="x", padx=22, pady=(26, 28))
        tk.Label(logo, text="✿", font=("Segoe UI", 29), fg="#FFBBD1", bg="#542D43").pack(side="left")
        namebox = tk.Frame(logo, bg="#542D43")
        namebox.pack(side="left", padx=9)
        tk.Label(namebox, text="KLINIK ROSÉ", font=("Segoe UI", 16, "bold"),
                 fg="white", bg="#542D43").pack(anchor="w")
        tk.Label(namebox, text="CARE WITH LOVE", font=("Segoe UI", 8, "bold"),
                 fg="#EAB7CA", bg="#542D43").pack(anchor="w")

        tk.Label(self.sidebar, text="MENU UTAMA", font=("Segoe UI", 8, "bold"),
                 fg="#CFAEBE", bg="#542D43").pack(anchor="w", padx=24, pady=(0, 10))
        self.nav_buttons = {}
        menu = [
            ("Dashboard", "▦"),
            ("Data Pasien", "♡"),
            ("Data Dokter", "✚"),
            ("Pendaftaran", "▤"),
            ("Antrean", "◷"),
            ("Apotek & Obat", "✿"),
            ("Transaksi", "＄"),
        ]
        for label, symbol in menu:
            btn = tk.Button(self.sidebar, text=f"  {symbol}     {label}", anchor="w",
                            font=("Segoe UI", 10, "bold"), bd=0, relief="flat",
                            bg="#542D43", fg="#F7EAF0", activebackground="#75445F",
                            activeforeground="white", cursor="hand2",
                            padx=18, pady=13, command=lambda p=label: self.show_page(p))
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[label] = btn

        bottom = tk.Frame(self.sidebar, bg="#542D43")
        bottom.pack(side="bottom", fill="x", padx=22, pady=22)
        tk.Frame(bottom, bg="#81566D", height=1).pack(fill="x", pady=(0, 13))
        tk.Label(bottom, text="♥  Melayani dengan sepenuh hati", bg="#542D43",
                 fg="#EAB7CA", font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(bottom, text="Versi desktop · Data lokal", bg="#542D43",
                 fg="#B998A8", font=("Segoe UI", 8)).pack(anchor="w", pady=(5, 0))

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main, bg=WHITE, height=76)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.header_title = tk.Label(self.header, text="Dashboard", bg=WHITE, fg=TEXT,
                                     font=("Segoe UI", 17, "bold"))
        self.header_title.pack(side="left", padx=30)
        self.header_date = tk.Label(self.header, text=datetime.now().strftime("%A, %d %B %Y"),
                                    bg=WHITE, fg=MUTED, font=("Segoe UI", 9))
        self.header_date.pack(side="right", padx=30)
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=27, pady=23)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_page(self, page):
        self.current_page = page
        self.header_title.config(text=page)
        for label, btn in self.nav_buttons.items():
            btn.config(bg="#75445F" if label == page else "#542D43",
                       fg="white" if label == page else "#F7EAF0")
        self.clear_content()
        getattr(self, "page_" + {
            "Dashboard": "dashboard", "Data Pasien": "patients",
            "Data Dokter": "doctors", "Pendaftaran": "appointments",
            "Antrean": "queue", "Apotek & Obat": "pharmacy",
            "Transaksi": "transactions"
        }[page])()

    def page_heading(self, title, subtitle, action_text=None, action=None):
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", pady=(0, 17))
        left = tk.Frame(top, bg=BG)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(left, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))
        if action_text:
            self.button(top, action_text, action).pack(side="right", padx=(10, 0))

    def button(self, parent, text, command, secondary=False):
        return tk.Button(parent, text=text, command=command, cursor="hand2",
                         bg=PINK_LIGHT if secondary else PINK,
                         fg=PINK_DARK if secondary else WHITE,
                         activebackground=ROSE if secondary else PINK_DARK,
                         activeforeground=WHITE, relief="flat", bd=0,
                         font=("Segoe UI", 9, "bold"), padx=15, pady=9)

    def card(self, parent, label, value, note, accent=PINK):
        frame = tk.Frame(parent, bg=WHITE, highlightbackground="#F1DFE7", highlightthickness=1)
        tk.Frame(frame, bg=accent, width=5).pack(side="left", fill="y")
        body = tk.Frame(frame, bg=WHITE)
        body.pack(side="left", fill="both", expand=True, padx=15, pady=13)
        tk.Label(body, text=label.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(body, text=str(value), bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(5, 1))
        tk.Label(body, text=note, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        return frame

    def panel(self, parent, title):
        outer = tk.Frame(parent, bg=WHITE, highlightbackground="#F1DFE7", highlightthickness=1)
        tk.Label(outer, text=title, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=17, pady=(14, 10))
        return outer

    def make_table(self, parent, columns, headings, height=9):
        wrap = tk.Frame(parent, bg=WHITE)
        wrap.pack(fill="both", expand=True, padx=13, pady=(0, 13))
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=120, anchor="w")
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def page_dashboard(self):
        today = date.today().isoformat()
        visits = [v for v in DATA["visits"] if v["date"] == today]
        waiting = sum(v["status"] == "Menunggu" for v in visits)
        self.page_heading("Selamat datang di Klinik Rosé ✿",
                          "Ringkasan pelayanan dan aktivitas klinik hari ini.")
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", pady=(0, 18))
        stats = [
            ("Total Pasien", len(DATA["patients"]), "Pasien terdaftar", PINK),
            ("Dokter Aktif", len(DATA["doctors"]), "Tenaga medis", PURPLE),
            ("Kunjungan Hari Ini", len(visits), "Pendaftaran hari ini", GOLD),
            ("Antrean Menunggu", waiting, "Perlu dilayani", GREEN),
        ]
        for i, item in enumerate(stats):
            c = self.card(cards, *item)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            cards.grid_columnconfigure(i, weight=1, uniform="cards")

        lower = tk.Frame(self.content, bg=BG)
        lower.pack(fill="both", expand=True)
        recent_panel = self.panel(lower, "  Aktivitas kunjungan terbaru")
        recent_panel.pack(side="left", fill="both", expand=True, padx=(0, 9))
        tree = self.make_table(recent_panel, ("queue", "patient", "doctor", "time", "status"),
                               ("ANTREAN", "NAMA PASIEN", "DOKTER", "JADWAL", "STATUS"), 10)
        for v in sorted(DATA["visits"], key=lambda x: x["id"], reverse=True)[:12]:
            tree.insert("", "end", values=(v["queue"], v["patient_name"], v["doctor_name"],
                                           f"{v['date']} {v['time']}", v["status"]))
        quick = self.panel(lower, "  Akses cepat")
        quick.pack(side="right", fill="y", padx=(9, 0))
        tk.Label(quick, text="Apa yang ingin dilakukan?", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(4, 12))
        for text, cmd in [
            ("＋  Tambah Pasien", lambda: self.patient_form()),
            ("▤  Pendaftaran Baru", lambda: self.appointment_form()),
            ("◷  Lihat Antrean", lambda: self.show_page("Antrean")),
            ("✿  Loket Apotek", lambda: self.show_page("Apotek & Obat")),
        ]:
            self.button(quick, text, cmd, True).pack(fill="x", padx=15, pady=5)

    def page_patients(self):
        self.page_heading("Data Pasien", "Kelola identitas dan informasi pasien.",
                          "＋ Tambah Pasien", self.patient_form)
        panel = self.panel(self.content, "  Daftar pasien terdaftar")
        panel.pack(fill="both", expand=True)
        tree = self.make_table(panel, ("id", "name", "nik", "gender", "phone", "birth"),
                               ("ID", "NAMA LENGKAP", "NIK", "JENIS KELAMIN", "TELEPON", "TGL LAHIR"), 14)
        for p in reversed(DATA["patients"]):
            tree.insert("", "end", values=(p["id"], p["name"], p.get("nik", ""),
                                           p.get("gender", ""), p.get("phone", ""), p.get("birth", "")))

    def patient_form(self):
        self.form_window("Tambah Pasien Baru", [
            ("Nama lengkap *", "name"), ("NIK", "nik"), ("Jenis kelamin", "gender"),
            ("Nomor telepon", "phone"), ("Tanggal lahir (YYYY-MM-DD)", "birth"),
            ("Alamat", "address")
        ], self.save_patient, choices={"gender": ["Perempuan", "Laki-laki"]})

    def save_patient(self, values):
        if not values["name"].strip():
            messagebox.showwarning("Data belum lengkap", "Nama pasien wajib diisi.")
            return False
        DATA["patients"].append({
            "id": next_id(DATA["patients"]), "name": values["name"].strip(),
            "nik": values["nik"], "gender": values["gender"], "phone": values["phone"],
            "birth": values["birth"], "address": values["address"]
        })
        save_data()
        self.show_page("Data Pasien")
        return True

    def page_doctors(self):
        self.page_heading("Data Dokter", "Daftar tenaga medis dan jadwal praktik.")
        panel = self.panel(self.content, "  Dokter dan jadwal layanan")
        panel.pack(fill="both", expand=True)
        tree = self.make_table(panel, ("name", "specialty", "schedule"),
                               ("NAMA DOKTER", "SPESIALISASI", "JADWAL PRAKTIK"), 14)
        for d in DATA["doctors"]:
            tree.insert("", "end", values=(d["name"], d["specialty"], d["schedule"]))

    def page_appointments(self):
        self.page_heading("Pendaftaran Kunjungan", "Daftarkan pasien untuk pemeriksaan dokter.",
                          "＋ Pendaftaran Baru", self.appointment_form)
        panel = self.panel(self.content, "  Riwayat pendaftaran")
        panel.pack(fill="both", expand=True)
        tree = self.make_table(panel, ("queue", "patient", "doctor", "date", "time", "status"),
                               ("NOMOR", "PASIEN", "DOKTER", "TANGGAL", "JAM", "STATUS"), 14)
        for v in reversed(DATA["visits"]):
            tree.insert("", "end", values=(v["queue"], v["patient_name"], v["doctor_name"],
                                           v["date"], v["time"], v["status"]))

    def appointment_form(self):
        if not DATA["patients"]:
            messagebox.showinfo("Pasien belum ada", "Tambahkan data pasien terlebih dahulu.")
            self.show_page("Data Pasien")
            return
        self.form_window("Pendaftaran Kunjungan", [
            ("Pilih pasien", "patient"), ("Pilih dokter", "doctor"),
            ("Tanggal (YYYY-MM-DD)", "date"), ("Jam (HH:MM)", "time"),
            ("Keluhan pasien", "complaint")
        ], self.save_appointment,
        choices={
            "patient": [f'{p["id"]} - {p["name"]}' for p in DATA["patients"]],
            "doctor": [f'{d["id"]} - {d["name"]} ({d["specialty"]})' for d in DATA["doctors"]]
        }, defaults={"date": date.today().isoformat()})

    def save_appointment(self, values):
        try:
            patient_id = int(values["patient"].split(" - ")[0])
            doctor_id = int(values["doctor"].split(" - ")[0])
            datetime.strptime(values["date"], "%Y-%m-%d")
            datetime.strptime(values["time"], "%H:%M")
            patient = next(p for p in DATA["patients"] if p["id"] == patient_id)
            doctor = next(d for d in DATA["doctors"] if d["id"] == doctor_id)
        except Exception:
            messagebox.showwarning("Periksa data", "Pilih pasien/dokter dan isi tanggal serta jam dengan benar.")
            return False
        number = 1 + sum(v["date"] == values["date"] for v in DATA["visits"])
        DATA["visits"].append({
            "id": next_id(DATA["visits"]), "patient_name": patient["name"],
            "doctor_name": doctor["name"], "date": values["date"], "time": values["time"],
            "complaint": values["complaint"], "queue": f"A-{number:03d}", "status": "Menunggu"
        })
        save_data()
        messagebox.showinfo("Pendaftaran berhasil", f"Pasien berhasil didaftarkan.\\nNomor antrean: A-{number:03d}")
        self.show_page("Antrean")
        return True

    def page_queue(self):
        today = date.today().isoformat()
        visits = [v for v in DATA["visits"] if v["date"] == today]
        waiting = sum(v["status"] == "Menunggu" for v in visits)
        called = next((v for v in reversed(visits) if v["status"] == "Dipanggil"), None)
        self.page_heading("Sistem Antrean", f"Antrean pelayanan hari ini · {today}",
                          "＋ Daftarkan Pasien", self.appointment_form)
        summary = tk.Frame(self.content, bg=BG)
        summary.pack(fill="x", pady=(0, 15))
        self.card(summary, "Menunggu", waiting, "Pasien dalam antrean", GOLD).pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.card(summary, "Sedang Dipanggil", called["queue"] if called else "—",
                  called["patient_name"] if called else "Belum ada panggilan", GREEN).pack(side="left", fill="x", expand=True, padx=8)
        self.card(summary, "Selesai", sum(v["status"] == "Selesai" for v in visits),
                  "Kunjungan selesai", PURPLE).pack(side="left", fill="x", expand=True, padx=(8, 0))
        panel = self.panel(self.content, "  Daftar antrean hari ini")
        panel.pack(fill="both", expand=True)
        tree = self.make_table(panel, ("id", "queue", "patient", "doctor", "time", "status"),
                               ("ID", "NOMOR", "PASIEN", "DOKTER", "JAM", "STATUS"), 10)
        for v in visits:
            tree.insert("", "end", iid=str(v["id"]), values=(v["id"], v["queue"], v["patient_name"],
                         v["doctor_name"], v["time"], v["status"]))
        actions = tk.Frame(panel, bg=WHITE)
        actions.pack(fill="x", padx=14, pady=(0, 13))
        self.button(actions, "▶ Panggil Pasien", lambda: self.change_queue(tree, "Dipanggil")).pack(side="left", padx=(0, 7))
        self.button(actions, "✓ Tandai Selesai", lambda: self.change_queue(tree, "Selesai"), True).pack(side="left")

    def change_queue(self, tree, status):
        selected = tree.selection()
        if not selected:
            messagebox.showinfo("Pilih antrean", "Pilih satu pasien dari tabel terlebih dahulu.")
            return
        visit_id = int(selected[0])
        visit = next((v for v in DATA["visits"] if v["id"] == visit_id), None)
        if not visit:
            return
        if status == "Dipanggil":
            for v in DATA["visits"]:
                if v["date"] == visit["date"] and v["status"] == "Dipanggil":
                    v["status"] = "Menunggu"
        visit["status"] = status
        save_data()
        self.show_page("Antrean")

    def page_pharmacy(self):
        self.page_heading("Apotek & Pengambilan Obat", "Kelola stok obat dan catat penyerahan obat.",
                          "＋ Tambah Obat", self.medicine_form)
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="both", expand=True)
        stock_panel = self.panel(top, "  Persediaan obat")
        stock_panel.pack(fill="both", expand=True, pady=(0, 13))
        tree = self.make_table(stock_panel, ("name", "category", "stock", "unit", "condition"),
                               ("NAMA OBAT", "KATEGORI", "STOK", "SATUAN", "KETERANGAN"), 6)
        for m in DATA["medicines"]:
            tree.insert("", "end", values=(m["name"], m["category"], m["stock"], m["unit"],
                         "Tersedia" if m["stock"] > 5 else "Stok menipis"))
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x", pady=(0, 13))
        take = self.panel(row, "  Loket pengambilan obat")
        take.pack(side="left", fill="both", expand=True, padx=(0, 8))
        hist = self.panel(row, "  Riwayat pengambilan")
        hist.pack(side="left", fill="both", expand=True, padx=(8, 0))
        if DATA["patients"] and any(m["stock"] > 0 for m in DATA["medicines"]):
            self.button(take, "Ambil / Serahkan Obat", self.dispense_form).pack(anchor="w", padx=15, pady=(0, 15))
        else:
            tk.Label(take, text="Tambahkan pasien dan stok obat terlebih dahulu.",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=15, pady=(0, 15))
        hist_tree = self.make_table(hist, ("date", "patient", "medicine", "qty"),
                                    ("TANGGAL", "PASIEN", "OBAT", "JUMLAH"), 5)
        for x in reversed(DATA["dispensing"][-20:]):
            hist_tree.insert("", "end", values=(x["date"], x["patient"], x["medicine"], x["qty"]))

    def medicine_form(self):
        self.form_window("Tambah Obat ke Stok", [
            ("Nama obat *", "name"), ("Kategori", "category"),
            ("Jumlah stok", "stock"), ("Satuan", "unit")
        ], self.save_medicine, defaults={"stock": "0", "unit": "tablet"})

    def save_medicine(self, values):
        try:
            name = values["name"].strip()
            stock = int(values["stock"])
            if not name or stock < 0:
                raise ValueError
        except Exception:
            messagebox.showwarning("Data tidak valid", "Isi nama obat dan stok berupa angka 0 atau lebih.")
            return False
        DATA["medicines"].append({"id": next_id(DATA["medicines"]), "name": name,
                                  "category": values["category"], "stock": stock,
                                  "unit": values["unit"] or "tablet"})
        save_data()
        self.show_page("Apotek & Obat")
        return True

    def dispense_form(self):
        patients = [f'{p["id"]} - {p["name"]}' for p in DATA["patients"]]
        medicines = [f'{m["id"]} - {m["name"]} (stok {m["stock"]})' for m in DATA["medicines"] if m["stock"] > 0]
        self.form_window("Form Pengambilan Obat", [
            ("Pasien", "patient"), ("Obat", "medicine"),
            ("Jumlah yang diberikan", "qty"), ("Catatan resep/instruksi", "notes")
        ], self.save_dispensing, choices={"patient": patients, "medicine": medicines},
        defaults={"qty": "1"})

    def save_dispensing(self, values):
        try:
            patient_id = int(values["patient"].split(" - ")[0])
            medicine_id = int(values["medicine"].split(" - ")[0])
            qty = int(values["qty"])
            patient = next(p for p in DATA["patients"] if p["id"] == patient_id)
            medicine = next(m for m in DATA["medicines"] if m["id"] == medicine_id)
            if qty < 1 or qty > medicine["stock"]:
                raise ValueError
        except Exception:
            messagebox.showwarning("Tidak bisa diproses", "Periksa pasien, obat, jumlah, dan ketersediaan stok.")
            return False
        medicine["stock"] -= qty
        DATA["dispensing"].append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "patient": patient["name"], "medicine": medicine["name"],
            "qty": f"{qty} {medicine['unit']}", "notes": values["notes"]
        })
        save_data()
        messagebox.showinfo("Berhasil", "Pengambilan obat tercatat. Stok obat otomatis berkurang.")
        self.show_page("Apotek & Obat")
        return True

    def page_transactions(self):
        today = date.today().isoformat()
        todays = [t for t in DATA["transactions"] if t["date"].startswith(today)]
        total_today = sum(int(t["amount"]) for t in todays)
        self.page_heading("Transaksi & Kasir", "Catat pembayaran layanan klinik dan pantau riwayat transaksi.",
                          "＋ Transaksi Baru", self.transaction_form)
        summary = tk.Frame(self.content, bg=BG)
        summary.pack(fill="x", pady=(0, 15))
        self.card(summary, "Transaksi Hari Ini", len(todays), "Jumlah pembayaran tercatat", PINK).pack(
            side="left", fill="x", expand=True, padx=(0, 8))
        self.card(summary, "Pendapatan Hari Ini", f"Rp {total_today:,.0f}".replace(",", "."),
                  "Total transaksi hari ini", GREEN).pack(side="left", fill="x", expand=True, padx=8)
        self.card(summary, "Total Riwayat", len(DATA["transactions"]),
                  "Semua transaksi tersimpan", PURPLE).pack(side="left", fill="x", expand=True, padx=(8, 0))
        panel = self.panel(self.content, "  Riwayat transaksi pembayaran")
        panel.pack(fill="both", expand=True)
        tree = self.make_table(panel, ("invoice", "date", "patient", "service", "method", "amount", "status"),
                               ("NO. INVOICE", "TANGGAL", "PASIEN", "KETERANGAN", "METODE", "JUMLAH", "STATUS"), 12)
        for t in reversed(DATA["transactions"]):
            amount = f"Rp {int(t['amount']):,}".replace(",", ".")
            tree.insert("", "end", values=(t["invoice"], t["date"], t["patient"],
                         t["service"], t["method"], amount, t.get("status", "Lunas")))

    def transaction_form(self):
        if not DATA["patients"]:
            messagebox.showinfo("Pasien belum ada", "Tambahkan data pasien sebelum membuat transaksi.")
            self.show_page("Data Pasien")
            return
        patient_choices = [f'{p["id"]} - {p["name"]}' for p in DATA["patients"]]
        self.form_window("Input Transaksi Pembayaran", [
            ("Pasien", "patient"), ("Jenis layanan", "service"),
            ("Keterangan transaksi", "description"),
            ("Jumlah pembayaran (Rupiah)", "amount"),
            ("Metode pembayaran", "method"), ("Catatan", "notes")
        ], self.save_transaction, choices={
            "patient": patient_choices,
            "service": ["Konsultasi dokter", "Pemeriksaan laboratorium", "Tindakan medis",
                        "Pembelian obat", "Administrasi", "Lainnya"],
            "method": ["Tunai", "Transfer bank", "QRIS", "Kartu debit/kredit"]
        }, defaults={"amount": "0"})

    def save_transaction(self, values):
        try:
            patient_id = int(values["patient"].split(" - ")[0])
            patient = next(p for p in DATA["patients"] if p["id"] == patient_id)
            amount = int(values["amount"].replace(".", "").replace(",", "").replace("Rp", "").strip())
            if amount <= 0 or not values["description"].strip():
                raise ValueError
        except Exception:
            messagebox.showwarning("Data transaksi belum valid",
                "Pilih pasien, isi keterangan, dan masukkan jumlah pembayaran lebih dari 0.")
            return False
        now = datetime.now()
        invoice = f"INV-{now.strftime('%Y%m%d')}-{len(DATA['transactions']) + 1:04d}"
        DATA["transactions"].append({
            "id": next_id(DATA["transactions"]), "invoice": invoice,
            "date": now.strftime("%Y-%m-%d %H:%M"), "patient": patient["name"],
            "patient_id": patient_id, "service": values["service"],
            "description": values["description"].strip(), "amount": amount,
            "method": values["method"], "notes": values["notes"], "status": "Lunas"
        })
        save_data()
        messagebox.showinfo("Transaksi berhasil",
            f"Pembayaran berhasil dicatat.\\nNomor invoice: {invoice}\\nTotal: Rp {amount:,}".replace(",", "."))
        self.show_page("Transaksi")
        return True

    def form_window(self, title, fields, on_save, choices=None, defaults=None):
        choices = choices or {}
        defaults = defaults or {}
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        width = 490
        height = min(620, 155 + len(fields) * 72)
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - height) // 2
        win.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")
        tk.Frame(win, bg=PINK, height=7).pack(fill="x")
        tk.Label(win, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=25, pady=(18, 3))
        tk.Label(win, text="Lengkapi informasi di bawah ini.", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=25, pady=(0, 13))
        form = tk.Frame(win, bg=BG)
        form.pack(fill="both", expand=True, padx=25)
        vars_ = {}
        for label, key in fields:
            tk.Label(form, text=label, bg=BG, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(7, 4))
            if key in choices:
                var = tk.StringVar(value=defaults.get(key, choices[key][0] if choices[key] else ""))
                widget = ttk.Combobox(form, textvariable=var, values=choices[key], state="readonly", font=("Segoe UI", 9))
            else:
                var = tk.StringVar(value=defaults.get(key, ""))
                widget = tk.Entry(form, textvariable=var, font=("Segoe UI", 10), relief="flat",
                                  bg=WHITE, fg=TEXT, highlightthickness=1,
                                  highlightbackground="#EAD7E0", highlightcolor=PINK)
            widget.pack(fill="x", ipady=7)
            vars_[key] = var
        buttons = tk.Frame(win, bg=BG)
        buttons.pack(fill="x", padx=25, pady=20)
        def submit():
            values = {key: var.get().strip() for key, var in vars_.items()}
            if on_save(values):
                win.destroy()
        self.button(buttons, "Simpan Data", submit).pack(side="right")
        self.button(buttons, "Batal", win.destroy, True).pack(side="right", padx=8)

    def on_close(self):
        save_data()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = KlinikRose(root)
    root.mainloop()
