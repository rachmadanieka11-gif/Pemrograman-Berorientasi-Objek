# frontend.py - tampilan CookPedia pakai Streamlit
# cara jalanin: streamlit run frontend.py

import base64
import html
from abc import ABC, abstractmethod
from datetime import date

import streamlit as st
from streamlit import config as st_config

from backend import CATEGORIES, GENDERS, MEAL_TIMES, CookPedia, Recipe

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
# ikon tiap kategori (nama ikon dari Material Symbols)
IKON = {"Makanan Utama": "restaurant", "Sarapan": "bakery_dining", "Makanan Sehat": "eco",
        "Dessert": "cake", "Camilan": "cookie", "Minuman": "local_cafe"}
# warna latar kartu tiap kategori: (muda, tua)
WARNA = {"Makanan Utama": ("#FFE8DC", "#C2481F"), "Sarapan": ("#FFF1CC", "#9A6700"),
         "Makanan Sehat": ("#DDF3E4", "#1B7043"), "Dessert": ("#FBE2EC", "#A83262"),
         "Camilan": ("#EFE6FA", "#6B3FA0"), "Minuman": ("#DCEEFA", "#1D6391")}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&display=block');

.stApp { background:#F6F7F4; color:#17211C; }
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp h1, .stApp h2,
.stApp h3, .stApp button p { font-family:'Plus Jakarta Sans',sans-serif !important; }
.ms { font-family:'Material Symbols Rounded' !important; font-weight:400; font-style:normal;
      font-size:1.25em; line-height:1; display:inline-block; vertical-align:middle;
      white-space:nowrap; -webkit-font-smoothing:antialiased; }

/* sembunyikan elemen bawaan streamlit */
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], .stAppDeployButton,
[data-testid="stMainMenu"], [data-testid="stDecoration"], [data-testid="stStatusWidget"],
[data-testid="InputInstructions"], [data-testid="stHeaderActionElements"],
#MainMenu, footer { display:none !important; }

