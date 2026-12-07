# 🍳 CookPedia

**CookPedia** adalah aplikasi web manajemen resep dan pelacak kalori harian. Pengguna dapat menyimpan resep masakan, menandai favorit, mencatat kalori makanan yang dikonsumsi, dan mengunduh koleksi resep dalam berbagai format. Antarmukanya dibuat dengan **Streamlit**, datanya disimpan di **Supabase (PostgreSQL)**.

> Dibuat dengan Python dan menerapkan konsep Pemrograman Berorientasi Objek (OOP): *encapsulation, inheritance, abstraction, polymorphism,* dan *composition*.

---

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| **Autentikasi** | Sign up dan sign in. Password di-hash dengan PBKDF2-HMAC-SHA256 (200.000 iterasi + salt acak). |
| **Dashboard** | Sapaan harian, statistik resep (total, baru bulan ini, jumlah kategori, favorit, rata-rata kalori), dan resep yang paling sering dimasak. |
| **Explore Resep** | Jelajahi resep per kategori dan cari berdasarkan nama atau bahan. |
| **Manage Resep** | Tambah, ubah, dan hapus resep, dengan foto (maks. 2 MB) atau URL gambar. |
| **Laporan** | Pilih resep lalu unduh sebagai **PDF, CSV, TXT,** atau **JSON**. |
| **Resep Favorit** | Koleksi pribadi resep yang ditandai favorit. |
| **Kalori Tracker** | Catat makanan per waktu makan, pantau total harian terhadap target, dan lihat riwayat 7 hari. |
| **Profil** | Ubah data diri (usia, berat, tinggi, target kalori), lihat BMI otomatis, dan ganti password. |
| **Resep bawaan** | Akun baru otomatis mendapat 30 resep contoh dari `resep.json`. |

Tombol **Masak** pada resep menaikkan penghitung "dimasak" dan langsung mencatat kalorinya ke Kalori Tracker hari itu.

**Kategori resep:** Makanan Utama, Sarapan, Makanan Sehat, Dessert, Camilan, Minuman.
**Waktu makan:** Sarapan, Makan Siang, Makan Malam, Camilan.

---

## 🧰 Teknologi

