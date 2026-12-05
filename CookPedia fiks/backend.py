# backend.py - CookPedia
# isinya: class data, database Supabase (PostgreSQL), sama logika aplikasinya

import csv
import hashlib
import hmac
import io
import json
import os
import re
from abc import ABC, abstractmethod
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from xml.sax.saxutils import escape

import psycopg2
from psycopg2.extras import RealDictCursor
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

CATEGORIES = ["Makanan Utama", "Sarapan", "Makanan Sehat", "Dessert", "Camilan", "Minuman"]
MEAL_TIMES = ["Sarapan", "Makan Siang", "Makan Malam", "Camilan"]
GENDERS = ["Perempuan", "Laki-laki"]


# ================= MODEL =================
class User:
    def __init__(self, id, username, name, email, gender, age, weight, height,
                 calorie_target, joined):
        self.id = id
        self.username = username
        self.name = name
        self.email = email
        self.gender = gender
        self.age = age
        self.weight = weight
        self.height = height
        self.calorie_target = calorie_target
        self.joined = joined

    @property
    def bmi(self):
        # tinggi dari cm ke meter dulu
        meter = self.height / 100
        if meter == 0:
            return 0.0
        return round(self.weight / (meter * meter), 1)


class Recipe:
    def __init__(self, id, name, category, ingredients, steps, calories, minutes,
                 servings, image_url="", photo=None, favorite=False, cooked=0,
                 created="", origin="", description="", tools="", notes=""):
        self.id = id
        self.name = name
        self.category = category
        self.ingredients = ingredients    # satu bahan per baris
        self.steps = steps                # satu langkah per baris
        self.calories = calories          # kkal per sajian
        self.minutes = minutes
        self.servings = servings
        self.image_url = image_url
        self.photo = photo
        self.favorite = favorite
        self.cooked = cooked
        self.created = created
        self.origin = origin
        self.description = description
        self.tools = tools
        self.notes = notes

    def validate(self):
        if self.name.strip() == "":
            raise ValueError("Nama resep wajib diisi.")
        if self.category not in CATEGORIES:
            raise ValueError("Kategori tidak valid.")
        if self.ingredients.strip() == "" or self.steps.strip() == "":
            raise ValueError("Bahan dan langkah memasak wajib diisi.")
        if self.calories < 0 or self.minutes < 1 or self.servings < 1:
            raise ValueError("Kalori, waktu, atau porsi tidak valid.")
        if self.image_url and not self.image_url.startswith(("http://", "https://")):
            raise ValueError("URL gambar harus diawali http:// atau https://")


# ================= DATABASE =================
class Database:
    # tabelnya dibuat lewat schema.sql di Supabase

    def __init__(self, url):
        self._url = url    # private, cuma dipakai di class ini (encapsulation)

    @contextmanager
    def connect(self):
        conn = psycopg2.connect(self._url, connect_timeout=10, sslmode="require")
        try:
            with conn:    # auto commit, kalau error otomatis rollback
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    yield cur
        finally:
            conn.close()

    def query(self, sql, params=()):
        with self.connect() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def execute(self, sql, params=()):
        # kalau query-nya pakai RETURNING id, id barunya dikembalikan
        with self.connect() as cur:
            cur.execute(sql, params)
            if cur.description:
                return cur.fetchone()["id"]
            return None


# ================= SERVICE =================
class BaseService:
    # inheritance: semua service nurunin class ini biar dapet akses database

    def __init__(self, db):
        self._db = db