.block-container { padding-top:2.2rem; padding-bottom:4rem; max-width:1180px; }
.stMain label p, .stMain [data-testid="stMarkdownContainer"] p { color:#17211C; }
.stMain input, .stMain textarea { color:#17211C !important; -webkit-text-fill-color:#17211C; }
.stMain input::placeholder, .stMain textarea::placeholder {
    color:#8B958F !important; -webkit-text-fill-color:#8B958F; }
.stMain div[data-baseweb="input"], .stMain div[data-baseweb="textarea"],
.stMain div[data-baseweb="select"] > div {
    background:#FFFFFF; border-color:#E1E6E0; border-radius:12px; }
h1,h2,h3 { color:#17211C !important; letter-spacing:-.02em; }

/* sidebar */
section[data-testid="stSidebar"] { background:#FFFFFF; border-right:1px solid #E8ECE6; }
section[data-testid="stSidebar"] .stElementContainer:has(.stButton),
section[data-testid="stSidebar"] .stButton { width:100% !important; }
section[data-testid="stSidebar"] .stButton button {
    width:100%; justify-content:flex-start; background:transparent; border:0;
    border-radius:12px; min-height:44px; padding-left:14px; color:#526058; }
section[data-testid="stSidebar"] .stButton button > div { justify-content:flex-start; }
section[data-testid="stSidebar"] .stButton button:hover { background:#F0F4EF; color:#14532D; }
section[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background:#14532D; box-shadow:0 8px 18px rgba(20,83,45,.22); }
section[data-testid="stSidebar"] .stButton button[kind="primary"] * { color:#FFFFFF; }
.menu-label { font-size:.68rem; font-weight:700; letter-spacing:1.5px; color:#9AA39D;
              margin:1rem 0 .2rem 6px; }
.brand { display:flex; align-items:center; gap:12px; font-weight:800; font-size:1.35rem;
         letter-spacing:-.02em; color:#17211C; margin-bottom:.8rem; }
.logo { background:linear-gradient(135deg,#F2774A,#D9482A); color:#fff; border-radius:13px;
        width:42px; height:42px; display:flex; align-items:center; justify-content:center; }
.account { display:flex; gap:12px; align-items:center; background:#F4F7F2; border-radius:14px;
           padding:12px; margin-top:1.2rem; }
.avatar { width:38px; height:38px; border-radius:50%; background:#14532D; color:#fff;
          display:flex; align-items:center; justify-content:center; font-weight:700; }
.account small { display:block; color:#7C877F; }

/* tombol */
.stMain .stButton button, .stMain .stDownloadButton button, .stMain .stFormSubmitButton button {
    border-radius:12px; border:1px solid #E1E6E0; background:#FFFFFF; color:#17211C;
    font-weight:600; transition:all .18s ease; }
.stMain .stButton button:hover, .stMain .stDownloadButton button:hover {
    border-color:#14532D; color:#14532D; transform:translateY(-1px); }
.stMain button[kind="primary"], .stMain button[kind="primaryFormSubmit"] {
    background:#E4572E !important; border-color:#E4572E !important; color:#fff !important;
    box-shadow:0 8px 18px rgba(228,87,46,.25); }
.stMain button[kind="primary"] *, .stMain button[kind="primaryFormSubmit"] * {
    color:#fff !important; }

[class*="st-key-card_"] .stElementContainer:has(.stButton),
[class*="st-key-card_"] .stButton, [class*="st-key-card_"] .stButton button { width:100% !important; }

/* pilihan kategori jadi bentuk pil */
.stMain div[role="radiogroup"] { gap:8px; }
.stMain div[role="radiogroup"] label { background:#FFFFFF; border:1px solid #E1E6E0;
    border-radius:999px; padding:8px 18px; margin:0; cursor:pointer; }
.stMain div[role="radiogroup"] label > div:first-child { display:none; }
.stMain div[role="radiogroup"] label:has(input:checked) { background:#14532D; border-color:#14532D; }
.stMain div[role="radiogroup"] label:has(input:checked) p { color:#FFFFFF; font-weight:600; }

/* judul halaman */
.eyebrow { color:#E4572E; font-size:.72rem; font-weight:700; letter-spacing:1.8px;
           text-transform:uppercase; }
.page-head { display:flex; align-items:center; gap:18px; margin-bottom:18px; }
.page-logo { width:62px; height:62px; flex:none; border-radius:18px; background:#E6F0E8;
             color:#14532D; display:flex; align-items:center; justify-content:center;
             font-size:1.6rem; }
.page-title { font-weight:800; font-size:2.1rem; line-height:1.2; letter-spacing:-.03em; }
.sub { color:#6C776F; }

/* dashboard */
.hero { background:linear-gradient(120deg,#0F3D24,#1D6B41); border-radius:26px;
        padding:38px 40px; position:relative; overflow:hidden; margin-bottom:20px; }
.hero div { color:#FFFFFF; position:relative; }
.hero .date { color:#A9DDBB; font-size:.8rem; font-weight:600; }
.hero .big { font-weight:800; font-size:2.5rem; line-height:1.15; letter-spacing:-.03em;
             margin:8px 0; }
.hero .desc { color:#D3E8DA; max-width:520px; }
.hero .deco { position:absolute; right:30px; bottom:-35px; font-size:12rem;
              color:rgba(255,255,255,.09); }
.stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px;
         margin-bottom:28px; }
.stat { background:#FFFFFF; border:1px solid #E8ECE6; border-radius:20px; padding:20px;
        color:#6C776F; font-size:.86rem; }
.stat .bubble { width:44px; height:44px; border-radius:13px; display:flex;
                align-items:center; justify-content:center; margin-bottom:14px; }
.stat b { display:block; font-size:2rem; font-weight:800; color:#17211C; line-height:1.3; }
.stat small { color:#9AA39D; }

/* kartu resep */
[class*="st-key-card_"] { background:#FFFFFF; border:1px solid #E8ECE6; border-radius:22px;
    padding:12px; transition:all .2s ease; }
[class*="st-key-card_"]:hover { transform:translateY(-3px);
    box-shadow:0 18px 34px rgba(23,33,28,.09); }
.thumb { height:170px; border-radius:15px; display:flex; align-items:center;
         justify-content:center; overflow:hidden; position:relative; }
.thumb > .ms { font-size:4.2rem; }
.thumb img { width:100%; height:100%; object-fit:cover; }
.badge { position:absolute; left:10px; top:10px; background:rgba(255,255,255,.93);
         border-radius:999px; padding:4px 11px; font-size:.68rem; font-weight:700; }
.title { font-weight:700; font-size:1.08rem; line-height:1.35; min-height:2.9rem;
         margin:12px 4px 6px; }
.meta { display:flex; flex-wrap:wrap; gap:12px; color:#7C877F; font-size:.76rem; margin:0 4px; }
.meta span.item { display:inline-flex; align-items:center; gap:4px; }
.stMain [data-testid="stExpander"] details { border-color:#E8ECE6; border-radius:12px;
    background:#FFFFFF; }

/* form, metrik, tabel */
.stMain div[data-testid="stForm"] { background:#FFFFFF; border:1px solid #E8ECE6;
    border-radius:22px; padding:26px; }
.stMain [data-testid="stMetric"] { background:#FFFFFF; border:1px solid #E8ECE6;
    border-radius:18px; padding:18px 20px; }
.pill { display:flex; align-items:center; justify-content:center; gap:8px; background:#FFF0E9;
        color:#C2481F; border-radius:999px; padding:9px 14px; font-weight:700; font-size:.85rem; }
@media (max-width:640px) { .hero { padding:26px 22px; } .hero .big { font-size:1.8rem; } }

/* ===== warna kotak input (kolom pencarian tidak diubah) ===== */
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div,
.stMain [data-testid="stTextArea"] > label + div,
.stMain [data-testid="stNumberInputContainer"],
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
.stMain [data-testid="stSelectbox"] [role="group"],
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
.stMain [data-testid="stMultiSelect"] [role="group"],
.stMain [data-testid="stDateInput"] div[data-baseweb="input"],
.stMain [data-testid="stDateInput"] [role="group"] {
    background:#EDF4EE !important; border:1.5px solid #A8C3B0 !important;
    border-radius:12px !important; transition:all .18s ease }

/* lapisan dalam dibuat transparan supaya tidak ada bagian yang masih putih */
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div div,
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div input,
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div textarea,
.stMain [data-testid="stTextArea"] > label + div div,
.stMain [data-testid="stTextArea"] > label + div input,
.stMain [data-testid="stTextArea"] > label + div textarea,
.stMain [data-testid="stNumberInputContainer"] div,
.stMain [data-testid="stNumberInputContainer"] input,
.stMain [data-testid="stNumberInputContainer"] textarea,
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div div,
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div input,
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div textarea,
.stMain [data-testid="stSelectbox"] [role="group"] div,
.stMain [data-testid="stSelectbox"] [role="group"] input,
.stMain [data-testid="stSelectbox"] [role="group"] textarea,
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div div,
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div input,
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div textarea,
.stMain [data-testid="stMultiSelect"] [role="group"] div,
.stMain [data-testid="stMultiSelect"] [role="group"] input,
.stMain [data-testid="stMultiSelect"] [role="group"] textarea,
.stMain [data-testid="stDateInput"] div[data-baseweb="input"] div,
.stMain [data-testid="stDateInput"] div[data-baseweb="input"] input,
.stMain [data-testid="stDateInput"] div[data-baseweb="input"] textarea,
.stMain [data-testid="stDateInput"] [role="group"] div,
.stMain [data-testid="stDateInput"] [role="group"] input,
.stMain [data-testid="stDateInput"] [role="group"] textarea {
    background-color:transparent !important; }

/* saat mouse diarahkan */
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div:hover,
.stMain [data-testid="stTextArea"] > label + div:hover,
.stMain [data-testid="stNumberInputContainer"]:hover,
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover,
.stMain [data-testid="stSelectbox"] [role="group"]:hover,
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div:hover,
.stMain [data-testid="stMultiSelect"] [role="group"]:hover,
.stMain [data-testid="stDateInput"] div[data-baseweb="input"]:hover,
.stMain [data-testid="stDateInput"] [role="group"]:hover {
    border-color:#5E8F6E !important }

/* saat sedang diisi */
.stMain [data-testid="stTextInput"]:not(.st-key-search *) > label + div:focus-within,
.stMain [data-testid="stTextArea"] > label + div:focus-within,
.stMain [data-testid="stNumberInputContainer"]:focus-within,
.stMain [data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within,
.stMain [data-testid="stSelectbox"] [role="group"]:focus-within,
.stMain [data-testid="stMultiSelect"] div[data-baseweb="select"] > div:focus-within,
.stMain [data-testid="stMultiSelect"] [role="group"]:focus-within,
.stMain [data-testid="stDateInput"] div[data-baseweb="input"]:focus-within,
.stMain [data-testid="stDateInput"] [role="group"]:focus-within {
    background:#FFFFFF !important; border-color:#14532D !important;
    box-shadow:0 0 0 3px rgba(20,83,45,.15) }

/* kotak angka */
.stMain [data-testid="stNumberInputContainer"] { overflow:hidden; }
.stMain [data-testid="stNumberInputContainer"] div[data-baseweb="input"] { border:0 !important; }
.stMain [data-testid="stNumberInputContainer"] button {
    background:#DCEADF !important; color:#14532D !important; }
.stMain [data-testid="stNumberInputContainer"] button:hover {
    background:#14532D !important; color:#FFFFFF !important; }

/* teks contoh (placeholder), kecuali pencarian */
.stMain [data-testid="stTextInput"]:not(.st-key-search *) input::placeholder,
.stMain textarea::placeholder {
    color:#66756B !important; -webkit-text-fill-color:#66756B !important; }

/* area upload foto */
.stMain [data-testid="stFileUploaderDropzone"] {
    background:#EDF4EE !important; border:1.5px dashed #5E8F6E !important;
    border-radius:12px !important; }
</style>
"""


def ikon(nama):
    return '<span class="ms">' + nama + '</span>'


THEME = {"theme.base": "light", "theme.primaryColor": "#E4572E",
         "theme.backgroundColor": "#F6F7F4", "theme.secondaryBackgroundColor": "#FFFFFF",
         "theme.textColor": "#17211C"}

AUTH_CSS = """
<style>
.block-container { max-width:1120px; padding-top:2.5rem; }
.welcome { background:linear-gradient(155deg,#0F3D24,#1D6B41); border-radius:28px;
           padding:42px 36px; min-height:640px; }
.stMain .welcome div { color:#FFFFFF; }
.welcome .brand { margin-bottom:3.5rem; }
.welcome .headline { font-weight:800; font-size:2.3rem; line-height:1.18;
                     letter-spacing:-.03em; margin-bottom:1rem; }
.stMain .welcome .lead { color:#CDE5D5; margin-bottom:2rem; }
.feature { display:flex; gap:14px; align-items:center; padding:13px 15px; margin-bottom:10px;
           background:rgba(255,255,255,.09); border-radius:16px; }
.feature .ms { background:rgba(255,255,255,.14); border-radius:11px; width:40px; height:40px;
               display:flex; align-items:center; justify-content:center; }
.stTabs [data-baseweb="tab"] p, .stTabs button[role="tab"] p { font-size:1rem; font-weight:700; }
.stMain div[data-testid="stForm"] { box-shadow:0 20px 45px rgba(23,33,28,.07); }
.section { display:flex; align-items:center; gap:9px; font-weight:700; font-size:1.08rem;
           color:#14532D; }
div[data-testid="stFormSubmitButton"] button { width:100%; min-height:48px; }
div[data-testid="stFormSubmitButton"], .stElementContainer:has(div[data-testid="stFormSubmitButton"])
    { width:100% !important; }
@media (max-width:640px) { .welcome { min-height:0; padding:28px 22px; } .feature { display:none; } }
</style>
"""

BRAND = '<div class="brand"><span class="logo">' '<span class="ms">skillet</span></span>CookPedia</div>'

WELCOME = (
    '<div class="welcome">' + BRAND +
    '<div class="headline">Masak lebih seru,<br>hidup lebih sehat.</div>'
    '<div class="lead">Buat akun gratis dan mulai susun dapur digital Anda.</div>'
    '<div class="feature"><span class="ms">menu_book</span>Simpan dan jelajahi resep favorit</div>'
    '<div class="feature"><span class="ms">local_fire_department</span>Pantau kalori harian Anda</div>'
    '<div class="feature"><span class="ms">description</span>Unduh laporan resep kapan saja</div></div>'
)


def force_light_theme():
    # paksa tema terang, soalnya kalau komputer mode gelap tulisannya jadi gak kebaca
    changed = False
    for key, value in THEME.items():
        if st_config.get_option(key) != value:
            st_config.set_option(key, value)
            changed = True
    if changed:
        st.rerun()


@st.cache_resource
def get_app():
    # alamat database dibaca dari secrets, jangan ditulis di kode
    return CookPedia(st.secrets["DATABASE_URL"])


def esc(text):
    return html.escape(str(text))


def detect_mime(photo):
    if photo.startswith(b"\x89PNG"):
        return "image/png"
    return "image/jpeg"


# ================= HALAMAN =================
class BasePage(ABC):
    # abstraction: kerangka semua halaman, tiap halaman wajib punya render()

    title = ""
    icon = ""
    eyebrow = ""
    subtitle = ""
    logo = ""             # kalau diisi, logo muncul dan bar pencarian disembunyikan
    show_actions = True   # kkal hari ini + tombol tambah resep di bar atas

    def __init__(self, app, user=None):
        self.app = app
        self.user = user

    @abstractmethod
    def render(self):
        pass

    @staticmethod
    def goto(page, **state):
        st.session_state.page = page
        st.session_state.update(state)

    @staticmethod
    def flash(message):
        st.session_state.flash = message

    def header(self):
        subtitle = ""
        if self.subtitle:
            subtitle = '<div class="sub">' + esc(self.subtitle) + '</div>'

        if self.logo:
            st.markdown(
                '<div class="page-head"><div class="page-logo">' + ikon(self.logo) + '</div><div>'
                '<div class="eyebrow">' + esc(self.eyebrow) + '</div>'
                '<div class="page-title">' + esc(self.title) + '</div>' + subtitle
                + '</div></div>',
                unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="eyebrow">' + esc(self.eyebrow) + '</div>'
                '<div class="page-title">' + esc(self.title) + '</div>' + subtitle,
                unsafe_allow_html=True)


class RecipePage(BasePage):
    # inheritance: induk dari halaman-halaman yang nampilin kartu resep

    def recipe_grid(self, recipes, prefix, columns=2):
        for start in range(0, len(recipes), columns):
            cols = st.columns(columns)
            baris = recipes[start:start + columns]
            for i in range(len(baris)):
                with cols[i]:
                    self.recipe_card(baris[i], prefix)

    def recipe_card(self, r, prefix):
        with st.container(key=f"card_{prefix}_{r.id}"):
            self.card_content(r, prefix)

    def card_content(self, r, prefix):
        muda, tua = WARNA.get(r.category, ("#E6F0E8", "#14532D"))
        if r.photo:
            data = base64.b64encode(r.photo).decode()
            picture = '<img src="data:' + detect_mime(r.photo) + ';base64,' + data + '">'
        elif r.image_url:
            picture = '<img src="' + esc(r.image_url) + '">'
        else:
            picture = ikon(IKON.get(r.category, "restaurant"))

        info = (("local_fire_department", str(r.calories) + " kkal"),
                ("schedule", str(r.minutes) + " menit"),
                ("skillet", str(r.cooked) + "x dimasak"))
        meta = ""
        for nama, teks in info:
            meta += '<span class="item">' + ikon(nama) + teks + '</span>'

        st.markdown(
            '<div class="thumb" style="background:' + muda + ';color:' + tua + '">' + picture
            + '<div class="badge" style="color:' + tua + '">' + esc(r.category) + '</div></div>'
            '<div class="title">' + esc(r.name) + '</div>'
            '<div class="meta">' + meta + '</div>',
            unsafe_allow_html=True)

        with st.expander("Lihat resep"):
            st.caption("Untuk " + str(r.servings) + " porsi. Kalori dihitung per sajian.")
            if r.origin:
                st.caption("Asal: " + r.origin)
            if r.description:
                st.write(r.description)

            st.markdown("**Bahan**")
            bahan = []
            for x in r.ingredients.splitlines():
                if x.strip():
                    bahan.append("• " + x)
            st.text("\n".join(bahan))

            st.markdown("**Langkah**")
            langkah = []
            nomor = 1
            for x in r.steps.splitlines():
                if x.strip():
                    langkah.append(str(nomor) + ". " + x)
                    nomor += 1
            st.text("\n".join(langkah))

            if r.tools:
                st.markdown("**Alat**")
                st.write(r.tools)
            if r.notes:
                st.info(r.notes)

            meal = st.selectbox("Dimakan saat", MEAL_TIMES, key=f"{prefix}_meal_{r.id}")
            if st.button("Saya masak ini (catat kalori)", key=f"{prefix}_cook_{r.id}"):
                self.app.cook(self.user.id, r, meal)
                self.flash(r.name + " tercatat di kalori tracker.")
                st.rerun()

        if r.favorite:
            label, symbol = "Hapus favorit", ":material/heart_minus:"
        else:
            label, symbol = "Favoritkan", ":material/favorite:"
        st.button(label, icon=symbol, key=f"{prefix}_fav_{r.id}",
                  on_click=self.app.recipes.toggle_favorite, args=(self.user.id, r.id))


class DashboardPage(RecipePage):
    title = "Dashboard"
    icon = "dashboard"

    def render(self):
        today = date.today()
        tanggal = (HARI[today.weekday()] + ", " + str(today.day) + " "
                   + BULAN[today.month - 1] + " " + str(today.year))
        st.markdown(
            '<div class="hero"><div class="date">' + tanggal + '</div>'
            '<div class="big">Halo, ' + esc(self.user.name.split()[0]) + '.<br>'
            'Mau masak apa hari ini?</div>'
            '<div class="desc">Kelola resep, pantau nutrisi, dan susun menu harian '
            'dari satu tempat.</div><span class="ms deco">skillet</span></div>',
            unsafe_allow_html=True)

        s = self.app.recipes.stats(self.user.id)
        cards = [("menu_book", "Makanan Sehat", "Total resep", s["total"],
                  "+" + str(s["new_this_month"]) + " bulan ini"),
                 ("category", "Minuman", "Kategori", s["categories"], "terkelola"),
                 ("favorite", "Dessert", "Resep favorit", s["favorites"], "koleksi pribadi"),
                 ("local_fire_department", "Makanan Utama", "Rata-rata kalori",
                  s["avg_calories"], "kkal / sajian")]
        stats_html = '<div class="stats">'
        for nama, warna, label, value, note in cards:
            muda, tua = WARNA[warna]
            stats_html += ('<div class="stat"><div class="bubble" style="background:' + muda
                           + ';color:' + tua + '">' + ikon(nama) + '</div>' + label
                           + '<b>' + str(value) + '</b><small>' + note + '</small></div>')
        stats_html += '</div>'
        st.markdown(stats_html, unsafe_allow_html=True)

        title, link = st.columns([5, 1], vertical_alignment="bottom")
        title.markdown('<div class="eyebrow">Paling sering</div>', unsafe_allow_html=True)
        title.subheader("Sering dimasak")
        link.button("Lihat semua", on_click=self.goto, args=(ExplorePage.title,),
                    kwargs={"search": ""})

        recipes = self.app.recipes.most_cooked(self.user.id)
        if recipes:
            self.recipe_grid(recipes, "dash")
        else:
            st.info("Belum ada resep. Tambahkan lewat tombol Tambah resep.")


class ExplorePage(RecipePage):
    title = "Explore Resep"
    icon = "menu_book"
    eyebrow = "Jelajahi"
    subtitle = "Pilih kategori sesuai selera Anda."
    show_actions = False

    def render(self):
        self.header()
        category = st.radio("Kategori", ["Semua"] + CATEGORIES, horizontal=True)
        keyword = st.session_state.get("search", "")

        if category == "Semua":
            recipes = self.app.recipes.list(self.user.id, keyword, None)
        else:
            recipes = self.app.recipes.list(self.user.id, keyword, category)

        info = str(len(recipes)) + " resep ditemukan"
        if keyword:
            info += " untuk pencarian: " + keyword
        st.caption(info)

        if recipes:
            self.recipe_grid(recipes, "explore", 3)
        else:
            st.info("Tidak ada resep yang cocok. Coba kata kunci atau kategori lain.")


class ManagePage(BasePage):
    title = "Manage Resep"
    icon = "tune"
    logo = "edit_note"
    eyebrow = "Dapur saya"
    subtitle = "Tambah, ubah, atau hapus resep."

    def render(self):
        self.header()
        mode = st.radio("Aksi", ["Tambah resep", "Ubah resep"], horizontal=True,
                        key="manage_mode")

        if mode == "Tambah resep":
            version = st.session_state.get("form_version", 0)
            self.recipe_form(None, f"add{version}")
            return

        # mode ubah resep
        recipes = {}
        for r in self.app.recipes.list(self.user.id):
            recipes[r.id] = r
        if not recipes:
            st.info("Belum ada resep untuk diubah.")
            return

        recipe_id = st.selectbox("Pilih resep", list(recipes),
                                 format_func=lambda i: recipes[i].name)
        self.recipe_form(recipes[recipe_id], f"edit{recipe_id}")

        with st.expander("Hapus resep ini"):
            sure = st.checkbox("Saya yakin ingin menghapusnya", key=f"sure{recipe_id}")
            if st.button("Hapus permanen", disabled=not sure, key=f"del{recipe_id}"):
                self.app.recipes.delete(self.user.id, recipe_id)
                self.flash("Resep dihapus.")
                st.rerun()

    def recipe_form(self, old, key):
        # old = resep yang mau diedit, None kalau lagi nambah resep baru
        with st.form(f"form_{key}"):
            name = st.text_input("Nama resep", old.name if old else "", key=f"{key}_name")
            category = st.selectbox("Kategori", CATEGORIES,
                                    CATEGORIES.index(old.category) if old else 0,
                                    key=f"{key}_cat")
            a, b, c = st.columns(3)
            calories = a.number_input("Kalori per sajian", 0, 5000,
                                      old.calories if old else 300, key=f"{key}_kcal")
            minutes = b.number_input("Waktu (menit)", 1, 1440,
                                     old.minutes if old else 30, key=f"{key}_min")
            servings = c.number_input("Porsi", 1, 100,
                                      old.servings if old else 2, key=f"{key}_serv")
            ingredients = st.text_area("Bahan (satu per baris)",
                                       old.ingredients if old else "", key=f"{key}_ing")
            steps = st.text_area("Langkah memasak (satu per baris)",
                                 old.steps if old else "", key=f"{key}_steps")
            upload = st.file_uploader("Foto resep (opsional, maks. 2 MB)",
                                      type=["jpg", "jpeg", "png"], key=f"{key}_photo")
            url = st.text_input("atau URL gambar", old.image_url if old else "",
                                key=f"{key}_url")
            remove = False
            if old and old.photo:
                remove = st.checkbox("Hapus foto yang tersimpan", key=f"{key}_rm")
            if old:
                tombol = "Simpan perubahan"
            else:
                tombol = "Tambah resep"
            submitted = st.form_submit_button(tombol, type="primary")

        if not submitted:
            return

        if upload and upload.size > 2 * 1024 * 1024:
            st.error("Ukuran foto maksimal 2 MB.")
            return

        # tentukan foto yang disimpan
        if upload:
            photo = upload.getvalue()
        elif remove or not old:
            photo = None
        else:
            photo = old.photo

        recipe_id = old.id if old else None
        recipe = Recipe(recipe_id, name.strip(), category, ingredients.strip(),
                        steps.strip(), int(calories), int(minutes), int(servings),
                        url.strip(), photo)
        try:
            if old:
                self.app.recipes.update(self.user.id, recipe)
                self.flash("Perubahan disimpan.")
            else:
                self.app.recipes.add(self.user.id, recipe)
                # key form diganti biar isinya kosong lagi
                st.session_state.form_version = st.session_state.get("form_version", 0) + 1
                self.flash("Resep baru ditambahkan.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))


class ReportPage(BasePage):
    title = "Laporan"
    icon = "download"
    logo = "bar_chart"
    eyebrow = "Laporan"
    subtitle = "Unduh resep Anda sebagai file."

    def render(self):
        self.header()
        recipes = self.app.recipes.list(self.user.id)
        if not recipes:
            st.info("Belum ada resep untuk diekspor.")
            return

        names = {}
        for r in recipes:
            names[r.id] = r.name
        chosen = st.multiselect("Pilih resep (kosongkan untuk semua)",
                                [r.id for r in recipes], format_func=names.get)

        selected = []
        for r in recipes:
            if not chosen or r.id in chosen:
                selected.append(r)

        table = []
        for r in selected:
            table.append({"Nama": r.name, "Kategori": r.category, "Kalori": r.calories,
                          "Menit": r.minutes, "Porsi": r.servings, "Dimasak": r.cooked,
                          "Favorit": "Ya" if r.favorite else "Tidak"})
        st.dataframe(table, hide_index=True)

        # polymorphism: cara manggilnya sama, hasilnya beda tergantung class exporter-nya
        cols = st.columns(len(self.app.exporters))
        for i in range(len(self.app.exporters)):
            exporter = self.app.exporters[i]
            cols[i].download_button(exporter.label, exporter.export(selected),
                                    exporter.filename(), exporter.mime)


class FavoritePage(RecipePage):
    title = "Resep Favorit"
    icon = "favorite"
    logo = "favorite"
    eyebrow = "Koleksi pribadi"

    def render(self):
        self.header()
        recipes = self.app.recipes.list(self.user.id, favorite_only=True)
        if recipes:
            self.recipe_grid(recipes, "favorite", 3)
        else:
            st.info("Belum ada favorit. Tekan tombol Favoritkan pada resep yang Anda suka.")


class CaloriePage(BasePage):
    title = "Kalori Tracker"
    icon = "local_fire_department"
    logo = "local_fire_department"
    eyebrow = "Nutrisi harian"

    def render(self):
        self.header()
        day = st.date_input("Tanggal", date.today(), max_value=date.today(),
                            format="DD/MM/YYYY")
        total = self.app.calories.total(self.user.id, day)
        target = self.user.calorie_target

        a, b, c = st.columns(3)
        a.metric("Dikonsumsi", f"{total} kkal")
        b.metric("Target", f"{target} kkal")
        if total <= target:
            c.metric("Sisa", f"{abs(target - total)} kkal")
        else:
            c.metric("Kelebihan", f"{abs(target - total)} kkal")
        st.progress(min(total / target, 1.0))

        st.subheader("Catat makanan")
        recipes = {}
        for r in self.app.recipes.list(self.user.id):
            recipes[r.name] = r.calories
        source = st.selectbox("Sumber", ["Input manual"] + list(recipes))
        manual = source == "Input manual"

        with st.form(f"log_{source}", clear_on_submit=True):
            meal = st.selectbox("Waktu makan", MEAL_TIMES)
            food = st.text_input("Nama makanan", "" if manual else source)
            calories = st.number_input("Kalori (kkal)", 0, 5000,
                                       0 if manual else recipes[source])
            if st.form_submit_button("Tambah catatan", type="primary"):
                try:
                    self.app.calories.add(self.user.id, day, meal, food, calories)
                    self.flash("Catatan kalori ditambahkan.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

        st.subheader("Catatan hari terpilih")
        entries = self.app.calories.entries(self.user.id, day)
        if not entries:
            st.caption("Belum ada catatan.")
        for e in entries:
            meal_col, food_col, kcal_col, delete_col = st.columns([2, 4, 2, 1])
            meal_col.text(e["meal"])
            food_col.text(e["food"])
            kcal_col.text(f"{e['calories']} kkal")
            delete_col.button("Hapus", key=f"log_del_{e['id']}",
                              on_click=self.app.calories.delete, args=(self.user.id, e["id"]))

        st.subheader("7 hari terakhir")
        history = self.app.calories.history(self.user.id, day)
        tanggal = []
        kalori = []
        for d, v in history:
            tanggal.append(d.isoformat())
            kalori.append(v)
        st.bar_chart({"Tanggal": tanggal, "Kalori": kalori},
                     x="Tanggal", y="Kalori", color="#D9502E")


class ProfilePage(BasePage):
    title = "My Profile"
    icon = "person"
    logo = "person"
    eyebrow = "Akun"

    def render(self):
        u = self.user
        self.subtitle = f"@{u.username} · bergabung {date.fromisoformat(u.joined):%d/%m/%Y}"
        self.header()

        a, b = st.columns(2)
        a.metric("BMI", u.bmi)
        b.metric("Target kalori", f"{u.calorie_target} kkal")

        with st.form("profile"):
            name = st.text_input("Nama lengkap", u.name)
            email = st.text_input("Email", u.email)
            left, right = st.columns(2)
            gender = left.selectbox("Jenis kelamin", GENDERS, GENDERS.index(u.gender))
            age = right.number_input("Usia", 10, 100, u.age)
            weight = left.number_input("Berat (kg)", 20.0, 250.0, float(u.weight), 0.5)
            height = right.number_input("Tinggi (cm)", 100.0, 230.0, float(u.height), 0.5)
            target = st.number_input("Target kalori harian", 800, 5000, u.calorie_target, 50)
            if st.form_submit_button("Simpan profil", type="primary"):
                u.name = name
                u.email = email
                u.gender = gender
                u.age = age
                u.weight = weight
                u.height = height
                u.calorie_target = target
                try:
                    self.app.auth.update_profile(u)
                    self.flash("Profil diperbarui.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

        with st.expander("Ganti password"):
            with st.form("password", clear_on_submit=True):
                old = st.text_input("Password lama", type="password")
                new = st.text_input("Password baru", type="password")
                if st.form_submit_button("Ganti password"):
                    try:
                        self.app.auth.change_password(u.id, old, new)
                        st.success("Password berhasil diganti.")
                    except ValueError as error:
                        st.error(str(error))

        if st.button("Logout", icon=":material/logout:", key="logout"):
            st.session_state.clear()
            st.rerun()


class AuthPage(BasePage):
    # halaman register & login

    def render(self):
        st.markdown(AUTH_CSS, unsafe_allow_html=True)
        left, right = st.columns([5, 7], gap="large")
        left.markdown(WELCOME, unsafe_allow_html=True)
        with right:
            register_tab, login_tab = st.tabs(["Register", "Login"])
            with register_tab:
                self.register_form()
            with login_tab:
                self.login_form()

    @staticmethod
    def section(title, nama):
        st.markdown('<div class="section">' + ikon(nama) + title + '</div>',
                    unsafe_allow_html=True)

    def login_form(self):
        with st.form("login"):
            self.section("Selamat datang kembali", "login")
            username = st.text_input("Username", key="login_user",
                                     placeholder="Username Anda")
            password = st.text_input("Password", type="password", key="login_pass",
                                     placeholder="Password Anda")
            if st.form_submit_button("Masuk", type="primary"):
                try:
                    user = self.app.auth.login(username, password)
                    self.start_session(user)
                except ValueError as error:
                    st.error(str(error))

    def register_form(self):
        with st.form("register"):
            self.section("Data akun", "badge")
            name = st.text_input("Nama lengkap", placeholder="Contoh: Sari Dewi")
            a, b = st.columns(2)
            username = a.text_input("Username", placeholder="saridewi")
            email = b.text_input("Email", placeholder="sari@email.com")
            password = a.text_input("Password (min. 6 karakter)", type="password")
            confirm = b.text_input("Ulangi password", type="password")

            self.section("Data tubuh", "monitor_weight")
            a, b = st.columns(2)
            gender = a.selectbox("Jenis kelamin", GENDERS)
            age = b.number_input("Usia", 10, 100, 20)
            weight = a.number_input("Berat (kg)", 20.0, 250.0, 55.0, 0.5)
            height = b.number_input("Tinggi (cm)", 100.0, 230.0, 160.0, 0.5)
            target = st.number_input("Target kalori harian (kkal)", 800, 5000, 2000, 50)

            if st.form_submit_button("Daftar & Masuk", type="primary"):
                if password != confirm:
                    st.error("Konfirmasi password tidak sama.")
                    return
                try:
                    user = self.app.register(
                        username=username, name=name, email=email, password=password,
                        gender=gender, age=age, weight=weight, height=height,
                        calorie_target=target)
                    self.start_session(user)
                except ValueError as error:
                    st.error(str(error))

    def start_session(self, user):
        st.session_state.clear()
        st.session_state.user_id = user.id
        st.session_state.page = "Dashboard"
        self.flash(f"Halo, {user.name}!")
        st.rerun()


# ================= NAVIGASI =================
class CookPediaUI:
    # ngatur halaman mana yang lagi ditampilkan

    MENU_UTAMA = [DashboardPage, ExplorePage, ManagePage, ReportPage]
    MENU_SAYA = [FavoritePage, CaloriePage, ProfilePage]

    def __init__(self, app):
        self.app = app
        self.user = None

    def run(self):
        st.markdown(CSS, unsafe_allow_html=True)

        user_id = st.session_state.get("user_id")
        if user_id:
            self.user = self.app.auth.get_user(user_id)
        else:
            self.user = None

        # belum login -> tampilkan halaman login/register
        if not self.user:
            AuthPage(self.app).render()
            return

        st.session_state.setdefault("page", DashboardPage.title)
        if "flash" in st.session_state:
            st.toast(st.session_state.pop("flash"), icon=":material/check_circle:")
        self.sidebar()

        pages = {}
        for p in self.MENU_UTAMA + self.MENU_SAYA:
            pages[p.title] = p
        page = pages[st.session_state.page]

        # bar pencarian cuma muncul di Dashboard dan Explore
        if not page.logo:
            self.topbar(page.show_actions)

        # polymorphism: semua halaman dipanggil dengan cara yang sama
        page(self.app, self.user).render()

    def sidebar(self):
        with st.sidebar:
            st.markdown(BRAND, unsafe_allow_html=True)
            groups = (("MENU UTAMA", self.MENU_UTAMA), ("AKTIVITAS SAYA", self.MENU_SAYA))
            for label, menu in groups:
                st.markdown('<div class="menu-label">' + label + '</div>',
                            unsafe_allow_html=True)
                for item in menu:
                    page = item.title
                    icon = item.icon
                    active = st.session_state.page == page
                    st.button(page, key=f"nav_{page}", icon=f":material/{icon}:",
                              type="primary" if active else "secondary",
                              on_click=BasePage.goto, args=(page,))
            st.markdown(
                '<div class="account"><div class="avatar">' + esc(self.user.name[:1].upper())
                + '</div><div><b>' + esc(self.user.name) + '</b><small>@'
                + esc(self.user.username) + '</small></div></div>',
                unsafe_allow_html=True)

    def topbar(self, show_actions):
        if show_actions:
            search, kcal, add = st.columns([5, 2, 1.5], vertical_alignment="center")
        else:
            # di Explore Resep cuma ada kolom pencarian
            search = st.container()

        search.text_input("Cari", key="search", placeholder="Cari nama resep atau bahan...",
                          label_visibility="collapsed",
                          on_change=BasePage.goto, args=(ExplorePage.title,))

        if show_actions:
            today = self.app.calories.total(self.user.id, date.today())
            kcal.markdown('<div class="pill">' + ikon("local_fire_department") + str(today)
                          + ' kkal hari ini</div>', unsafe_allow_html=True)
            add.button("Tambah resep", icon=":material/add:", type="primary", key="top_add",
                       on_click=BasePage.goto, args=(ManagePage.title,),
                       kwargs={"manage_mode": "Tambah resep"})
        st.write("")


if __name__ == "__main__":
    st.set_page_config(page_title="CookPedia", page_icon=":material/skillet:", layout="wide")
    force_light_theme()
    CookPediaUI(get_app()).run()
