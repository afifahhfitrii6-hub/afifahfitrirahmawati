"""
FAMIRA - Desktop Fashion Store
Python OOP | Tkinter | SQLite | Pink UI + Product Photos

Run:
    python fashion_mart_pink.py

Optional (recommended) for product photos:
    pip install pillow

Product photos are downloaded from Unsplash and cached in folder "fashion_images".
An internet connection is needed the first time photos are loaded. If unavailable,
the app displays a pink image placeholder and remains usable.
"""

import os
import shutil
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime
from urllib.request import Request, urlopen
from io import BytesIO

try:
    from PIL import Image, ImageTk, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


PINK = "#E94F9B"
DARK_PINK = "#C72C7B"
PALE_PINK = "#FFF0F6"
SOFT_PINK = "#FFE0ED"
TEXT = "#4A2638"
WHITE = "#FFFFFF"
MUTED = "#9B7185"

# Photos are illustrative fashion-product photos. Change URLs if desired.
PHOTO_URLS = {
    "P001": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&auto=format&fit=crop&q=80",
    "P002": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=500&auto=format&fit=crop&q=80",
    "P003": "https://images.unsplash.com/photo-1542272604-787c3835535d?w=500&auto=format&fit=crop&q=80",
    "P004": "https://images.unsplash.com/photo-1583496661160-fb5886a0aaaa?w=500&auto=format&fit=crop&q=80",
    "P005": "https://images.unsplash.com/photo-1601924994987-69e26d50dc26?w=500&auto=format&fit=crop&q=80",
    "P006": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=500&auto=format&fit=crop&q=80",
    "P007": "https://images.unsplash.com/photo-1551232864-3f0890e580d9?w=500&auto=format&fit=crop&q=80",
    "P008": "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=500&auto=format&fit=crop&q=80",
    "P009": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=500&auto=format&fit=crop&q=80",
    "P010": "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&auto=format&fit=crop&q=80",
    "P011": "https://images.unsplash.com/photo-1485230895905-ec40ba36b9bc?w=500&auto=format&fit=crop&q=80",
    "P012": "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=500&auto=format&fit=crop&q=80",
    "P013": "https://images.unsplash.com/photo-1503342217505-b0a15ec3261c?w=500&auto=format&fit=crop&q=80",
    "P014": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=500&auto=format&fit=crop&q=80",
    "P015": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=500&auto=format&fit=crop&q=80",
    "P016": "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?w=500&auto=format&fit=crop&q=80",
    "P017": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500&auto=format&fit=crop&q=80",
    "P018": "https://images.unsplash.com/photo-1548624149-f2b1d9e7d7a6?w=500&auto=format&fit=crop&q=80",
    "P019": "https://images.unsplash.com/photo-1544441893-675973e31985?w=500&auto=format&fit=crop&q=80",
    "P020": "https://images.unsplash.com/photo-1566206091558-7f218b696731?w=500&auto=format&fit=crop&q=80",
    "P021": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=500&auto=format&fit=crop&q=80",
    "P022": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=500&auto=format&fit=crop&q=80",
    "P023": "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=500&auto=format&fit=crop&q=80",
    "P024": "https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=500&auto=format&fit=crop&q=80",
    "P025": "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=500&auto=format&fit=crop&q=80",
    "P026": "https://images.unsplash.com/photo-1627225924765-552d49cf47ad?w=500&auto=format&fit=crop&q=80",
    "P027": "https://images.unsplash.com/photo-1630019852942-f89202989a59?w=500&auto=format&fit=crop&q=80",
    "P028": "https://images.unsplash.com/photo-1632149877166-f75d49000351?w=500&auto=format&fit=crop&q=80",
    "P029": "https://images.unsplash.com/photo-1645202626827-7f9c7a7f3f1b?w=500&auto=format&fit=crop&q=80",
    "P030": "https://images.unsplash.com/photo-1652422549943-3d5a7b4a8f6a?w=500&auto=format&fit=crop&q=80",
    "P031": "https://images.unsplash.com/photo-1566206091558-7f218b696731?w=500&auto=format&fit=crop&q=80",
    "P032": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&auto=format&fit=crop&q=80",
    "P033": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=500&auto=format&fit=crop&q=80",
    "P034": "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&auto=format&fit=crop&q=80",
    "P035": "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=500&auto=format&fit=crop&q=80",
    "P036": "https://images.unsplash.com/photo-1542272604-787c3835535d?w=500&auto=format&fit=crop&q=80",
    "P037": "https://images.unsplash.com/photo-1583496661160-fb5886a0aaaa?w=500&auto=format&fit=crop&q=80",
    "P038": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=500&auto=format&fit=crop&q=80",
    "P039": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=500&auto=format&fit=crop&q=80",
    "P040": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=500&auto=format&fit=crop&q=80",
    "P041": "https://images.unsplash.com/photo-1601924994987-69e26d50dc26?w=500&auto=format&fit=crop&q=80",
    "P042": "https://images.unsplash.com/photo-1544441893-675973e31985?w=500&auto=format&fit=crop&q=80",
    "P043": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=500&auto=format&fit=crop&q=80",
    "P044": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&auto=format&fit=crop&q=80",
    "P045": "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=500&auto=format&fit=crop&q=80",
    "P046": "https://images.unsplash.com/photo-1515347619252-60a4bf4fff4f?w=500&auto=format&fit=crop&q=80",
    "P047": "https://images.unsplash.com/photo-1495555961986-6d4c1ecb7be3?w=500&auto=format&fit=crop&q=80",
    "P048": "https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500&auto=format&fit=crop&q=80",
    "P049": "https://images.unsplash.com/photo-1601924994987-69e26d50dc26?w=500&auto=format&fit=crop&q=80",
    "P050": "https://images.unsplash.com/photo-1622560480654-d96214fdc887?w=500&auto=format&fit=crop&q=80",
}