class AuthService(BaseService):

    @staticmethod
    def _hash(password, salt=None):
        if salt is None:
            salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200000)
        return salt.hex() + ":" + digest.hex()

    def _verify(self, password, stored):
        salt = bytes.fromhex(stored.split(":")[0])
        return hmac.compare_digest(self._hash(password, salt), stored)

    @staticmethod
    def _check_identity(name, email):
        if not name.strip():
            raise ValueError("Nama lengkap wajib diisi.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
            raise ValueError("Format email tidak valid.")

    def register(self, username, name, email, password, gender, age,
                 weight, height, calorie_target):
        username = username.strip()
        name = name.strip()
        email = email.strip()

        if not re.fullmatch(r"[A-Za-z0-9_.]{3,20}", username):
            raise ValueError("Username 3-20 karakter (huruf, angka, titik, garis bawah).")
        self._check_identity(name, email)
        if len(password) < 6:
            raise ValueError("Password minimal 6 karakter.")

        try:
            user_id = self._db.execute(
                "INSERT INTO users (username,name,email,password,gender,age,weight,height,"
                "calorie_target,joined) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
                (username, name, email, self._hash(password), gender, age, weight,
                 height, calorie_target, date.today().isoformat()))
        except psycopg2.IntegrityError:
            raise ValueError("Username atau email sudah terdaftar.") from None
        return self.get_user(user_id)

    def login(self, username, password):
        rows = self._db.query("SELECT id,password FROM users WHERE lower(username)=lower(%s)",
                              (username.strip(),))
        if len(rows) == 0 or not self._verify(password, rows[0]["password"]):
            raise ValueError("Username atau password salah.")
        return self.get_user(rows[0]["id"])

    def get_user(self, user_id):
        rows = self._db.query(
            "SELECT id,username,name,email,gender,age,weight,height,calorie_target,joined::text AS joined "
            "FROM users WHERE id=%s", (user_id,))
        if len(rows) == 0:
            return None
        r = rows[0]
        return User(r["id"], r["username"], r["name"], r["email"], r["gender"],
                    r["age"], r["weight"], r["height"], r["calorie_target"], r["joined"])

    def update_profile(self, user):
        self._check_identity(user.name, user.email)
        try:
            self._db.execute(
                "UPDATE users SET name=%s,email=%s,gender=%s,age=%s,weight=%s,height=%s,"
                "calorie_target=%s WHERE id=%s",
                (user.name.strip(), user.email.strip(), user.gender, user.age,
                 user.weight, user.height, user.calorie_target, user.id))
        except psycopg2.IntegrityError:
            raise ValueError("Email sudah dipakai akun lain.") from None

    def change_password(self, user_id, old, new):
        rows = self._db.query("SELECT password FROM users WHERE id=%s", (user_id,))
        stored = rows[0]["password"]
        if not self._verify(old, stored):
            raise ValueError("Password lama salah.")
        if len(new) < 6:
            raise ValueError("Password baru minimal 6 karakter.")
        self._db.execute("UPDATE users SET password=%s WHERE id=%s", (self._hash(new), user_id))


class RecipeService(BaseService):
    # kolom yang diisi user waktu nambah / ubah resep
    FIELDS = ("name", "category", "ingredients", "steps", "calories", "minutes",
              "servings", "image_url", "photo")

    @staticmethod
    def _to_recipe(row):
        # kolom BYTEA dibaca sebagai memoryview, jadi diubah ke bytes
        photo = bytes(row["photo"]) if row["photo"] else None
        return Recipe(row["id"], row["name"], row["category"], row["ingredients"],
                      row["steps"], row["calories"], row["minutes"], row["servings"],
                      row["image_url"], photo, row["favorite"],
                      row["cooked"], str(row["created"]), row["origin"], row["description"],
                      row["tools"], row["notes"])

    def list(self, user_id, keyword="", category=None, favorite_only=False):
        sql = "SELECT * FROM recipes WHERE user_id=%s"
        params = [user_id]

        keyword = keyword.strip()
        if keyword:
            sql += " AND (name ILIKE %s OR ingredients ILIKE %s)"
            params.append("%" + keyword + "%")
            params.append("%" + keyword + "%")
        if category:
            sql += " AND category=%s"
            params.append(category)
        if favorite_only:
            sql += " AND favorite"
        sql += " ORDER BY lower(name)"

        result = []
        for row in self._db.query(sql, tuple(params)):
            result.append(self._to_recipe(row))
        return result

    def add(self, user_id, recipe):
        recipe.validate()
        columns = ",".join(self.FIELDS)
        marks = ",".join(["%s"] * (len(self.FIELDS) + 4))
        values = [getattr(recipe, f) for f in self.FIELDS]
        created = recipe.created or date.today().isoformat()
        return self._db.execute(
            "INSERT INTO recipes (user_id," + columns + ",favorite,cooked,created) "
            "VALUES (" + marks + ") RETURNING id",
            (user_id, *values, bool(recipe.favorite), recipe.cooked, created))

    def update(self, user_id, recipe):
        recipe.validate()
        assignments = ",".join(f + "=%s" for f in self.FIELDS)
        values = [getattr(recipe, f) for f in self.FIELDS]
        self._db.execute("UPDATE recipes SET " + assignments + " WHERE id=%s AND user_id=%s",
                         (*values, recipe.id, user_id))

    def delete(self, user_id, recipe_id):
        self._db.execute("DELETE FROM recipes WHERE id=%s AND user_id=%s", (recipe_id, user_id))

    def toggle_favorite(self, user_id, recipe_id):
        self._db.execute("UPDATE recipes SET favorite=NOT favorite WHERE id=%s AND user_id=%s",
                         (recipe_id, user_id))

    def mark_cooked(self, user_id, recipe_id):
        self._db.execute("UPDATE recipes SET cooked=cooked+1 WHERE id=%s AND user_id=%s",
                         (recipe_id, user_id))

    def most_cooked(self, user_id, limit=2):
        recipes = self.list(user_id)
        recipes.sort(key=lambda r: r.cooked, reverse=True)
        return recipes[:limit]

    def stats(self, user_id):
        recipes = self.list(user_id)
        month = date.today().strftime("%Y-%m")
        total = len(recipes)

        new_this_month = 0
        favorites = 0
        total_kcal = 0
        kategori = set()
        for r in recipes:
            if r.created.startswith(month):
                new_this_month += 1
            if r.favorite:
                favorites += 1
            total_kcal += r.calories
            kategori.add(r.category)

        avg = round(total_kcal / total) if total else 0
        return {
            "total": total,
            "new_this_month": new_this_month,
            "categories": len(kategori),
            "favorites": favorites,
            "avg_calories": avg,
        }

    def seed(self, user_id):
        # resep bawaan untuk akun baru, dibaca dari resep.json (kalori cuma perkiraan)
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resep.json")
        with open(path, encoding="utf-8") as file:
            samples = json.load(file)

        columns = ("name", "category", "ingredients", "steps", "calories", "minutes",
                   "servings", "origin", "description", "tools", "notes")
        sql = ("INSERT INTO recipes (user_id," + ",".join(columns) + ") VALUES ("
               + ",".join(["%s"] * (len(columns) + 1)) + ")")
        # semua resep dimasukkan lewat satu koneksi supaya cepat
        with self._db.connect() as cur:
            for s in samples:
                cur.execute(sql, (user_id, *[s[c] for c in columns]))


class CalorieService(BaseService):

    def add(self, user_id, day, meal, food, calories):
        if not food.strip() or calories <= 0:
            raise ValueError("Nama makanan wajib diisi dan kalori harus lebih dari 0.")
        self._db.execute(
            "INSERT INTO calorie_logs (user_id,day,meal,food,calories) VALUES (%s,%s,%s,%s,%s)",
            (user_id, day.isoformat(), meal, food.strip(), int(calories)))

    def entries(self, user_id, day):
        rows = self._db.query(
            "SELECT id,meal,food,calories FROM calorie_logs WHERE user_id=%s AND day=%s ORDER BY id",
            (user_id, day.isoformat()))
        return [dict(r) for r in rows]

    def total(self, user_id, day):
        total = 0
        for e in self.entries(user_id, day):
            total += e["calories"]
        return total

    def history(self, user_id, end, days=7):
        # kalori per hari, dari yang paling lama sampai hari "end"
        hasil = []
        for i in range(days - 1, -1, -1):
            d = end - timedelta(days=i)
            hasil.append((d, self.total(user_id, d)))
        return hasil

    def delete(self, user_id, entry_id):
        self._db.execute("DELETE FROM calorie_logs WHERE id=%s AND user_id=%s", (entry_id, user_id))


# ================= EXPORT LAPORAN =================
class Exporter(ABC):
    # abstraction: semua format laporan wajib punya method export()

    label = ""
    extension = ""
    mime = ""

    @abstractmethod
    def export(self, recipes):
        pass

    def filename(self):
        return "resep_cookpedia_" + str(date.today()) + "." + self.extension


class CSVExporter(Exporter):
    label = "Unduh CSV (Excel)"
    extension = "csv"
    mime = "text/csv"
    COLUMNS = {"name": "Nama", "category": "Kategori", "calories": "Kalori",
               "minutes": "Waktu (menit)", "servings": "Porsi", "favorite": "Favorit",
               "cooked": "Dimasak", "ingredients": "Bahan", "steps": "Langkah"}

    @staticmethod
    def _safe(value):
        # biar teks tidak dianggap rumus waktu dibuka di Excel
        if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
            return "'" + value
        return value

    def export(self, recipes):    # polymorphism
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(self.COLUMNS.values())
        for recipe in recipes:
            row = []
            for column in self.COLUMNS:
                if column == "favorite":
                    value = "Ya" if recipe.favorite else "Tidak"
                else:
                    value = getattr(recipe, column)
                row.append(self._safe(value))
            writer.writerow(row)
        return buffer.getvalue().encode("utf-8-sig")


class TextExporter(Exporter):
    label = "Unduh TXT"
    extension = "txt"
    mime = "text/plain"

    def export(self, recipes):    # polymorphism
        lines = ["LAPORAN RESEP COOKPEDIA",
                 "Dibuat: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
                 "Jumlah resep: " + str(len(recipes))]
        nomor = 1
        for r in recipes:
            lines.append("")
            lines.append("=" * 50)
            lines.append(str(nomor) + ". " + r.name.upper())
            lines.append("Kategori: " + r.category + " | " + str(r.calories) + " kkal/sajian | "
                         + str(r.minutes) + " menit | " + str(r.servings) + " porsi")
            lines.append("")
            lines.append("Bahan:")
            for x in r.ingredients.splitlines():
                if x.strip():
                    lines.append("  - " + x)
            lines.append("")
            lines.append("Langkah:")
            i = 1
            for x in r.steps.splitlines():
                if x.strip():
                    lines.append("  " + str(i) + ". " + x)
                    i += 1
            nomor += 1
        return "\n".join(lines).encode("utf-8")


class JSONExporter(Exporter):
    label = "Unduh JSON"
    extension = "json"
    mime = "application/json"

    def export(self, recipes):    # polymorphism
        data = []
        for r in recipes:
            item = {}
            for column in CSVExporter.COLUMNS:
                item[column] = getattr(r, column)
            data.append(item)
        return json.dumps(data, ensure_ascii=False, indent=2).encode()


class PDFExporter(Exporter):
    label = "Unduh PDF"
    extension = "pdf"
    mime = "application/pdf"

    def export(self, recipes):    # polymorphism
        styles = getSampleStyleSheet()
        styles["Title"].textColor = colors.HexColor("#18382F")
        styles["Heading2"].textColor = colors.HexColor("#D9502E")
        body = styles["BodyText"]

        # escape dulu supaya simbol < dan & tidak bikin error
        def text(value, style=body):
            return Paragraph(escape(value), style)

        story = [text("Laporan Resep CookPedia", styles["Title"]),
                 text("Dibuat: " + datetime.now().strftime("%d-%m-%Y %H:%M")
                      + " | Jumlah resep: " + str(len(recipes)))]

        nomor = 1
        for r in recipes:
            story.append(Spacer(1, 14))
            story.append(text(str(nomor) + ". " + r.name, styles["Heading2"]))
            story.append(text("Kategori: " + r.category + " | " + str(r.calories)
                              + " kkal/sajian | " + str(r.minutes) + " menit | "
                              + str(r.servings) + " porsi"))
            story.append(text("Bahan", styles["Heading4"]))
            for x in r.ingredients.splitlines():
                if x.strip():
                    story.append(text("- " + x))
            story.append(text("Langkah", styles["Heading4"]))
            i = 1
            for x in r.steps.splitlines():
                if x.strip():
                    story.append(text(str(i) + ". " + x))
                    i += 1
            nomor += 1

        buffer = io.BytesIO()
        SimpleDocTemplate(buffer, pagesize=A4, title="Laporan Resep CookPedia").build(story)
        return buffer.getvalue()


# ================= CLASS UTAMA =================
class CookPedia:
    # composition: satu class yang isinya gabungan semua service

    def __init__(self, db_url=None):
        db_url = db_url or os.environ.get("DATABASE_URL")
        if not db_url:
            raise RuntimeError("DATABASE_URL belum diisi.")
        db = Database(db_url)
        self.auth = AuthService(db)
        self.recipes = RecipeService(db)
        self.calories = CalorieService(db)
        self.exporters = [PDFExporter(), CSVExporter(), TextExporter(), JSONExporter()]

    def register(self, **data):
        user = self.auth.register(**data)
        self.recipes.seed(user.id)
        return user

    def cook(self, user_id, recipe, meal):
        # tandai resep sudah dimasak, sekalian catat kalorinya hari ini
        self.recipes.mark_cooked(user_id, recipe.id)
        if recipe.calories > 0:
            self.calories.add(user_id, date.today(), meal, recipe.name, recipe.calories)