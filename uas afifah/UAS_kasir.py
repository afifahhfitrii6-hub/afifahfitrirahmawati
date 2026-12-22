import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
import os
import sys
import subprocess


# ==========================================================
# CLASS 1: MODEL PEMBAYARAN
# Bertugas mengolah nominal dan menghitung pembayaran.
# ==========================================================
class PaymentModel:
    def __init__(self, total_tagihan=17248.00):
        self.total_tagihan = float(total_tagihan)
        self.pembayaran = {
            "Tunai": 20000.00,
            "Kredit": 0.00,
            "Kartu Debit": 0.00,
            "Kartu Kredit": 0.00,
            "Deposit": 0.00
        }

    @staticmethod
    def baca_nominal(teks):
        teks = str(teks).strip().replace("Rp", "").replace(" ", "")
        if not teks:
            return 0.0

        # Format Indonesia: 20.000,00
        if "," in teks:
            teks = teks.replace(".", "").replace(",", ".")
        elif teks.count(".") > 1:
            teks = teks.replace(".", "")
        elif "." in teks:
            kiri, kanan = teks.split(".", 1)
            if len(kanan) == 3 and kiri.isdigit() and kanan.isdigit():
                teks = kiri + kanan

        hasil = float(teks)
        if hasil < 0:
            raise ValueError("Nominal tidak boleh kurang dari nol.")
        return hasil

    @staticmethod
    def format_rupiah(angka):
        hasil = f"{angka:,.2f}"
        return hasil.replace(",", "X").replace(".", ",").replace("X", ".")

    @property
    def total_bayar(self):
        return sum(self.pembayaran.values())

    @property
    def kembalian(self):
        return max(0, self.total_bayar - self.total_tagihan)

    @property
    def kekurangan(self):
        return max(0, self.total_tagihan - self.total_bayar)

    @property
    def lunas(self):
        return self.kekurangan == 0