class Database:
    """Menyimpan akun, produk, pesanan, dan detail pesanan."""

    def __init__(self, filename="fashion_mart.db"):
        self.conn = sqlite3.connect(filename)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.create_tables()
        self.seed_products()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
            category TEXT NOT NULL, size TEXT NOT NULL, color TEXT NOT NULL,
            price INTEGER NOT NULL, stock INTEGER NOT NULL)""")
        product_columns = [row["name"] for row in cur.execute(
            "PRAGMA table_info(products)"
        ).fetchall()]
        if "image_path" not in product_columns:
            cur.execute("ALTER TABLE products ADD COLUMN image_path TEXT DEFAULT ''")
        cur.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, invoice TEXT UNIQUE NOT NULL,
            order_date TEXT NOT NULL, customer TEXT NOT NULL,
            total INTEGER NOT NULL, payment INTEGER NOT NULL,
            change_amount INTEGER NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL,
            product_code TEXT NOT NULL, product_name TEXT NOT NULL,
            size TEXT NOT NULL, color TEXT NOT NULL, price INTEGER NOT NULL,
            quantity INTEGER NOT NULL, subtotal INTEGER NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(id))""")
        # Tetapkan akun login Famira sesuai kredensial pemilik.
        # Migrasi ini juga memperbarui database lama yang sebelumnya memakai admin.
        famira_exists = cur.execute(
            "SELECT id FROM users WHERE username=?", ("famira",)
        ).fetchone()
        admin_exists = cur.execute(
            "SELECT id FROM users WHERE username=?", ("admin",)
        ).fetchone()

        if famira_exists:
            cur.execute("UPDATE users SET password=? WHERE username=?",
                        ("famira0225", "famira"))
            cur.execute("DELETE FROM users WHERE username=?", ("admin",))
        elif admin_exists:
            cur.execute("UPDATE users SET username=?, password=? WHERE username=?",
                        ("famira", "famira0225", "admin"))
        else:
            cur.execute("INSERT INTO users(username,password) VALUES(?,?)",
                        ("famira", "famira0225"))
        self.conn.commit()

    def seed_products(self):
        # 50 pilihan produk agar katalog terasa lebih lengkap seperti marketplace fashion.
        samples = [
            ("P001", "Kaos Basic Cotton", "Atasan", "M", "Hitam", 65000, 20),
            ("P002", "Kemeja Casual", "Atasan", "L", "Putih", 120000, 12),
            ("P003", "Celana Jeans", "Bawahan", "30", "Biru", 175000, 10),
            ("P004", "Rok Plisket", "Bawahan", "M", "Cream", 95000, 15),
            ("P005", "Hijab Voal Premium", "Hijab", "All Size", "Mocca", 45000, 25),
            ("P006", "Dress Daily Floral", "Dress", "L", "Dusty Pink", 155000, 8),
            ("P007", "Outer Rajut", "Outer", "M", "Abu-abu", 135000, 9),
            ("P008", "Tunik Polos", "Atasan", "XL", "Navy", 110000, 11),
            ("P009", "Blouse Korean Style", "Atasan", "M", "Broken White", 99000, 14),
            ("P010", "Cardigan Soft Knit", "Outer", "All Size", "Pink", 145000, 10),
            ("P011", "Crop Top Ribbed", "Atasan", "S", "Lilac", 79000, 18),
            ("P012", "Celana Kulot", "Bawahan", "L", "Hitam", 115000, 13),
            ("P013", "Gamis A-line", "Dress", "L", "Sage Green", 219000, 7),
            ("P014", "Pashmina Ceruty", "Hijab", "All Size", "Latte", 55000, 22),
            ("P015", "Jaket Denim", "Outer", "M", "Blue Wash", 189000, 6),
            ("P016", "Rok Satin", "Bawahan", "M", "Champagne", 125000, 9),
            ("P017", "T-shirt Oversize", "Atasan", "XL", "Putih", 85000, 20),
            ("P018", "Dress Midi Polos", "Dress", "M", "Maroon", 169000, 8),
            ("P019", "Hijab Segi Empat", "Hijab", "All Size", "Dusty Rose", 35000, 30),
            ("P020", "Legging Basic", "Bawahan", "L", "Charcoal", 69000, 16),
            ("P021", "Blazer Casual", "Outer", "M", "Beige", 205000, 5),
            ("P022", "Kemeja Oversize", "Atasan", "XL", "Blue Sky", 139000, 9),
            ("P023", "Tas Selempang Mini", "Tas", "All Size", "Cream", 99000, 12),
            ("P024", "Tote Bag Canvas", "Tas", "All Size", "Natural", 65000, 17),
            ("P025", "Sling Bag Wanita", "Tas", "All Size", "Black", 129000, 8),
            ("P026", "Topi Baseball", "Aksesori", "All Size", "Pink", 49000, 14),
            ("P027", "Ikat Pinggang", "Aksesori", "All Size", "Cokelat", 39000, 19),
            ("P028", "Sandal Casual", "Aksesori", "38", "Cream", 89000, 11),
            ("P029", "Sneakers Daily", "Aksesori", "39", "White", 199000, 6),
            ("P030", "Kacamata Fashion", "Aksesori", "All Size", "Black", 59000, 15),
            ("P031", "Blouse Puff Sleeve", "Atasan", "M", "Ivory", 109000, 12),
            ("P032", "Kaos Striped", "Atasan", "L", "Pink Putih", 79000, 18),
            ("P033", "Sweater Oversize", "Outer", "All Size", "Lilac", 159000, 9),
            ("P034", "Cardigan Crop", "Outer", "M", "Cream", 129000, 11),
            ("P035", "Celana Cargo", "Bawahan", "30", "Olive", 149000, 10),
            ("P036", "Jeans Wide Leg", "Bawahan", "29", "Blue Denim", 189000, 8),
            ("P037", "Rok A-Line", "Bawahan", "M", "Black", 115000, 13),
            ("P038", "Dress Maxi", "Dress", "L", "Mauve", 199000, 7),
            ("P039", "Dress Korean", "Dress", "M", "Cream Floral", 179000, 8),
            ("P040", "Gamis Minimalis", "Dress", "L", "Dusty Blue", 229000, 6),
            ("P041", "Pashmina Premium", "Hijab", "All Size", "Milo", 59000, 24),
            ("P042", "Hijab Voal Motif", "Hijab", "All Size", "Sage", 49000, 20),
            ("P043", "Tas Bahu Mini", "Tas", "All Size", "Pink", 119000, 10),
            ("P044", "Backpack Casual", "Tas", "All Size", "Beige", 159000, 7),
            ("P045", "Flat Shoes", "Aksesori", "38", "Black", 129000, 9),
            ("P046", "Heels Simple", "Aksesori", "38", "Nude", 169000, 6),
            ("P047", "Sneakers Canvas", "Aksesori", "39", "White", 179000, 8),
            ("P048", "Topi Bucket", "Aksesori", "All Size", "Cream", 55000, 15),
            ("P049", "Scrunchie Set", "Aksesori", "All Size", "Pastel", 25000, 30),
            ("P050", "Dompet Mini", "Aksesori", "All Size", "Cokelat", 69000, 12),
        ]
        for row in samples:
            self.conn.execute("""INSERT OR IGNORE INTO products
                (code,name,category,size,color,price,stock)
                VALUES(?,?,?,?,?,?,?)""", row)
        self.conn.commit()

    def login(self, username, password):
        return self.conn.execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (username, password)).fetchone() is not None

    def change_password(self, username, old_password, new_password):
        if not self.login(username, old_password):
            return False
        self.conn.execute("UPDATE users SET password=? WHERE username=?",
                          (new_password, username))
        self.conn.commit()
        return True

    def products(self, keyword="", category="Semua"):
        sql = "SELECT * FROM products WHERE (name LIKE ? OR code LIKE ?)"
        args = [f"%{keyword}%", f"%{keyword}%"]
        if category != "Semua":
            sql += " AND category=?"
            args.append(category)
        return self.conn.execute(sql + " ORDER BY name", args).fetchall()

    def product(self, code):
        return self.conn.execute(
            "SELECT * FROM products WHERE code=?", (code,)).fetchone()

    def save_product(self, code, name, category, size, color, price, stock, image_path=""):
        self.conn.execute("""INSERT INTO products
            (code,name,category,size,color,price,stock,image_path)
            VALUES(?,?,?,?,?,?,?,?)
            ON CONFLICT(code) DO UPDATE SET name=excluded.name,
            category=excluded.category,size=excluded.size,color=excluded.color,
            price=excluded.price,stock=excluded.stock,
            image_path=CASE WHEN excluded.image_path != ''
                            THEN excluded.image_path ELSE products.image_path END""",
            (code, name, category, size, color, price, stock, image_path))
        self.conn.commit()

    def delete_product(self, code):
        self.conn.execute("DELETE FROM products WHERE code=?", (code,))
        self.conn.commit()

    def checkout(self, invoice, customer, items, payment):
        total = sum(x["price"] * x["qty"] for x in items)
        if payment < total:
            raise ValueError("Pembayaran masih kurang.")
        cur = self.conn.cursor()
        for item in items:
            product = self.product(item["code"])
            if not product or product["stock"] < item["qty"]:
                raise ValueError(f"Stok {item['name']} tidak mencukupi.")
        change = payment - total
        cur.execute("""INSERT INTO orders
            (invoice,order_date,customer,total,payment,change_amount)
            VALUES(?,?,?,?,?,?)""",
            (invoice, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             customer, total, payment, change))
        order_id = cur.lastrowid
        for item in items:
            subtotal = item["price"] * item["qty"]
            cur.execute("""INSERT INTO order_items
                (order_id,product_code,product_name,size,color,price,quantity,subtotal)
                VALUES(?,?,?,?,?,?,?,?)""",
                (order_id, item["code"], item["name"], item["size"],
                 item["color"], item["price"], item["qty"], subtotal))
            cur.execute("UPDATE products SET stock=stock-? WHERE code=?",
                        (item["qty"], item["code"]))
        self.conn.commit()
        return total, change

    def history(self):
        return self.conn.execute("""SELECT o.invoice,o.order_date,o.customer,
            i.product_name,i.size,i.color,i.quantity,i.subtotal
            FROM orders o JOIN order_items i ON o.id=i.order_id
            ORDER BY o.id DESC""").fetchall()

    def close(self):
        self.conn.close()


