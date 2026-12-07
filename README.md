# 🍳 CookPedia

**CookPedia** adalah aplikasi web manajemen resep dan pelacak kalori harian. Pengguna dapat menyimpan resep, menjelajahinya berdasarkan kategori, mencatat kalori makanan, dan mengunduh laporan resep dalam berbagai format. Aplikasi dibangun dengan **Python + Streamlit** untuk tampilan dan **Supabase (PostgreSQL)** sebagai database, dengan arsitektur berorientasi objek (OOP).

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|---|---|
| **Autentikasi** | Daftar & login. Password di-hash dengan PBKDF2-HMAC-SHA256 (200.000 iterasi + salt acak). |
| **Dashboard** | Ringkasan statistik (total resep, kategori, favorit, rata-rata kalori) dan resep yang paling sering dimasak. |
| **Explore Resep** | Telusuri resep per kategori, plus pencarian berdasarkan nama atau bahan. |
| **Manage Resep** | Tambah, ubah, dan hapus resep, lengkap dengan upload foto (maks. 2 MB, JPG/PNG) atau URL gambar. |
| **Resep Favorit** | Tandai resep sebagai favorit dan lihat koleksinya. |
| **Kalori Tracker** | Catat makanan per waktu makan, pantau target harian, dan lihat grafik 7 hari terakhir. |
| **Tombol "Saya masak ini"** | Menambah hitungan masak sekaligus mencatat kalori resep ke tracker. |
| **Laporan / Ekspor** | Unduh resep terpilih sebagai **PDF, CSV, TXT, atau JSON**. |
| **Profil** | Ubah data diri, lihat BMI, atur target kalori, dan ganti password. |
| **Resep bawaan** | Akun baru otomatis mendapat 30 resep contoh (`resep.json`), 5 untuk tiap kategori. |

**Kategori resep:** Makanan Utama, Sarapan, Makanan Sehat, Dessert, Camilan, Minuman.
**Waktu makan:** Sarapan, Makan Siang, Makan Malam, Camilan.

---

## 🧰 Teknologi