- [Python](https://www.python.org/) 3.9+
- [Streamlit](https://streamlit.io/): antarmuka web
- [psycopg2](https://www.psycopg.org/): koneksi PostgreSQL
- [Supabase](https://supabase.com/): database PostgreSQL terkelola
- [ReportLab](https://www.reportlab.com/): pembuatan laporan PDF

---

## 📁 Struktur Proyek

```
CookPedia/
├── backend.py        # Model, akses database, service, dan exporter
├── frontend.py       # Antarmuka Streamlit (halaman-halaman aplikasi)
├── resep.json        # 30 resep bawaan untuk akun baru
├── requirements.txt  # Dependensi Python
└── .gitignore        # (lihat catatan di bawah)
```

> **Catatan:** file di dalam arsip bernama `gitignore.txt`. Ubah namanya menjadi `.gitignore` agar Git membacanya. Isinya mengabaikan `.streamlit/secrets.toml`, `__pycache__/`, dan `*.db`.

---

## 🏗️ Arsitektur

### `backend.py`

| Lapisan | Class | Peran |
|---|---|---|
| **Model** | `User`, `Recipe` | Data pengguna (dengan properti `bmi`) dan resep (dengan `validate()`). |
| **Database** | `Database` | Membungkus koneksi PostgreSQL (`connect`, `query`, `execute`). URL koneksi disimpan privat (*encapsulation*). |
| **Service** | `BaseService` → `AuthService`, `RecipeService`, `CalorieService` | Logika bisnis. Semua service mewarisi `BaseService` (*inheritance*). |
| **Export** | `Exporter` (abstrak) → `PDFExporter`, `CSVExporter`, `TextExporter`, `JSONExporter` | Tiap format mengimplementasikan `export()` (*abstraction + polymorphism*). |
| **Fasad** | `CookPedia` | Menggabungkan semua service dalam satu objek (*composition*). |

Beberapa detail keamanan: query memakai parameter (`%s`) sehingga terlindung dari SQL injection, koneksi memakai `sslmode=require`, setiap query resep dan kalori dibatasi `user_id`, nilai CSV yang diawali `=`, `+`, `-`, atau `@` di-escape agar tidak dibaca sebagai rumus Excel, dan teks PDF di-escape sebelum dirender.

### `frontend.py`

Setiap halaman adalah class turunan `BasePage` dengan method `render()`:

```
BasePage (abstrak)
├── RecipePage              # induk halaman yang menampilkan kartu resep
│   ├── DashboardPage
│   ├── ExplorePage
│   └── FavoritePage
├── ManagePage
├── ReportPage
├── CaloriePage
├── ProfilePage
└── AuthPage
```

`CookPediaUI` mengatur sidebar, bar pencarian, dan pemilihan halaman. Aplikasi dipaksa memakai tema terang lewat `force_light_theme()`.

---

## 🚀 Menjalankan Secara Lokal

### 1. Prasyarat

- Python 3.9 atau lebih baru
- Akun [Supabase](https://supabase.com/) (gratis) dengan satu project

### 2. Kloning dan instal dependensi

```bash
git clone <url-repo-anda>
cd CookPedia

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Siapkan database

Di Supabase, buka **SQL Editor** lalu jalankan skema pada bagian [Skema Database](#-skema-database) di bawah.

### 4. Atur koneksi database

Buat file `.streamlit/secrets.toml`:

```toml
DATABASE_URL = "postgresql://postgres.<project-ref>:<password>@<host>:5432/postgres"
```

Connection string-nya ada di Supabase: **Project Settings → Database → Connection string**. Jangan commit file ini ke Git.

### 5. Jalankan

```bash
streamlit run frontend.py
```

Buka `http://localhost:8501`, daftar akun baru, dan 30 resep contoh akan langsung tersedia.

---

## 🗄️ Skema Database

Arsip proyek tidak menyertakan `schema.sql` (hanya disebut di komentar `backend.py`). Skema di bawah **disusun dari query pada kode**, jadi periksa lagi terhadap skema asli Anda bila ada.

```sql
CREATE TABLE users (
    id             SERIAL PRIMARY KEY,
    username       TEXT UNIQUE NOT NULL,
    name           TEXT NOT NULL,
    email          TEXT UNIQUE NOT NULL,
    password       TEXT NOT NULL,          -- format "salt:hash" (hex)
    gender         TEXT NOT NULL,
    age            INTEGER NOT NULL,
    weight         REAL NOT NULL,          -- kg
    height         REAL NOT NULL,          -- cm
    calorie_target INTEGER NOT NULL,
    joined         DATE NOT NULL
);

CREATE TABLE recipes (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    category    TEXT NOT NULL,
    ingredients TEXT NOT NULL,             -- satu bahan per baris
    steps       TEXT NOT NULL,             -- satu langkah per baris
    calories    INTEGER NOT NULL DEFAULT 0,
    minutes     INTEGER NOT NULL DEFAULT 1,
    servings    INTEGER NOT NULL DEFAULT 1,
    image_url   TEXT NOT NULL DEFAULT '',
    photo       BYTEA,
    favorite    BOOLEAN NOT NULL DEFAULT FALSE,
    cooked      INTEGER NOT NULL DEFAULT 0,
    created     DATE NOT NULL DEFAULT CURRENT_DATE,
    origin      TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    tools       TEXT NOT NULL DEFAULT '',
    notes       TEXT NOT NULL DEFAULT ''
);

CREATE TABLE calorie_logs (
    id       SERIAL PRIMARY KEY,
    user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    day      DATE NOT NULL,
    meal     TEXT NOT NULL,
    food     TEXT NOT NULL,
    calories INTEGER NOT NULL
);
```

---

## 📄 Format `resep.json`

Berisi daftar resep bawaan yang disalin ke setiap akun baru. Tiap entri memiliki field:

```json
{
  "name": "Nasi Goreng Ayam",
  "category": "Makanan Utama",
  "origin": "Indonesia",
  "minutes": 20,
  "servings": 1,
  "calories": 520,
  "description": "…",
  "ingredients": "satu bahan per baris, dipisah \\n",
  "tools": "Wajan • Spatula • Pisau",
  "steps": "satu langkah per baris, dipisah \\n",
  "notes": "…"
}
```

Isinya 30 resep, masing-masing 5 per kategori, dari berbagai asal (Indonesia, Jepang, Korea, Italia, Thailand, Prancis, dan lain-lain). Nilai kalori hanya perkiraan.

---

## ☁️ Deploy ke Streamlit Community Cloud

1. Push proyek ke GitHub (pastikan `secrets.toml` tidak ikut ter-commit).
2. Buat app baru di [share.streamlit.io](https://share.streamlit.io/) dengan `frontend.py` sebagai file utama.
3. Di **Advanced settings → Secrets**, isi `DATABASE_URL` seperti pada langkah 4 di atas.

---

## 📝 Lisensi

© 2026 CookPedia. **All rights reserved.**

Kode sumber dan seluruh isi repositori ini dilindungi hak cipta. Tanpa izin tertulis dari pemilik, tidak ada pihak yang boleh menyalin, memodifikasi, menyebarkan, atau menggunakan proyek ini, baik sebagian maupun seluruhnya.