class ShoppingCart:
    """Objek keranjang belanja."""

    def __init__(self):
        self.items = []

    def add(self, product, qty):
        qty = int(qty)
        if qty < 1:
            raise ValueError("Jumlah minimal 1.")
        found = next((x for x in self.items if x["code"] == product["code"]), None)
        current = found["qty"] if found else 0
        if current + qty > product["stock"]:
            raise ValueError(f"Stok tersedia hanya {product['stock']}.")
        if found:
            found["qty"] += qty
        else:
            self.items.append({
                "code": product["code"], "name": product["name"],
                "size": product["size"], "color": product["color"],
                "price": product["price"], "qty": qty
            })

    def total(self):
        return sum(x["price"] * x["qty"] for x in self.items)

    def remove(self, code):
        self.items = [x for x in self.items if x["code"] != code]

    def clear(self):
        self.items.clear()


class ImageManager:
    """Mengunduh foto contoh dan membaca foto produk yang diunggah admin."""

    def __init__(self):
        self.cache_dir = "fashion_images"
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs("product_images", exist_ok=True)
        self.photos = {}

    def clear_cache(self, code=None):
        if code is None:
            self.photos.clear()
        else:
            self.photos = {k: v for k, v in self.photos.items() if k[0] != code}

    def get(self, code, size=(190, 165), custom_path=""):
        cache_key = (code, size, custom_path,
                     os.path.getmtime(custom_path) if custom_path and os.path.exists(custom_path) else None)
        if cache_key in self.photos:
            return self.photos[cache_key]
        if not PIL_AVAILABLE:
            return None

        default_file = os.path.join(self.cache_dir, code + ".jpg")
        filename = custom_path if custom_path and os.path.isfile(custom_path) else default_file
        if filename == default_file and not os.path.exists(filename) and code in PHOTO_URLS:
            try:
                request = Request(PHOTO_URLS[code], headers={"User-Agent": "Mozilla/5.0"})
                with urlopen(request, timeout=5) as response:
                    data = response.read()
                with open(filename, "wb") as f:
                    f.write(data)
            except Exception:
                pass

        try:
            if os.path.exists(filename):
                img = Image.open(filename).convert("RGB")
                img.thumbnail(size)
                canvas = Image.new("RGB", size, "#FCE7F3")
                x = (size[0] - img.width) // 2
                y = (size[1] - img.height) // 2
                canvas.paste(img, (x, y))
            else:
                canvas = Image.new("RGB", size, "#FCE7F3")
                draw = ImageDraw.Draw(canvas)
                draw.rounded_rectangle((18, 18, size[0]-18, size[1]-18),
                                       radius=18, fill="#F9A8D4")
                draw.text((size[0]//2-27, size[1]//2-12),
                          "FAMIRA", fill="#9D174D")
            photo = ImageTk.PhotoImage(canvas)
            self.photos[cache_key] = photo
            return photo
        except Exception:
            return None


class FashionMartApp:
    """Antarmuka utama aplikasi toko pakaian."""

    def __init__(self, root):
        self.root = root
        self.root.title("FAMIRA | Fashion Store")
        self.root.geometry("1280x820")
        self.root.minsize(1050, 700)
        self.db = Database()
        self.cart = ShoppingCart()
        self.images = ImageManager()
        self.username = None
        self.last_receipt = ""
        self.setup_style()
        self.show_login()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Arial", 9, "bold"),
                        padding=8, background=SOFT_PINK, foreground=TEXT)
        style.map("TButton", background=[("active", "#F9A8D4")])
        style.configure("Pink.TEntry", padding=7)
        style.configure("Treeview", rowheight=28, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"),
                        background=SOFT_PINK, foreground=TEXT)

    @staticmethod
    def money(value):
        return "Rp" + f"{int(value):,}".replace(",", ".")

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        self.root.configure(bg=PALE_PINK)
        card = tk.Frame(self.root, bg=WHITE, padx=48, pady=38,
                        highlightbackground="#F9A8D4", highlightthickness=2)
        card.place(relx=.5, rely=.5, anchor="center")
        tk.Label(card, text="♡", font=("Arial", 34), bg=WHITE,
                 fg=PINK).pack()
        tk.Label(card, text="FAMIRA", font=("Arial", 27, "bold"),
                 bg=WHITE, fg=DARK_PINK).pack()
        tk.Label(card, text="YOUR STYLE, YOUR STORY",
                 font=("Arial", 10, "bold"), bg=WHITE,
                 fg=MUTED).pack(pady=(3, 24))
        tk.Label(card, text="Username", bg=WHITE, fg=TEXT).pack(anchor="w")
        user = ttk.Entry(card, width=34)
        user.pack(ipady=6, pady=(5, 14))
        tk.Label(card, text="Password", bg=WHITE, fg=TEXT).pack(anchor="w")
        password = ttk.Entry(card, width=34, show="*")
        password.pack(ipady=6, pady=(5, 18))

        def login(event=None):
            if self.db.login(user.get().strip(), password.get()):
                self.username = user.get().strip()
                self.show_store()
            else:
                messagebox.showerror("Login gagal", "Username atau password salah.")

        tk.Button(card, text="MASUK", command=login, bg=PINK, fg=WHITE,
                  activebackground=DARK_PINK, activeforeground=WHITE,
                  relief="flat", font=("Arial", 10, "bold"),
                  cursor="hand2", padx=20, pady=10).pack(fill="x")
        password.bind("<Return>", login)
        user.focus()

    def make_header(self, subtitle):
        header = tk.Frame(self.root, bg=WHITE, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="♡ FAMIRA", font=("Arial", 22, "bold"),
                 bg=WHITE, fg=DARK_PINK).pack(side="left", padx=24)
        tk.Label(header, text=subtitle, font=("Arial", 10),
                 bg=WHITE, fg=MUTED).pack(side="left", padx=16)
        tk.Label(header, text=f"Hi, {self.username}  |  Admin",
                 bg=WHITE, fg=TEXT, font=("Arial", 9, "bold")).pack(side="right", padx=22)
        line = tk.Frame(self.root, bg=SOFT_PINK, height=3)
        line.pack(fill="x")

    def make_nav(self):
        nav = tk.Frame(self.root, bg=PALE_PINK, padx=22, pady=10)
        nav.pack(fill="x")
        for title, command in [
            ("Beranda & Katalog", self.show_store),
            ("Kelola Produk", self.show_products),
            ("Riwayat Pesanan", self.show_history),
            ("Ubah Password", self.change_password),
            ("Logout", self.logout)
        ]:
            tk.Button(nav, text=title, command=command, bg=PALE_PINK,
                      fg=DARK_PINK, activebackground=SOFT_PINK,
                      relief="flat", font=("Arial", 9, "bold"),
                      cursor="hand2", padx=12, pady=5).pack(side="left", padx=3)

    def show_store(self):
        self.clear()
        self.root.configure(bg=PALE_PINK)
        self.make_header("Selamat datang di FAMIRA")
        self.make_nav()

        main = tk.Frame(self.root, bg=PALE_PINK, padx=20, pady=14)
        main.pack(fill="both", expand=True)

        banner = tk.Frame(main, bg="#FBCFE8", height=125)
        banner.pack(fill="x", pady=(0, 13))
        banner.pack_propagate(False)
        tk.Label(banner, text="HALO, FASHION LOVERS! ♡", bg="#FBCFE8",
                 fg="#9D174D", font=("Arial", 10, "bold")).pack(anchor="w", padx=22, pady=(17, 0))
        tk.Label(banner, text="Selamat Datang di FAMIRA",
                 bg="#FBCFE8", fg="#831843",
                 font=("Arial", 23, "bold")).pack(anchor="w", padx=22, pady=(3, 0))
        tk.Label(banner, text="Temukan gaya favoritmu dan tampil percaya diri setiap hari.",
                 bg="#FBCFE8", fg="#9D174D",
                 font=("Arial", 10)).pack(anchor="w", padx=22, pady=(3, 0))

        toolbar = tk.Frame(main, bg=PALE_PINK)
        toolbar.pack(fill="x", pady=(0, 12))
        self.search_var = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=35)
        search.pack(side="left", ipady=5)
        self.category_var = tk.StringVar(value="Semua")
        combo = ttk.Combobox(toolbar, textvariable=self.category_var,
                             state="readonly", width=17,
                             values=["Semua", "Atasan", "Bawahan", "Dress", "Outer",
                                     "Hijab", "Tas", "Aksesori"])
        combo.pack(side="left", padx=8, ipady=4)
        tk.Button(toolbar, text="Cari Produk", command=self.refresh_cards,
                  bg=PINK, fg=WHITE, relief="flat", padx=16,
                  font=("Arial", 9, "bold")).pack(side="left")
        search.bind("<Return>", lambda e: self.refresh_cards())
        combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_cards())

        body = tk.Frame(main, bg=PALE_PINK)
        body.pack(fill="both", expand=True)
        catalog_panel = tk.Frame(body, bg=PALE_PINK)
        catalog_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))
        tk.Label(catalog_panel, text="Rekomendasi untukmu",
                 bg=PALE_PINK, fg=TEXT,
                 font=("Arial", 15, "bold")).pack(anchor="w", pady=(0, 8))

        self.cards_canvas = tk.Canvas(catalog_panel, bg=PALE_PINK,
                                      highlightthickness=0)
        scroll = ttk.Scrollbar(catalog_panel, orient="vertical",
                               command=self.cards_canvas.yview)
        self.cards_canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.cards_canvas.pack(side="left", fill="both", expand=True)
        self.cards_frame = tk.Frame(self.cards_canvas, bg=PALE_PINK)
        self.cards_window = self.cards_canvas.create_window(
            (0, 0), window=self.cards_frame, anchor="nw"
        )
        self.cards_frame.bind("<Configure>", self.update_scroll)
        self.cards_canvas.bind("<Configure>", self.resize_cards_frame)

        cart_panel = tk.Frame(body, bg=WHITE, width=330,
                              highlightbackground="#F9A8D4", highlightthickness=1)
        cart_panel.pack(side="right", fill="y")
        cart_panel.pack_propagate(False)
        tk.Label(cart_panel, text="♡ Keranjang Saya",
                 bg=WHITE, fg=DARK_PINK,
                 font=("Arial", 15, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        self.cart_tree = ttk.Treeview(cart_panel,
                                      columns=("product", "qty", "subtotal"),
                                      show="headings", height=13)
        for col, title, width in [
            ("product", "Produk", 135), ("qty", "Qty", 40),
            ("subtotal", "Subtotal", 115)
        ]:
            self.cart_tree.heading(col, text=title)
            self.cart_tree.column(col, width=width, anchor="center")
        self.cart_tree.pack(fill="both", expand=True, padx=10, pady=5)
        self.total_label = tk.Label(cart_panel, text="TOTAL  Rp0",
                                    bg=WHITE, fg=DARK_PINK,
                                    font=("Arial", 15, "bold"))
        self.total_label.pack(anchor="w", padx=14, pady=12)
        ttk.Button(cart_panel, text="Hapus Item", command=self.remove_cart_item).pack(fill="x", padx=10, pady=4)
        tk.Button(cart_panel, text="CHECKOUT SEKARANG",
                  command=self.checkout, bg=PINK, fg=WHITE,
                  activebackground=DARK_PINK, relief="flat",
                  font=("Arial", 10, "bold"), pady=10).pack(fill="x", padx=10, pady=5)
        ttk.Button(cart_panel, text="Kosongkan Keranjang",
                   command=self.clear_cart).pack(fill="x", padx=10, pady=4)

        self.refresh_cards()
        self.refresh_cart()

    def update_scroll(self, event=None):
        self.cards_canvas.configure(scrollregion=self.cards_canvas.bbox("all"))

    def resize_cards_frame(self, event):
        self.cards_canvas.itemconfigure(self.cards_window, width=event.width)

    def refresh_cards(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
        products = self.db.products(self.search_var.get().strip(),
                                    self.category_var.get())
        if not products:
            tk.Label(self.cards_frame, text="Produk tidak ditemukan.",
                     bg=PALE_PINK, fg=MUTED).grid(row=0, column=0, padx=20, pady=30)
            return

        for index, product in enumerate(products):
            row, col = divmod(index, 3)
            card = tk.Frame(self.cards_frame, bg=WHITE, padx=10, pady=10,
                            highlightbackground="#FBCFE8", highlightthickness=1)
            card.grid(row=row, column=col, padx=7, pady=7, sticky="nsew")
            photo = self.images.get(product["code"], (190, 165), product["image_path"] or "")
            if photo:
                img_label = tk.Label(card, image=photo, bg=WHITE)
                img_label.image = photo
            else:
                img_label = tk.Label(card, text="♡\nFASHION",
                                     width=25, height=9, bg="#FCE7F3",
                                     fg=DARK_PINK, font=("Arial", 16, "bold"))
            img_label.pack()
            tk.Label(card, text=product["name"], bg=WHITE, fg=TEXT,
                     font=("Arial", 10, "bold"), wraplength=205).pack(anchor="w", pady=(8, 2))
            tk.Label(card, text=f'{product["category"]}  •  {product["size"]}  •  {product["color"]}',
                     bg=WHITE, fg=MUTED, font=("Arial", 8),
                     wraplength=205).pack(anchor="w")
            tk.Label(card, text=self.money(product["price"]),
                     bg=WHITE, fg=DARK_PINK,
                     font=("Arial", 11, "bold")).pack(anchor="w", pady=(5, 2))
            tk.Label(card, text=f'Stok: {product["stock"]}',
                     bg=WHITE, fg=MUTED, font=("Arial", 8)).pack(anchor="w")
            tk.Button(card, text="＋ Tambah ke Keranjang",
                      command=lambda p=product: self.add_to_cart(p["code"]),
                      bg=PINK, fg=WHITE, activebackground=DARK_PINK,
                      relief="flat", font=("Arial", 8, "bold"),
                      cursor="hand2", pady=6).pack(fill="x", pady=(8, 0))
        for col in range(3):
            self.cards_frame.grid_columnconfigure(col, weight=1, uniform="product_cards")
        self.cards_canvas.yview_moveto(0)

    def add_to_cart(self, code):
        product = self.db.product(code)
        qty = simpledialog.askinteger(
            "Jumlah produk", f'{product["name"]}\nMasukkan jumlah:',
            parent=self.root, initialvalue=1, minvalue=1
        )
        if qty is None:
            return
        try:
            self.cart.add(product, qty)
            self.refresh_cart()
        except ValueError as exc:
            messagebox.showwarning("Stok tidak cukup", str(exc))

    def refresh_cart(self):
        if not hasattr(self, "cart_tree"):
            return
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)
        for item in self.cart.items:
            self.cart_tree.insert("", "end", iid=item["code"], values=(
                item["name"], item["qty"],
                self.money(item["price"] * item["qty"])
            ))
        self.total_label.config(text=f"TOTAL  {self.money(self.cart.total())}")

    def remove_cart_item(self):
        selected = self.cart_tree.selection()
        if not selected:
            messagebox.showwarning("Pilih item", "Pilih item dalam keranjang.")
            return
        self.cart.remove(selected[0])
        self.refresh_cart()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def checkout(self):
        if not self.cart.items:
            messagebox.showwarning("Keranjang kosong", "Tambahkan produk terlebih dahulu.")
            return
        customer = simpledialog.askstring("Checkout", "Nama pelanggan:", parent=self.root)
        if customer is None:
            return
        customer = customer.strip() or "Pelanggan"
        payment = simpledialog.askinteger(
            "Pembayaran", f"Total: {self.money(self.cart.total())}\nUang diterima:",
            parent=self.root, minvalue=0
        )
        if payment is None:
            return
        invoice = "FM-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        items = [x.copy() for x in self.cart.items]
        try:
            total, change = self.db.checkout(invoice, customer, items, payment)
            self.last_receipt = self.make_receipt(
                invoice, customer, items, total, payment, change
            )
            self.cart.clear()
            self.show_store()
            self.show_receipt()
        except (ValueError, sqlite3.Error) as exc:
            messagebox.showerror("Checkout gagal", str(exc))

    def make_receipt(self, invoice, customer, items, total, payment, change):
        lines = [
            "              FAMIRA",
            "            FASHION STORE",
            "=" * 38, f"No. Pesanan : {invoice}",
            f"Tanggal     : {datetime.now():%d-%m-%Y %H:%M}",
            f"Pelanggan   : {customer}", "-" * 38
        ]
        for item in items:
            lines.append(f'{item["name"]} ({item["size"]}, {item["color"]})')
            lines.append(f'{item["qty"]} x Rp{item["price"]:,} = Rp{item["qty"]*item["price"]:,}')
        lines += ["-" * 38, f"TOTAL       : Rp{total:,}",
                  f"PEMBAYARAN  : Rp{payment:,}", f"KEMBALIAN   : Rp{change:,}",
                  "=" * 38, "     Terima kasih sudah berbelanja!"]
        return "\n".join(lines)

    def show_receipt(self):
        win = tk.Toplevel(self.root)
        win.title("Bukti Pembelian")
        win.geometry("440x520")
        box = tk.Text(win, font=("Courier New", 10), padx=15, pady=15)
        box.pack(fill="both", expand=True)
        box.insert("1.0", self.last_receipt)
        box.config(state="disabled")

        def save():
            path = filedialog.asksaveasfilename(
                defaultextension=".txt", initialfile="struk_famira.txt",
                filetypes=[("Text", "*.txt")]
            )
            if path:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(self.last_receipt)
                messagebox.showinfo("Berhasil", "Struk berhasil disimpan.")
        ttk.Button(win, text="Simpan Struk", command=save).pack(pady=8)

    def show_products(self):
        self.clear()
        self.root.configure(bg=PALE_PINK)
        self.make_header("Manajemen katalog")
        self.make_nav()
        main = tk.Frame(self.root, bg=PALE_PINK, padx=20, pady=16)
        main.pack(fill="both", expand=True)
        form = tk.LabelFrame(main, text="Tambah / Edit Produk",
                             bg=WHITE, padx=10, pady=10)
        form.pack(fill="x")
        fields = [("Kode", 10), ("Nama", 18), ("Kategori", 12),
                  ("Ukuran", 10), ("Warna", 12), ("Harga", 12), ("Stok", 8)]
        self.product_entries = {}
        for i, (label, width) in enumerate(fields):
            tk.Label(form, text=label, bg=WHITE, fg=TEXT).grid(row=0, column=i, sticky="w", padx=4)
            entry = ttk.Entry(form, width=width)
            entry.grid(row=1, column=i, padx=4, pady=6, ipady=4)
            self.product_entries[label] = entry

        self.selected_image_path = ""
        self.image_status = tk.Label(form, text="Belum ada foto dipilih",
                                     bg=WHITE, fg=MUTED, font=("Arial", 8))
        self.image_status.grid(row=2, column=0, columnspan=5, sticky="w", padx=5, pady=(5, 0))
        tk.Button(form, text="Pilih Foto Produk", command=self.choose_product_image,
                  bg=SOFT_PINK, fg=DARK_PINK, relief="flat",
                  font=("Arial", 9, "bold"), padx=10, pady=5).grid(row=2, column=5, padx=4, pady=5)
        ttk.Button(form, text="Simpan", command=self.save_product).grid(row=1, column=7, padx=4)
        ttk.Button(form, text="Bersihkan", command=self.clear_product_form).grid(row=1, column=8, padx=4)

        cols = ("code", "name", "category", "size", "color", "price", "stock")
        self.product_tree = ttk.Treeview(main, columns=cols, show="headings", height=18)
        for col, title in zip(cols, ["Kode", "Nama Produk", "Kategori", "Ukuran", "Warna", "Harga", "Stok"]):
            self.product_tree.heading(col, text=title)
            self.product_tree.column(col, width=145, anchor="center")
        self.product_tree.pack(fill="both", expand=True, pady=12)
        self.product_tree.bind("<<TreeviewSelect>>", self.select_product)
        ttk.Button(main, text="Hapus Produk Terpilih", command=self.delete_product).pack(anchor="e")
        self.refresh_product_table()

    def choose_product_image(self):
        path = filedialog.askopenfilename(
            title="Pilih foto produk",
            filetypes=[("File gambar", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
                       ("Semua file", "*.*")]
        )
        if not path:
            return
        if not PIL_AVAILABLE:
            messagebox.showwarning(
                "Pillow belum terpasang",
                "Untuk menampilkan foto JPG/PNG, instal Pillow terlebih dahulu dengan:\\n\\npip install pillow"
            )
            return
        self.selected_image_path = path
        self.image_status.config(text="Foto dipilih: " + os.path.basename(path),
                                 fg=DARK_PINK)

    def refresh_product_table(self):
        for row in self.product_tree.get_children():
            self.product_tree.delete(row)
        for p in self.db.products():
            self.product_tree.insert("", "end", values=(
                p["code"], p["name"], p["category"], p["size"],
                p["color"], self.money(p["price"]), p["stock"]
            ))

    def save_product(self):
        try:
            d = {k: v.get().strip() for k, v in self.product_entries.items()}
            if not all(d.values()):
                raise ValueError("Semua kolom wajib diisi.")
            price, stock = int(d["Harga"]), int(d["Stok"])
            if price < 0 or stock < 0:
                raise ValueError("Harga dan stok tidak boleh negatif.")
            code_value = d["Kode"].upper()
            saved_image = ""
            if self.selected_image_path:
                extension = os.path.splitext(self.selected_image_path)[1].lower()
                if extension not in (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"):
                    raise ValueError("Format foto harus JPG, JPEG, PNG, GIF, BMP, atau WEBP.")
                os.makedirs("product_images", exist_ok=True)
                saved_image = os.path.join("product_images", code_value + extension)
                shutil.copy2(self.selected_image_path, saved_image)

            self.db.save_product(code_value, d["Nama"], d["Kategori"],
                                 d["Ukuran"], d["Warna"], price, stock, saved_image)
            self.images.clear_cache(code_value)
            self.refresh_product_table()
            self.clear_product_form()
            messagebox.showinfo("Berhasil", "Produk berhasil disimpan.")
        except ValueError as exc:
            messagebox.showwarning("Periksa data", str(exc))
        except sqlite3.IntegrityError:
            messagebox.showerror("Gagal", "Kode produk sudah digunakan.")

    def select_product(self, event=None):
        selected = self.product_tree.selection()
        if not selected:
            return
        values = list(self.product_tree.item(selected[0], "values"))
        values[5] = values[5].replace("Rp", "").replace(".", "")
        for entry, value in zip(self.product_entries.values(), values):
            entry.delete(0, "end")
            entry.insert(0, value)

    def clear_product_form(self):
        for entry in self.product_entries.values():
            entry.delete(0, "end")
        self.selected_image_path = ""
        if hasattr(self, "image_status"):
            self.image_status.config(text="Belum ada foto dipilih", fg=MUTED)

    def delete_product(self):
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showwarning("Pilih produk", "Pilih produk yang akan dihapus.")
            return
        code = self.product_tree.item(selected[0], "values")[0]
        if messagebox.askyesno("Konfirmasi", f"Hapus produk {code}?"):
            self.db.delete_product(code)
            self.refresh_product_table()

    def show_history(self):
        self.clear()
        self.root.configure(bg=PALE_PINK)
        self.make_header("Riwayat transaksi")
        self.make_nav()
        main = tk.Frame(self.root, bg=PALE_PINK, padx=20, pady=16)
        main.pack(fill="both", expand=True)
        cols = ("invoice", "date", "customer", "product", "size", "color", "qty", "subtotal")
        tree = ttk.Treeview(main, columns=cols, show="headings", height=22)
        titles = ["No. Pesanan", "Tanggal", "Pelanggan", "Produk",
                  "Ukuran", "Warna", "Qty", "Subtotal"]
        for col, title in zip(cols, titles):
            tree.heading(col, text=title)
            tree.column(col, width=140, anchor="center")
        tree.pack(fill="both", expand=True)
        for row in self.db.history():
            tree.insert("", "end", values=(
                row["invoice"], row["order_date"], row["customer"],
                row["product_name"], row["size"], row["color"],
                row["quantity"], self.money(row["subtotal"])
            ))

    def change_password(self):
        """Dialog untuk mengganti password akun yang sedang login."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ubah Password - Famira")
        dialog.configure(bg=WHITE)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="UBAH PASSWORD", bg=WHITE, fg=DARK_PINK,
                 font=("Arial", 16, "bold")).pack(padx=28, pady=(22, 16))
        form = tk.Frame(dialog, bg=WHITE)
        form.pack(padx=28, fill="x")
        fields = []
        for label in ("Password lama", "Password baru", "Ulangi password baru"):
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Arial", 9, "bold")).pack(anchor="w", pady=(7, 3))
            entry = ttk.Entry(form, width=34, show="*")
            entry.pack(fill="x", ipady=5)
            fields.append(entry)

        def save_password():
            old, new, confirm = [field.get() for field in fields]
            if not old or not new or not confirm:
                messagebox.showwarning("Data belum lengkap", "Semua kolom harus diisi.", parent=dialog)
                return
            if not self.db.login(self.username, old):
                messagebox.showerror("Password salah", "Password lama tidak sesuai.", parent=dialog)
                fields[0].focus_set()
                return
            if len(new) < 6:
                messagebox.showwarning("Password terlalu pendek", "Gunakan minimal 6 karakter.", parent=dialog)
                fields[1].focus_set()
                return
            if new != confirm:
                messagebox.showerror("Tidak cocok", "Ulangan password baru belum sama.", parent=dialog)
                fields[2].focus_set()
                return
            self.db.change_password(self.username, old, new)
            messagebox.showinfo("Berhasil", "Password Famira berhasil diganti.", parent=dialog)
            dialog.destroy()

        tk.Button(dialog, text="SIMPAN PASSWORD", command=save_password,
                  bg=PINK, fg=WHITE, activebackground=DARK_PINK,
                  relief="flat", font=("Arial", 9, "bold"),
                  pady=9, cursor="hand2").pack(fill="x", padx=28, pady=20)
        fields[0].focus_set()

    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.cart.clear()
            self.username = None
            self.show_login()

    def close(self):
        self.db.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FashionMartApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