# ==========================================================
# CLASS 2: TAMPILAN DAN PROSES APLIKASI
# ==========================================================
class PaymentApp:
    BLUE = "#2457D6"
    DARK_BLUE = "#173A8A"
    LIGHT_BLUE = "#EAF1FF"
    PINK = "#F45B9A"
    LIGHT_PINK = "#FFF0F6"
    WHITE = "#FFFFFF"
    BG = "#F4F7FC"
    TEXT = "#1D2A44"
    MUTED = "#71809A"
    BORDER = "#DFE6F1"
    GREEN = "#16845B"
    LIGHT_GREEN = "#E8F8F0"
    ORANGE = "#C56A19"
    LIGHT_ORANGE = "#FFF4E8"

    def __init__(self, root):
        self.root = root
        self.root.title("Pembayaran | Sistem Kasir")
        self.root.geometry("980x760")
        self.root.minsize(880, 690)
        self.root.configure(bg=self.BG)

        self.model = PaymentModel()
        self.nominal_vars = {
            "Tunai": tk.StringVar(value="20.000,00"),
            "Kredit": tk.StringVar(value="0,00"),
            "Kartu Debit": tk.StringVar(value="0,00"),
            "Kartu Kredit": tk.StringVar(value="0,00"),
            "Deposit": tk.StringVar(value="0,00")
        }
        self.bank_vars = {
            "Kartu Debit": tk.StringVar(value="BCA"),
            "Kartu Kredit": tk.StringVar(value="BCA")
        }
        self.referensi_vars = {
            "Kartu Debit": tk.StringVar(),
            "Kartu Kredit": tk.StringVar()
        }

        self.style()
        self.buat_tampilan()
        self.perbarui_ringkasan()

    def style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Payment.TCombobox",
            padding=8,
            foreground=self.TEXT,
            fieldbackground=self.WHITE,
            background=self.WHITE,
            bordercolor=self.BORDER,
            arrowcolor=self.BLUE
        )
        style.map(
            "Payment.TCombobox",
            fieldbackground=[("readonly", self.WHITE)],
            foreground=[("readonly", self.TEXT)]
        )

    def label(self, parent, teks, ukuran=10, warna=None, tebal=False, bg=None):
        return tk.Label(
            parent, text=teks,
            bg=bg or parent.cget("bg"),
            fg=warna or self.TEXT,
            font=("Segoe UI", ukuran, "bold" if tebal else "normal")
        )

    def buat_entry(self, parent, variable, lebar=18, rata="right"):
        return tk.Entry(
            parent, textvariable=variable, width=lebar,
            justify=rata, font=("Segoe UI", 11),
            bg=self.WHITE, fg=self.TEXT,
            relief="flat", bd=0,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.BLUE,
            insertbackground=self.BLUE
        )

    def tombol(self, parent, teks, perintah, warna, hover=None):
        btn = tk.Button(
            parent, text=teks, command=perintah,
            bg=warna, fg=self.WHITE,
            activebackground=hover or warna,
            activeforeground=self.WHITE,
            relief="flat", bd=0, cursor="hand2",
            padx=18, pady=11,
            font=("Segoe UI", 10, "bold")
        )
        return btn

    def buat_tampilan(self):
        # Header biru dengan aksen pink.
        header = tk.Frame(self.root, bg=self.DARK_BLUE, height=112)
        header.pack(fill="x")
        header.pack_propagate(False)

        kiri = tk.Frame(header, bg=self.DARK_BLUE)
        kiri.pack(side="left", padx=30, pady=20)
        tk.Label(
            kiri, text="PAYMENT CENTER",
            bg=self.DARK_BLUE, fg=self.WHITE,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")
        tk.Label(
            kiri, text="Sistem pembayaran kasir yang mudah dan praktis",
            bg=self.DARK_BLUE, fg="#D5E1FF",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        aksen = tk.Frame(header, bg=self.PINK, width=9)
        aksen.pack(side="right", fill="y")

        content = tk.Frame(self.root, bg=self.BG)
        content.pack(fill="both", expand=True, padx=28, pady=22)

        # Total tagihan.
        total_card = tk.Frame(
            content, bg=self.WHITE,
            highlightthickness=1, highlightbackground=self.BORDER
        )
        total_card.pack(fill="x", pady=(0, 16))

        total_inner = tk.Frame(total_card, bg=self.WHITE)
        total_inner.pack(fill="x", padx=23, pady=18)

        label_area = tk.Frame(total_inner, bg=self.WHITE)
        label_area.pack(side="left", fill="y")
        self.label(label_area, "TOTAL TAGIHAN", 10, self.MUTED, True).pack(anchor="w")
        self.label(label_area, "Jumlah yang harus dibayar pelanggan", 9, self.MUTED).pack(
            anchor="w", pady=(5, 0)
        )

        self.total_label = tk.Label(
            total_inner, text="Rp 17.248,00",
            bg=self.WHITE, fg=self.BLUE,
            font=("Segoe UI", 27, "bold")
        )
        self.total_label.pack(side="right", padx=5)

        # Rincian pembayaran.
        payment_card = tk.Frame(
            content, bg=self.WHITE,
            highlightthickness=1, highlightbackground=self.BORDER
        )
        payment_card.pack(fill="both", expand=True, pady=(0, 16))

        title_row = tk.Frame(payment_card, bg=self.WHITE)
        title_row.pack(fill="x", padx=22, pady=(17, 12))
        tk.Frame(title_row, bg=self.PINK, width=5, height=22).pack(side="left", padx=(0, 10))
        self.label(title_row, "RINCIAN PEMBAYARAN", 11, self.TEXT, True).pack(side="left")
        self.label(title_row, "Isi nominal sesuai metode pembayaran", 9, self.MUTED).pack(
            side="right"
        )

        area = tk.Frame(payment_card, bg=self.WHITE)
        area.pack(fill="x", padx=22, pady=(0, 18))
        area.columnconfigure(1, weight=1)
        area.columnconfigure(3, weight=1)

        headers = [
            ("METODE PEMBAYARAN", 0),
            ("NOMINAL (RP)", 1),
            ("BANK", 2),
            ("NO. REFERENSI", 3)
        ]
        for teks, kolom in headers:
            self.label(area, teks, 8, self.MUTED, True).grid(
                row=0, column=kolom, sticky="w", padx=(0, 12), pady=(0, 9)
            )

        metode = ["Tunai", "Kredit", "Kartu Debit", "Kartu Kredit", "Deposit"]
        for baris, nama in enumerate(metode, start=1):
            bg = "#FAFBFE" if baris % 2 == 1 else self.WHITE
            row = tk.Frame(area, bg=bg)
            row.grid(row=baris, column=0, columnspan=4, sticky="ew", pady=3)
            row.columnconfigure(1, weight=1)
            row.columnconfigure(3, weight=1)

            nama_frame = tk.Frame(row, bg=bg)
            nama_frame.grid(row=0, column=0, sticky="w", padx=(9, 12), pady=8)
            dot_color = self.PINK if nama in ("Kartu Debit", "Deposit") else self.BLUE
            tk.Label(nama_frame, text="●", bg=bg, fg=dot_color,
                     font=("Segoe UI", 8)).pack(side="left", padx=(0, 7))
            self.label(nama_frame, nama, 10, self.TEXT, True).pack(side="left")

            entry = self.buat_entry(row, self.nominal_vars[nama], 18)
            entry.grid(row=0, column=1, sticky="ew", padx=(0, 15), ipady=7, pady=5)
            entry.bind("<FocusOut>", lambda event, m=nama: self.format_field(m))
            entry.bind("<Return>", lambda event: self.perbarui_ringkasan())

            if nama in ("Kartu Debit", "Kartu Kredit"):
                bank = ttk.Combobox(
                    row, textvariable=self.bank_vars[nama],
                    values=["BCA", "BRI", "BNI", "Mandiri", "BSI",
                            "CIMB Niaga", "Danamon", "Lainnya"],
                    state="readonly", width=13, style="Payment.TCombobox"
                )
                bank.grid(row=0, column=2, sticky="ew", padx=(0, 12), ipady=2, pady=5)
                ref = self.buat_entry(row, self.referensi_vars[nama], 19, "left")
                ref.grid(row=0, column=3, sticky="ew", padx=(0, 9), ipady=7, pady=5)
            else:
                info = {
                    "Tunai": "Pembayaran uang langsung",
                    "Kredit": "Pembayaran melalui kredit",
                    "Deposit": "Saldo deposit pelanggan"
                }[nama]
                self.label(row, info, 9, self.MUTED).grid(
                    row=0, column=2, columnspan=2, sticky="w"
                )

        # Ringkasan pembayaran.
        summary = tk.Frame(content, bg=self.WHITE,
                           highlightthickness=1, highlightbackground=self.BORDER)
        summary.pack(fill="x")

        sum_inner = tk.Frame(summary, bg=self.WHITE)
        sum_inner.pack(fill="x", padx=20, pady=15)
        sum_inner.columnconfigure(1, weight=1)
        sum_inner.columnconfigure(3, weight=1)

        # Total bayar.
        bayar_box = tk.Frame(sum_inner, bg=self.LIGHT_BLUE)
        bayar_box.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 8))
        self.label(bayar_box, "TOTAL BAYAR", 9, self.BLUE, True).pack(
            anchor="w", padx=15, pady=(10, 1)
        )
        self.total_bayar_label = tk.Label(
            bayar_box, text="Rp 20.000,00",
            bg=self.LIGHT_BLUE, fg=self.DARK_BLUE,
            font=("Segoe UI", 19, "bold")
        )
        self.total_bayar_label.pack(anchor="w", padx=15, pady=(0, 10))

        # Kembalian.
        kembali_box = tk.Frame(sum_inner, bg=self.LIGHT_PINK)
        kembali_box.grid(row=0, column=2, columnspan=2, sticky="ew", padx=(8, 0))
        self.label(kembali_box, "KEMBALIAN", 9, self.PINK, True).pack(
            anchor="w", padx=15, pady=(10, 1)
        )
        self.kembalian_label = tk.Label(
            kembali_box, text="Rp 2.752,00",
            bg=self.LIGHT_PINK, fg="#B83270",
            font=("Segoe UI", 19, "bold")
        )
        self.kembalian_label.pack(anchor="w", padx=15, pady=(0, 10))

        self.status_label = tk.Label(
            sum_inner, text="●  PEMBAYARAN LUNAS",
            bg=self.WHITE, fg=self.GREEN,
            font=("Segoe UI", 9, "bold")
        )
        self.status_label.grid(row=1, column=0, columnspan=4, sticky="w", pady=(11, 0))

        # Tombol tindakan.
        footer = tk.Frame(content, bg=self.BG)
        footer.pack(fill="x", pady=(15, 0))

        self.tombol(footer, "Simpan + Cetak", self.simpan_dan_cetak,
                    self.BLUE, "#1745B2").pack(side="left", padx=(0, 9))
        self.tombol(footer, "Simpan", self.simpan,
                    self.PINK, "#D94383").pack(side="left", padx=0)
        self.tombol(footer, "Reset", self.reset,
                    "#68758B", "#536176").pack(side="right")

        self.label(
            content,
            "Catatan: Simpan membuat file bukti pembayaran (.txt). "
            "Cetak menggunakan printer yang terpasang di komputer.",
            8, self.MUTED
        ).pack(anchor="w", pady=(11, 0))

    def ambil_data(self):
        for metode, variable in self.nominal_vars.items():
            try:
                self.model.pembayaran[metode] = self.model.baca_nominal(variable.get())
            except ValueError:
                raise ValueError(f"Nominal untuk {metode} tidak valid.")

    def format_field(self, metode):
        try:
            angka = self.model.baca_nominal(self.nominal_vars[metode].get())
            self.nominal_vars[metode].set(self.model.format_rupiah(angka))
            self.perbarui_ringkasan()
        except ValueError:
            messagebox.showerror("Input salah", f"Masukkan nominal {metode} dengan benar.")
            self.nominal_vars[metode].set("0,00")
            self.perbarui_ringkasan()

    def perbarui_ringkasan(self):
        try:
            self.ambil_data()
        except ValueError:
            return

        fmt = self.model.format_rupiah
        self.total_bayar_label.config(text=f"Rp {fmt(self.model.total_bayar)}")

        if self.model.lunas:
            self.kembalian_label.config(
                text=f"Rp {fmt(self.model.kembalian)}",
                bg=self.LIGHT_PINK, fg="#B83270"
            )
            self.status_label.config(text="●  PEMBAYARAN LUNAS", fg=self.GREEN)
        else:
            self.kembalian_label.config(
                text=f"Kurang Rp {fmt(self.model.kekurangan)}",
                bg=self.LIGHT_ORANGE, fg=self.ORANGE
            )
            self.status_label.config(text="●  PEMBAYARAN BELUM LUNAS", fg=self.ORANGE)

    def buat_struk(self):
        self.ambil_data()
        fmt = self.model.format_rupiah
        garis = "=" * 48
        isi = [
            "                 BUKTI PEMBAYARAN",
            "                  PAYMENT CENTER",
            garis,
            f"Tanggal       : {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            garis,
            f"Total Tagihan : Rp {fmt(self.model.total_tagihan)}",
            "-" * 48
        ]

        for metode, nominal in self.model.pembayaran.items():
            isi.append(f"{metode:<16}: Rp {fmt(nominal)}")
            if metode in self.bank_vars and nominal > 0:
                isi.append(f"  Bank         : {self.bank_vars[metode].get()}")
                nomor = self.referensi_vars[metode].get().strip()
                if nomor:
                    isi.append(f"  Referensi    : {nomor}")

        isi.extend([
            "-" * 48,
            f"TOTAL BAYAR   : Rp {fmt(self.model.total_bayar)}"
        ])
        if self.model.lunas:
            isi.append(f"KEMBALIAN     : Rp {fmt(self.model.kembalian)}")
            isi.append("STATUS        : LUNAS")
        else:
            isi.append(f"KEKURANGAN    : Rp {fmt(self.model.kekurangan)}")
            isi.append("STATUS        : BELUM LUNAS")

        isi.extend([garis, "             Terima kasih telah berbelanja."])
        return "\n".join(isi)

    def simpan_file(self):
        try:
            isi = self.buat_struk()
        except ValueError as error:
            messagebox.showerror("Data tidak valid", str(error))
            return None

        if not self.model.lunas:
            messagebox.showwarning(
                "Belum lunas",
                "Pembayaran belum lunas. Silakan lengkapi nominal pembayaran terlebih dahulu."
            )
            return None

        nama = "Struk_Pembayaran_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt"
        lokasi = filedialog.asksaveasfilename(
            title="Simpan Bukti Pembayaran",
            initialfile=nama,
            defaultextension=".txt",
            filetypes=[("Bukti pembayaran", "*.txt"), ("Semua file", "*.*")]
        )
        if not lokasi:
            return None

        try:
            Path(lokasi).write_text(isi, encoding="utf-8")
            return lokasi
        except OSError as error:
            messagebox.showerror("Gagal menyimpan", f"File tidak dapat disimpan.\n{error}")
            return None

    def simpan(self):
        lokasi = self.simpan_file()
        if lokasi:
            messagebox.showinfo(
                "Berhasil disimpan",
                f"Bukti pembayaran berhasil disimpan.\n\nLokasi:\n{lokasi}"
            )

    def cetak_file(self, lokasi):
        # Windows: kirim file ke aplikasi/printer default.
        if sys.platform == "win32":
            try:
                os.startfile(os.path.abspath(lokasi), "print")
                messagebox.showinfo(
                    "Perintah cetak dikirim",
                    "Struk sudah dikirim ke aplikasi pencetak default Windows.\n"
                    "Pastikan printer terhubung dan siap digunakan."
                )
                return
            except OSError as error:
                messagebox.showerror(
                    "Tidak dapat mencetak",
                    "Windows tidak dapat menjalankan perintah cetak.\n"
                    f"Pastikan aplikasi pembuka TXT dan printer sudah tersedia.\n\n{error}"
                )
                return

        # macOS / Linux: gunakan perintah lp jika tersedia.
        try:
            subprocess.run(["lp", lokasi], check=True, capture_output=True, text=True)
            messagebox.showinfo("Berhasil", "Struk telah dikirim ke printer.")
        except (FileNotFoundError, subprocess.CalledProcessError) as error:
            messagebox.showwarning(
                "Cetak manual",
                "File struk berhasil disimpan, tetapi perintah cetak otomatis tidak tersedia.\n"
                "Buka file struk lalu tekan Ctrl + P untuk mencetak."
            )

    def simpan_dan_cetak(self):
        lokasi = self.simpan_file()
        if lokasi:
            self.cetak_file(lokasi)

    def reset(self):
        if not messagebox.askyesno(
            "Konfirmasi Reset",
            "Apakah kamu yakin ingin mengosongkan semua nominal pembayaran?"
        ):
            return

        for metode, variable in self.nominal_vars.items():
            variable.set("0,00")
        for variable in self.referensi_vars.values():
            variable.set("")
        self.perbarui_ringkasan()


if __name__ == "__main__":
    window = tk.Tk()
    aplikasi = PaymentApp(window)
    window.mainloop()
