# perpus_oop.py
# -- coding: utf-8 --

import streamlit as st
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt

DATA_FILE = "books.json"

# ======================================================================
# === CLASS BOOK ========================================================
# ======================================================================

class Book:
    def __init__(self, id, title, author, year, available=True,
                 borrower="", borrow_date="", return_date=""):
        self.id = id
        self.title = title
        self.author = author
        self.year = year
        self.available = available
        self.borrower = borrower
        self.borrow_date = borrow_date
        self.return_date = return_date

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "available": self.available,
            "borrower": self.borrower,
            "borrow_date": self.borrow_date,
            "return_date": self.return_date
        }

    @staticmethod
    def from_dict(d):
        return Book(
            id=d.get("id"),
            title=d.get("title"),
            author=d.get("author"),
            year=d.get("year"),
            available=d.get("available", True),
            borrower=d.get("borrower", ""),
            borrow_date=d.get("borrow_date", ""),
            return_date=d.get("return_date", "")
        )

# ======================================================================
# === CLASS LIBRARY =====================================================
# ======================================================================

class Library:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.books = []
        self.load()

    # --- File Handling -------------------------------------------------
    def load(self):
        if not os.path.exists(self.path):
            self.save()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.books = [Book.from_dict(x) for x in data]
        except:
            self.books = []
            self.save()

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.books], f, ensure_ascii=False, indent=2)

    # --- Utility -------------------------------------------------------
    def next_id(self):
        if not self.books:
            return 1
        return max(b.id for b in self.books) + 1

    def find(self, book_id):
        for b in self.books:
            if b.id == book_id:
                return b
        return None

    # --- CRUD Buku -----------------------------------------------------
    def add_book(self, title, author, year):
        new_book = Book(
            id=self.next_id(),
            title=title,
            author=author,
            year=int(year)
        )
        self.books.append(new_book)
        self.save()
        return new_book

    # --- Logic Pinjam --------------------------------------------------
    def borrow_book(self, book_id, borrower_name):
        b = self.find(book_id)
        if not b:
            return False, "Buku tidak ditemukan."
        if not b.available:
            return False, "Buku sedang dipinjam."
        b.available = False
        b.borrower = borrower_name
        b.borrow_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        b.return_date = ""
        self.save()
        return True, "Buku berhasil dipinjam."

    # --- Logic Kembalikan ----------------------------------------------
    def return_book(self, book_id):
        b = self.find(book_id)
        if not b:
            return False, "Buku tidak ditemukan."
        b.available = True
        b.return_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        b.borrower = ""
        b.borrow_date = ""
        self.save()
        return True, "Buku berhasil dikembalikan."

# ======================================================================
# === STREAMLIT UI ======================================================
# ======================================================================

st.set_page_config(page_title="Perpustakaan OOP", layout="wide")
st.title("📚 Perpustakaan (Versi OOP)")

# Init Library Object
if "lib" not in st.session_state:
    st.session_state.lib = Library()
lib = st.session_state.lib

# ======================================================================
# TAMBAH BUKU
# ======================================================================
st.sidebar.header("Tambah Buku")
with st.sidebar.form("add_form"):
    title = st.text_input("Judul Buku")
    author = st.text_input("Pengarang")
    year = st.number_input("Tahun", 1000, 2100, 2024)
    submit_add = st.form_submit_button("Tambah")

    if submit_add:
        if title.strip() == "":
            st.sidebar.error("Judul tidak boleh kosong.")
        else:
            new = lib.add_book(title, author, year)
            st.sidebar.success(f"Buku '{new.title}' berhasil ditambahkan.")
            st.rerun()

# ======================================================================
# STATISTIK
# ======================================================================
st.markdown("## 📊 Statistik Perpustakaan")
total = len(lib.books)
available = sum(1 for b in lib.books if b.available)
borrowed = total - available

c1, c2, c3 = st.columns(3)
c1.metric("Total Buku", total)
c2.metric("Tersedia", available)
c3.metric("Dipinjam", borrowed)

# ======================================================================
# GRAFIK
# ======================================================================
st.markdown("### 📈 Grafik Tahun Terbit")
if lib.books:
    years = [b.year for b in lib.books]
    plt.figure(figsize=(6,4))
    plt.hist(years, bins=10)
    st.pyplot(plt)
else:
    st.info("Belum ada buku.")

st.markdown("### 🥧 Status Buku")
plt.figure(figsize=(4,4))
plt.pie([available, borrowed], labels=["Tersedia","Dipinjam"], autopct="%1.1f%%")
st.pyplot(plt)

# ======================================================================
# DAFTAR BUKU
# ======================================================================
st.markdown("## 📚 Daftar Buku")

query = st.text_input("Cari judul atau pengarang...")
filtered = [
    b for b in lib.books
    if query.lower() in b.title.lower() or query.lower() in b.author.lower()
] if query else lib.books

cols = st.columns([1,3,2,1,2,2,2,2])
headers = ["ID","Judul","Pengarang","Tahun","Status","Peminjam","Tgl Pinjam","Tgl Kembali"]
for c, h in zip(cols, headers):
    c.markdown(f"**{h}**")

for b in filtered:
    c0, c1, c2, c3, c4, c5, c6, c7 = st.columns([1,3,2,1,2,2,2,2])
    c0.write(b.id)
    c1.write(b.title)
    c2.write(b.author)
    c3.write(b.year)
    c4.write("Tersedia" if b.available else "Dipinjam")
    c5.write(b.borrower or "-")
    c6.write(b.borrow_date or "-")
    c7.write(b.return_date or "-")

# ======================================================================
# PINJAM / KEMBALIKAN
# ======================================================================
st.markdown("---")
st.subheader("🔄 Pinjam / Kembalikan Buku")

left, right = st.columns(2)

with left:
    bid = st.number_input("ID Buku", min_value=1, step=1, key="borrowid")
    borrower = st.text_input("Nama Peminjam")
    if st.button("Pinjam Buku"):
        ok, msg = lib.borrow_book(int(bid), borrower)
        (st.success if ok else st.error)(msg)
        st.rerun()

with right:
    rid = st.number_input("ID Buku", min_value=1, step=1, key="returnid")
    if st.button("Kembalikan Buku"):
        ok, msg = lib.return_book(int(rid))
        (st.success if ok else st.error)(msg)
        st.rerun()

st.caption(f"Data disimpan di {os.path.abspath(DATA_FILE)}")
