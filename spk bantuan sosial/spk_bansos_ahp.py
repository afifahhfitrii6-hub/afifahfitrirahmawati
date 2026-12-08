
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math


# ==========================================
# DATABASE
# ==========================================

class Database:

    def __init__(self):
        self.conn = sqlite3.connect("bansos_ahp.db")
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS penerima (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT,
                umur INTEGER,
                pekerjaan TEXT,
                pendapatan INTEGER,
                status TEXT,
                rumah TEXT,
                pendidikan TEXT,
                disabilitas TEXT,
                aset TEXT,
                tanggungan INTEGER
            )
        """)
        self.conn.commit()

    def tambah(self, data):
        self.conn.execute("""
            INSERT INTO penerima
            (nama, umur, pekerjaan, pendapatan, status,
             rumah, pendidikan, disabilitas, aset, tanggungan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        self.conn.commit()

    def tampil(self):
        return self.conn.execute(
            "SELECT * FROM penerima ORDER BY id DESC"
        ).fetchall()

    def edit(self, data, id):
        self.conn.execute("""
            UPDATE penerima SET
            nama=?, umur=?, pekerjaan=?, pendapatan=?,
            status=?, rumah=?, pendidikan=?,
            disabilitas=?, aset=?, tanggungan=?
            WHERE id=?
        """, data + (id,))
        self.conn.commit()

    def hapus(self, id):
        self.conn.execute(
            "DELETE FROM penerima WHERE id=?", (id,)
        )
        self.conn.commit()


# ==========================================
# PENERIMA BANSOS
# ==========================================

class PenerimaBansos:

    def __init__(self, data):
        self.data = data

    def nilai_kriteria(self):

        nama, umur, pekerjaan, pendapatan, status, rumah, pendidikan, disabilitas, aset, tanggungan = self.data

        umur = int(umur)
        pendapatan = int(pendapatan)
        tanggungan = int(tanggungan)

        c1 = (
            5 if umur >= 60 else
            4 if umur <= 5 else
            3 if umur <= 17 else 2
        )

        c2 = {
            "Tidak bekerja": 5,
            "Buruh harian": 4,
            "Pekerja informal": 3,
            "Karyawan tetap": 2,
            "PNS": 1
        }[pekerjaan]

        c3 = (
            5 if pendapatan <= 500000 else
            4 if pendapatan <= 1000000 else
            3 if pendapatan <= 2000000 else
            2 if pendapatan <= 3000000 else 1
        )

        c4 = {
            "Belum kawin": 2,
            "Kawin": 3,
            "Cerai hidup": 5,
            "Cerai mati": 5
        }[status]

        c5 = {
            "Tidak layak": 5,
            "Kurang layak": 4,
            "Sederhana": 3,
            "Layak": 2,
            "Sangat layak": 1
        }[rumah]

        c6 = {
            "Tidak sekolah": 5,
            "SD": 4,
            "SMP": 3,
            "SMA/SMK": 2,
            "Perguruan tinggi": 1
        }[pendidikan]

        c7 = 5 if disabilitas == "Ya" else 1

        c8 = {
            "Tidak memiliki aset": 5,
            "Aset sangat terbatas": 4,
            "Sepeda motor": 3,
            "Kendaraan dan aset lain": 2,
            "Mobil atau tanah lebih": 1
        }[aset]

        c9 = (
            1 if tanggungan == 0 else
            2 if tanggungan == 1 else
            3 if tanggungan <= 3 else
            4 if tanggungan <= 5 else 5
        )

        return [c1, c2, c3, c4, c5, c6, c7, c8, c9]


# ==========================================
# METODE AHP
# ==========================================

class AHP:

    def __init__(self):

        self.kriteria = [
            "Umur", "Pekerjaan", "Pendapatan",
            "Status", "Rumah", "Pendidikan",
            "Disabilitas", "Aset", "Tanggungan"
        ]

        # Bobot prioritas contoh
        self.prioritas = [
            0.10, 0.10, 0.20,
            0.05, 0.15, 0.05,
            0.15, 0.10, 0.10
        ]

        # Matriks perbandingan berpasangan
        self.matriks = [
            [
                self.prioritas[i] / self.prioritas[j]
                for j in range(9)
            ]
            for i in range(9)
        ]

    def hitung_bobot(self):

        n = 9
        rata = []

        for i in range(n):

            hasil = 1

            for j in range(n):
                hasil *= self.matriks[i][j]

            rata.append(hasil ** (1 / n))

        total = sum(rata)

        return [x / total for x in rata]

    def konsistensi(self, bobot):

        n = 9

        lambda_max = sum(
            sum(self.matriks[i]) * bobot[i]
            for i in range(n)
        )

        ci = (lambda_max - n) / (n - 1)

        ri = 1.45

        cr = ci / ri

        return lambda_max, ci, cr

    def perangkingan(self, data):

        if not data:
            return []

        bobot = self.hitung_bobot()

        matriks = [
            PenerimaBansos(row[1:]).nilai_kriteria()
            for row in data
        ]

        normalisasi = []

        for j in range(9):

            total = sum(row[j] for row in matriks)

            normalisasi.append([
                row[j] / total if total else 0
                for row in matriks
            ])

        hasil = []

        for i in range(len(data)):

            nilai = sum(
                normalisasi[j][i] * bobot[j]
                for j in range(9)
            )

            hasil.append({
                "nama": data[i][1],
                "nilai": nilai
            })

        hasil.sort(
            key=lambda x: x["nilai"],
            reverse=True
        )

        for i, item in enumerate(hasil, 1):
            item["ranking"] = i

        return hasil


# ==========================================
# APLIKASI DESKTOP
# ==========================================

class AplikasiBansos:

    # Warna soft pink
    PINK = "#E8A7BD"
    DARK = "#A85F7C"
    LIGHT = "#FFF1F5"
    BG = "#FFF8FA"
    WHITE = "#FFFFFF"
    TEXT = "#614451"
    MUTED = "#987F8A"
    BORDER = "#F0DCE4"

    def __init__(self, root):

        self.root = root
        self.root.title("SPK Bantuan Sosial - AHP")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 680)
        self.root.configure(bg=self.BG)

        self.db = Database()
        self.ahp = AHP()
        self.selected_id = None

        self.entries = {}

        self.style()
        self.buat_layout()
        self.tampilkan_data()

    # ======================================
    # STYLE
    # ======================================

    def style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=self.WHITE,
            foreground=self.TEXT,
            rowheight=32,
            fieldbackground=self.WHITE,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Treeview.Heading",
            background="#F8E1E9",
            foreground=self.DARK,
            font=("Segoe UI", 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#F2CFDC")],
            foreground=[("selected", self.TEXT)]
        )

        style.configure(
            "TCombobox",
            padding=6
        )

    # ======================================
    # LAYOUT UTAMA
    # ======================================

    def buat_layout(self):

        # SIDEBAR
        sidebar = tk.Frame(
            self.root,
            bg="#F5DCE5",
            width=220
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="✿  BANSOS APP",
            font=("Segoe UI", 17, "bold"),
            bg="#F5DCE5",
            fg=self.DARK
        ).pack(pady=(30, 5))

        tk.Label(
            sidebar,
            text="SISTEM PENDUKUNG KEPUTUSAN",
            font=("Segoe UI", 8),
            bg="#F5DCE5",
            fg=self.MUTED
        ).pack(pady=(0, 35))

        self.menu(sidebar, "⌂   Dashboard", self.dashboard)
        self.menu(sidebar, "＋   Tambah Data", self.fokus_form)
        self.menu(sidebar, "▤   Data Penerima", self.fokus_tabel)
        self.menu(sidebar, "◈   Perhitungan AHP", self.hitung)

        tk.Frame(
            sidebar,
            bg="#F5DCE5"
        ).pack(expand=True)

        tk.Label(
            sidebar,
            text="SPK BANTUAN SOSIAL\nMetode AHP",
            bg="#F5DCE5",
            fg=self.MUTED,
            font=("Segoe UI", 9),
            justify="center"
        ).pack(pady=25)

        # AREA UTAMA
        self.main = tk.Frame(
            self.root,
            bg=self.BG
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.header()

        self.konten = tk.Frame(
            self.main,
            bg=self.BG
        )

        self.konten.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=12
        )

        self.buat_dashboard()

    # ======================================
    # HEADER
    # ======================================

    def header(self):

        header = tk.Frame(
            self.main,
            bg=self.WHITE,
            height=75
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Dashboard Sistem Bantuan Sosial",
            font=("Segoe UI", 16, "bold"),
            bg=self.WHITE,
            fg=self.TEXT
        ).pack(side="left", padx=25, pady=20)

        tk.Label(
            header,
            text="METODE AHP",
            bg="#F8E1E9",
            fg=self.DARK,
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=7
        ).pack(side="right", padx=25)

    # ======================================
    # MENU SIDEBAR
    # ======================================

    def menu(self, parent, teks, fungsi):

        tk.Button(
            parent,
            text=teks,
            command=fungsi,
            bg="#F5DCE5",
            fg=self.TEXT,
            activebackground="#E8B8C9",
            activeforeground=self.DARK,
            font=("Segoe UI", 10),
            anchor="w",
            padx=20,
            pady=13,
            relief="flat",
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=4)

    # ======================================
    # DASHBOARD
    # ======================================

    def buat_dashboard(self):

        tk.Label(
            self.konten,
            text="Selamat Datang!",
            font=("Segoe UI", 19, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w")

        tk.Label(
            self.konten,
            text="Kelola data calon penerima bantuan sosial dengan metode AHP.",
            font=("Segoe UI", 10),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w", pady=(3, 15))

        cards = tk.Frame(
            self.konten,
            bg=self.BG
        )

        cards.pack(fill="x", pady=5)

        self.card_widgets = []

        card_data = [
            ("TOTAL PENERIMA", "0"),
            ("JUMLAH KRITERIA", "9"),
            ("METODE", "AHP")
        ]

        for title, value in card_data:

            card = tk.Frame(
                cards,
                bg=self.WHITE,
                highlightbackground=self.BORDER,
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="x",
                expand=True,
                padx=5,
                ipady=15
            )

            tk.Label(
                card,
                text=title,
                bg=self.WHITE,
                fg=self.MUTED,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", padx=15, pady=(12, 5))

            label = tk.Label(
                card,
                text=value,
                bg=self.WHITE,
                fg=self.DARK,
                font=("Segoe UI", 23, "bold")
            )

            label.pack(anchor="w", padx=15, pady=(0, 10))

            self.card_widgets.append(label)

        # FORM
        self.form = tk.LabelFrame(
            self.konten,
            text="  FORM DATA CALON PENERIMA  ",
            bg=self.WHITE,
            fg=self.DARK,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10
        )

        self.form.pack(fill="x", pady=12)

        fields = [
            ("Nama", "entry"),
            ("Umur", "entry"),
            ("Pekerjaan", [
                "Tidak bekerja", "Buruh harian",
                "Pekerja informal", "Karyawan tetap", "PNS"
            ]),
            ("Pendapatan", "entry"),
            ("Status", [
                "Belum kawin", "Kawin",
                "Cerai hidup", "Cerai mati"
            ]),
            ("Rumah", [
                "Tidak layak", "Kurang layak",
                "Sederhana", "Layak", "Sangat layak"
            ]),
            ("Pendidikan", [
                "Tidak sekolah", "SD", "SMP",
                "SMA/SMK", "Perguruan tinggi"
            ]),
            ("Disabilitas", ["Ya", "Tidak"]),
            ("Aset", [
                "Tidak memiliki aset",
                "Aset sangat terbatas",
                "Sepeda motor",
                "Kendaraan dan aset lain",
                "Mobil atau tanah lebih"
            ]),
            ("Tanggungan", "entry")
        ]

        for i, (nama, tipe) in enumerate(fields):

            baris = i // 5
            kolom = (i % 5) * 2

            tk.Label(
                self.form,
                text=nama,
                bg=self.WHITE,
                fg=self.TEXT,
                font=("Segoe UI", 9)
            ).grid(
                row=baris * 2,
                column=kolom,
                sticky="w",
                padx=7,
                pady=4
            )

            if tipe == "entry":

                widget = tk.Entry(
                    self.form,
                    width=18,
                    bg=self.BG,
                    fg=self.TEXT,
                    relief="flat",
                    font=("Segoe UI", 9),
                    highlightthickness=1,
                    highlightbackground=self.BORDER
                )

            else:

                widget = ttk.Combobox(
                    self.form,
                    values=tipe,
                    width=16,
                    state="readonly"
                )

                widget.current(0)

            widget.grid(
                row=baris * 2 + 1,
                column=kolom,
                padx=7,
                pady=(0, 9)
            )

            self.entries[nama] = widget

        # BUTTONS
        buttons = tk.Frame(
            self.konten,
            bg=self.BG
        )

        buttons.pack(fill="x", pady=3)

        self.tombol(buttons, "Tambah Data", self.tambah)
        self.tombol(buttons, "Edit Data", self.edit)
        self.tombol(buttons, "Hapus Data", self.hapus)
        self.tombol(buttons, "Reset", self.reset, "#B99AA8")
        self.tombol(buttons, "Proses AHP", self.hitung, self.DARK)

        # TABLE
        self.table_frame = tk.LabelFrame(
            self.konten,
            text="  DATA CALON PENERIMA BANTUAN  ",
            bg=self.WHITE,
            fg=self.DARK,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8
        )

        self.table_frame.pack(
            fill="both",
            expand=True,
            pady=12
        )

        self.buat_tabel()

    # ======================================
    # BUTTON STYLE
    # ======================================

    def tombol(self, parent, teks, fungsi, warna=None):

        warna = warna or self.PINK

        tk.Button(
            parent,
            text=teks,
            command=fungsi,
            bg=warna,
            fg="white",
            activebackground=self.DARK,
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=13,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=4)

    # ======================================
    # TABEL DATA
    # ======================================

    def buat_tabel(self):

        columns = (
            "ID", "Nama", "Umur", "Pekerjaan",
            "Pendapatan", "Status", "Rumah",
            "Pendidikan", "Disabilitas",
            "Aset", "Tanggungan"
        )

        self.tree = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            height=6
        )

        for col in columns:

            self.tree.heading(col, text=col)

            self.tree.column(
                col,
                width=100,
                anchor="center"
            )

        self.tree.column("ID", width=40)

        scroll = ttk.Scrollbar(
            self.table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scroll.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scroll.pack(side="right", fill="y")

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.pilih_data
        )

    def tampilkan_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db.tampil()

        for row in data:
            self.tree.insert(
                "", "end", values=row
            )

        self.card_widgets[0].config(
            text=str(len(data))
        )

    # ======================================
    # FORM
    # ======================================

    def ambil_form(self):

        fields = [
            "Nama", "Umur", "Pekerjaan",
            "Pendapatan", "Status", "Rumah",
            "Pendidikan", "Disabilitas",
            "Aset", "Tanggungan"
        ]

        data = []

        for nama in fields:

            nilai = self.entries[nama].get().strip()

            if not nilai:
                raise ValueError("Semua data wajib diisi!")

            data.append(nilai)

        data[1] = int(data[1])
        data[3] = int(data[3])
        data[9] = int(data[9])

        if not 0 <= data[1] <= 120:
            raise ValueError("Umur tidak valid.")

        if data[3] < 0 or data[9] < 0:
            raise ValueError("Angka tidak boleh negatif.")

        return tuple(data)

    # ======================================
    # TAMBAH
    # ======================================

    def tambah(self):

        try:

            self.db.tambah(self.ambil_form())

            self.tampilkan_data()
            self.reset()

            messagebox.showinfo(
                "Berhasil",
                "Data berhasil ditambahkan!"
            )

        except ValueError as e:

            messagebox.showerror(
                "Peringatan", str(e)
            )

    # ======================================
    # PILIH DATA
    # ======================================

    def pilih_data(self, event):

        pilihan = self.tree.selection()

        if not pilihan:
            return

        values = self.tree.item(
            pilihan[0], "values"
        )

        self.selected_id = int(values[0])

        fields = [
            "Nama", "Umur", "Pekerjaan",
            "Pendapatan", "Status", "Rumah",
            "Pendidikan", "Disabilitas",
            "Aset", "Tanggungan"
        ]

        for i, nama in enumerate(fields):

            widget = self.entries[nama]
            value = values[i + 1]

            if isinstance(widget, ttk.Combobox):
                widget.set(value)
            else:
                widget.delete(0, tk.END)
                widget.insert(0, value)

    # ======================================
    # EDIT
    # ======================================

    def edit(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Peringatan", "Pilih data terlebih dahulu!"
            )
            return

        try:

            self.db.edit(
                self.ambil_form(),
                self.selected_id
            )

            self.tampilkan_data()
            self.reset()

            messagebox.showinfo(
                "Berhasil", "Data berhasil diperbarui!"
            )

        except ValueError as e:

            messagebox.showerror(
                "Peringatan", str(e)
            )

    # ======================================
    # HAPUS
    # ======================================

    def hapus(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Peringatan", "Pilih data terlebih dahulu!"
            )
            return

        if messagebox.askyesno(
            "Konfirmasi", "Hapus data yang dipilih?"
        ):

            self.db.hapus(self.selected_id)

            del self.selected_id

            self.tampilkan_data()
            self.reset()

    # ======================================
    # RESET
    # ======================================

    def reset(self):

        for widget in self.entries.values():

            if isinstance(widget, ttk.Combobox):
                widget.current(0)
            else:
                widget.delete(0, tk.END)

        if hasattr(self, "selected_id"):
            del self.selected_id

        self.tree.selection_remove(
            self.tree.selection()
        )

    # ======================================
    # NAVIGASI
    # ======================================

    def dashboard(self):
        pass

    def fokus_form(self):
        self.entries["Nama"].focus_set()

    def fokus_tabel(self):
        self.tree.focus_set()

    # ======================================
    # HASIL AHP
    # ======================================

    def hitung(self):

        data = self.db.tampil()

        if not data:

            messagebox.showwarning(
                "Peringatan",
                "Belum ada data penerima!"
            )
            return

        hasil = self.ahp.perangkingan(data)

        bobot = self.ahp.hitung_bobot()

        lambda_max, ci, cr = (
            self.ahp.konsistensi(bobot)
        )

        popup = tk.Toplevel(self.root)

        popup.title("Hasil Perhitungan AHP")
        popup.geometry("850x550")
        popup.configure(bg=self.BG)

        tk.Label(
            popup,
            text="HASIL PERANGKINGAN AHP",
            font=("Segoe UI", 18, "bold"),
            bg=self.BG,
            fg=self.DARK
        ).pack(pady=(20, 5))

        tk.Label(
            popup,
            text="Prioritas calon penerima bantuan sosial",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(pady=(0, 15))

        # Konsistensi
        konsistensi = tk.Frame(
            popup,
            bg="#F8E1E9",
            padx=15,
            pady=15
        )

        konsistensi.pack(
            fill="x",
            padx=20,
            pady=8
        )

        status = (
            "KONSISTEN"
            if cr <= 0.10
            else "TIDAK KONSISTEN"
        )

        tk.Label(
            konsistensi,
            text=(
                f"Lambda Max: {lambda_max:.4f}    "
                f"CI: {ci:.4f}    "
                f"CR: {cr:.4f}    "
                f"Status: {status}"
            ),
            bg="#F8E1E9",
            fg=self.DARK,
            font=("Segoe UI", 10, "bold")
        ).pack()

        # Tabel ranking
        frame = tk.Frame(
            popup,
            bg=self.WHITE
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "Ranking",
            "Nama Penerima",
            "Nilai Prioritas"
        )

        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=10
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200, anchor="center")

        tree.pack(fill="both", expand=True)

        for row in hasil:

            tree.insert(
                "",
                "end",
                values=(
                    row["ranking"],
                    row["nama"],
                    f'{row["nilai"]:.5f}'
                )
            )

        tk.Label(
            popup,
            text="Catatan: Hasil merupakan rekomendasi prioritas dan perlu diverifikasi.",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(pady=10)


# ==========================================
# PROGRAM UTAMA
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    aplikasi = AplikasiBansos(root)

    root.mainloop()