- **Python 3.9+**
- [Streamlit](https://streamlit.io/): antarmuka web
- [psycopg2-binary](https://pypi.org/project/psycopg2-binary/): koneksi PostgreSQL
- [ReportLab](https://www.reportlab.com/): pembuatan laporan PDF
- [Supabase](https://supabase.com/): database PostgreSQL (koneksi SSL)

---

## 📁 Struktur Proyek

```
CookPedia/
├── frontend.py                 # Antarmuka Streamlit (halaman, navigasi, CSS)
├── backend.py                  # Model, akses database, service, dan exporter
├── resep.json                  # 30 resep bawaan untuk akun baru
├── requirements.txt            # Dependensi Python
├── gitignore.txt               # Isi .gitignore (ganti nama menjadi .gitignore)
├── recipes_rows.sql            # Data resep contoh (INSERT) dari Supabase
├── users_rows.sql              # Ekspor tabel users (kosong)
├── calorie_logs_rows.sql       # Ekspor tabel calorie_logs (kosong)
├── ERD_CookPedia.png           # Diagram ERD
└── supabase-schema-*.png       # Tangkapan skema Supabase
```

---

## 🏗️ Arsitektur & Konsep OOP

Kode dipisah menjadi dua lapisan: `backend.py` (logika & data) dan `frontend.py` (tampilan).

### Backend (`backend.py`)

| Kelas | Peran | Konsep OOP |
|---|---|---|
| `User`, `Recipe` | Model data (`Recipe.validate()`, `User.bmi`) | Encapsulation |
| `Database` | Koneksi PostgreSQL, `query()` dan `execute()` | Encapsulation (URL privat) |
| `BaseService` → `AuthService`, `RecipeService`, `CalorieService` | Logika bisnis per domain | Inheritance |
| `Exporter` (abstrak) → `PDFExporter`, `CSVExporter`, `TextExporter`, `JSONExporter` | Ekspor laporan | Abstraction & Polymorphism |
| `CookPedia` | Kelas utama yang menggabungkan semua service | Composition |

### Frontend (`frontend.py`)

| Kelas | Peran |
|---|---|
| `BasePage` (abstrak) | Kerangka semua halaman dengan method `render()` |
| `RecipePage` | Induk halaman yang menampilkan kartu resep |
| `DashboardPage`, `ExplorePage`, `FavoritePage` | Turunan `RecipePage` |
| `ManagePage`, `ReportPage`, `CaloriePage`, `ProfilePage`, `AuthPage` | Turunan `BasePage` |
| `CookPediaUI` | Navigasi: sidebar, topbar, dan pemilihan halaman |

---

## 🗄️ Database

Database memakai **3 tabel** dengan relasi one-to-many dari `users`.

![ERD CookPedia](ERD_CookPedia.png)

- **`users`**: `id`, `username` (unik), `name`, `email` (unik), `password`, `gender`, `age`, `weight`, `height`, `calorie_target`, `joined`
- **`recipes`**: `id`, `user_id` (FK), `name`, `category`, `ingredients`, `steps`, `calories`, `minutes`, `servings`, `image_url`, `photo` (bytea), `favorite`, `cooked`, `created`, `origin`, `description`, `tools`, `notes`
- **`calorie_logs`**: `id`, `user_id` (FK), `day`, `meal`, `food`, `calories`

Skema juga dapat dilihat pada `supabase-schema-fyoqqxaonpweowvkctto.png`.

---

## 🚀 Cara Menjalankan

### 1. Clone & siapkan lingkungan

```bash
git clone <url-repo-anda>
cd CookPedia

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Siapkan database Supabase

1. Buat proyek baru di [Supabase](https://supabase.com/).
2. Buka **SQL Editor**, lalu buat tabel `users`, `recipes`, dan `calorie_logs` sesuai ERD di atas.
   > File `schema.sql` tidak disertakan di arsip proyek ini. Gunakan ERD dan tangkapan skema sebagai acuan, atau ekspor skema dari proyek Supabase Anda. Pastikan `id` bertipe auto-increment (identity/serial) dan `favorite` serta `cooked` memiliki nilai default (`false` dan `0`).
3. Salin **connection string** PostgreSQL dari *Project Settings → Database*.

### 3. Atur kredensial

Buat file `.streamlit/secrets.toml`:

```toml
DATABASE_URL = "postgresql://postgres:<password>@<host>:5432/postgres"
```

> ⚠️ Jangan commit file ini. Ganti nama `gitignore.txt` menjadi `.gitignore` agar `.streamlit/secrets.toml` ikut diabaikan.

### 4. Jalankan aplikasi

```bash
streamlit run frontend.py
```

Buka `http://localhost:8501`, daftar akun baru, dan 30 resep contoh akan otomatis tersedia.

---

## 📖 Cara Penggunaan Fitur

### 1. Daftar & Login
1. Pada halaman awal, klik **Belum punya akun? Daftar**.
2. Isi **Data akun**: nama lengkap, username (3-20 karakter: huruf, angka, titik, garis bawah), email, dan password (minimal 6 karakter, ketik ulang untuk konfirmasi).
3. Isi **Data tubuh**: jenis kelamin, usia, berat, tinggi, dan target kalori harian.
4. Klik **Sign up**. Anda langsung masuk dan mendapat 30 resep contoh.
5. Untuk masuk di lain waktu, isi username dan password lalu klik **Sign in**.

### 2. Dashboard
- Menampilkan sapaan, tanggal hari ini, dan empat kartu statistik: total resep, jumlah kategori, resep favorit, dan rata-rata kalori.
- Bagian **Sering dimasak** menampilkan resep yang paling banyak ditandai sudah dimasak. Klik **Lihat semua** untuk membuka Explore Resep.
- Bar atas menampilkan total **kkal hari ini** dan tombol **Tambah resep** sebagai jalan pintas.

### 3. Explore Resep (mencari resep)
1. Buka menu **Explore Resep**.
2. Pilih kategori lewat tombol pil (**Semua**, Makanan Utama, Sarapan, dan seterusnya).
3. Ketik nama resep atau bahan di kolom **Cari** pada bagian atas, lalu tekan Enter. Anda otomatis dibawa ke halaman Explore.
4. Klik **Lihat resep** pada kartu untuk membuka bahan, langkah, alat, asal, dan catatan.

### 4. Memasak & Mencatat Kalori Otomatis
1. Buka **Lihat resep** pada kartu resep.
2. Pilih waktu makan di **Dimakan saat**.
3. Klik **Saya masak ini (catat kalori)**. Jumlah "x dimasak" bertambah dan kalori resep tercatat otomatis di Kalori Tracker hari ini.

### 5. Resep Favorit
- Klik **Favoritkan** pada kartu resep untuk menandainya. Klik **Hapus favorit** untuk membatalkan.
- Semua resep favorit dikumpulkan di menu **Resep Favorit**.

### 6. Manage Resep (tambah, ubah, hapus)
**Tambah resep**
1. Buka **Manage Resep**, pilih **Tambah resep** (atau klik tombol **Tambah resep** di bar atas).
2. Isi nama, kategori, kalori per sajian, waktu (menit), dan porsi.
3. Tulis bahan dan langkah memasak, **satu item per baris**.
4. Opsional: unggah foto (JPG/PNG, maks. 2 MB) atau isi URL gambar yang diawali `http://` atau `https://`.
5. Klik **Tambah resep**.

**Ubah resep**
1. Pilih **Ubah resep**, lalu pilih resep dari daftar.
2. Ubah isian yang diperlukan. Centang **Hapus foto yang tersimpan** jika ingin menghapus foto.
3. Klik **Simpan perubahan**.

**Hapus resep**
1. Pada mode **Ubah resep**, buka bagian **Hapus resep ini**.
2. Centang **Saya yakin ingin menghapusnya**, lalu klik **Hapus permanen**. Resep yang dihapus tidak dapat dikembalikan.

### 7. Kalori Tracker
1. Buka **Kalori Tracker**, lalu pilih **Tanggal** (tidak bisa melewati hari ini).
2. Lihat ringkasan **Dikonsumsi**, **Target**, dan **Sisa** (atau **Kelebihan**) beserta bar progres.
3. Pada **Catat makanan**, pilih **Sumber**: *Input manual*, atau salah satu resep Anda (nama dan kalori terisi otomatis).
4. Pilih waktu makan, isi nama makanan dan kalori, lalu klik **Tambah catatan**.
5. Hapus catatan yang salah dengan tombol **Hapus** di sampingnya.
6. Grafik **7 hari terakhir** menampilkan total kalori per hari.

### 8. Laporan (ekspor resep)
1. Buka menu **Laporan**.
2. Pilih resep tertentu di kotak pilihan, atau kosongkan untuk mengekspor **semua** resep.
3. Periksa pratinjau tabel, lalu klik salah satu tombol unduh: **PDF**, **CSV (Excel)**, **TXT**, atau **JSON**.

### 9. Profil
- Lihat **BMI** dan target kalori Anda.
- Ubah nama, email, jenis kelamin, usia, berat, tinggi, dan target kalori, lalu klik **Simpan profil**.
- Buka **Ganti password**, isi password lama dan baru (minimal 6 karakter), lalu klik **Ganti password**.
- Klik **Logout** untuk keluar.

---

## 🔒 Keamanan

- Password di-hash dengan **PBKDF2-HMAC-SHA256** (salt acak 16 byte, 200.000 iterasi) dan dibandingkan dengan `hmac.compare_digest`.
- Semua query SQL memakai **parameterized query**, sehingga aman dari SQL injection.
- Setiap operasi data difilter dengan `user_id`, jadi pengguna hanya bisa mengakses datanya sendiri.
- Ekspor CSV melindungi dari *formula injection* di Excel.
- Konten pengguna di-escape (`html.escape`) sebelum ditampilkan sebagai HTML.
- URL database dibaca dari `st.secrets`, bukan ditulis di kode.

---

## 📝 Catatan

- Nilai kalori pada resep bawaan hanyalah **perkiraan**.
- Tema aplikasi dipaksa ke mode terang agar tampilan konsisten.
- Foto resep disimpan langsung di database (kolom `bytea`), dengan batas 2 MB per foto.

---

## 📄 Lisensi

**All Rights Reserved.**

Copyright © 2026 CookPedia. Seluruh hak cipta dilindungi. Kode, desain, dan isi proyek ini tidak boleh disalin, dimodifikasi, didistribusikan, atau digunakan, baik sebagian maupun seluruhnya, tanpa izin tertulis dari pemilik hak cipta.
