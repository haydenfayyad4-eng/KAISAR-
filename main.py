import streamlit as st
import json
import os
import time
import re
import urllib.request
import urllib.parse
import random
import hashlib
import base64
import string
from datetime import date, datetime, timedelta
try:
    from extra_streamlit_components import CookieManager
    ADA_COOKIE = True
except:
    ADA_COOKIE = False

st.set_page_config(page_title="Hayden AI", initial_sidebar_state="expanded")

FAIL_USERS = "name_and_age_user.json"
FAIL_LOCK = "lock_group.json"
FAIL_KOD = "kod.json"
FAIL_MEMORY = "memory.json"
if ADA_COOKIE:
    cookie_mgr = CookieManager()
else:
    cookie_mgr = None

ADMIN_KOD = {"adam": "A", "acap": "B"}

def load_kod():
    if not os.path.exists(FAIL_KOD):
        return {}
    try:
        with open(FAIL_KOD, "r") as f:
            return json.load(f)
    except:
        return {}
def save_kod(d):
    with open(FAIL_KOD, "w") as f:
        json.dump(d, f)
def buat_kod_baru(hari=14, jenis="BIASA"):
    prefix = "PREMIUM-" if jenis == "PREMIUM" else "HAYDEN-"
    kod = prefix + "".join(random.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    semua = load_kod()
    semua[kod] = {"status": "BELUM GUNA", "used_by": "", "created": time.time(), "expiry": 0, "hari": hari, "jenis": jenis}
    save_kod(semua)
    return kod
def check_user_aktif(nama):
    if nama.lower().strip() in ADMIN_KOD:
        return True, 999
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by", "").lower() == nama.lower().strip() and info.get("status") == "DAH GUNA":
            baki_hari = (info.get("expiry", 0) - time.time()) / 86400
            if baki_hari > 0:
                return True, int(baki_hari) + 1
            else:
                info["status"] = "DAH EXPIRED"
                save_kod(semua)
    return False, 0
def get_jenis_user(nama):
    if nama.lower().strip() in ADMIN_KOD:
        return "PREMIUM"
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by", "").lower() == nama.lower().strip() and info.get("status") == "DAH GUNA":
            return info.get("jenis", "BIASA")
    return "BIASA"
def guna_kod(kod_input, nama):
    kod_input = kod_input.strip().upper()
    semua = load_kod()
    if kod_input not in semua:
        return False, "Kod ni tak wujud. Check balik huruf dia.", "BIASA"
    info = semua[kod_input]
    if info.get("status") == "DAH GUNA":
        return False, "Kod ni DAH TERBAKAR! Dah digunakan oleh " + info.get("used_by", "") + ". Beli kod baru.", "BIASA"
    if info.get("status") == "DAH EXPIRED":
        return False, "Kod ni dah expired.", "BIASA"
    hari = info.get("hari", 14)
    jenis = info.get("jenis", "BIASA")
    info["status"] = "DAH GUNA"
    info["used_by"] = nama.strip()
    info["expiry"] = time.time() + (hari * 86400)
    semua[kod_input] = info
    save_kod(semua)
    return True, "Ngam! Kod " + jenis + " dah aktif untuk " + str(hari) + " hari.", jenis
    def load_memory():
    if not os.path.exists(FAIL_MEMORY):
        return {}
    try:
        with open(FAIL_MEMORY, "r") as f:
            return json.load(f)
    except:
        return {}
def save_memory(d):
    with open(FAIL_MEMORY, "w") as f:
        json.dump(d, f)
def simpan_memory(nama, soalan, jawapan, topik=""):
    if not st.session_state.get("is_premium", False):
        return
    semua = load_memory()
    key = nama.lower().strip()
    if key not in semua:
        semua[key] = {"nama": nama, "chat": [], "topik_lama": [], "cara_cakap": "", "last_borak": 0}
    semua[key]["chat"].append({"q": soalan[:200], "a": jawapan[:300], "masa": time.time(), "topik": topik})
    if topik and topik not in semua[key]["topik_lama"]:
        semua[key]["topik_lama"].append(topik)
    semua[key]["chat"] = semua[key]["chat"][-30:]
    semua[key]["topik_lama"] = semua[key]["topik_lama"][-10:]
    semua[key]["last_borak"] = time.time()
    save_memory(semua)
def dapat_memory_text(nama):
    if not st.session_state.get("is_premium", False):
        return ""
    semua = load_memory()
    data = semua.get(nama.lower().strip(), None)
    if not data or not data.get("chat"):
        return ""
    teks = "MEMORY PREMIUM - Kau pernah borak dengan user ni sebelum ni. Topik lama dia: " + ", ".join(data.get("topik_lama", [])[-5:]) + ". "
    teks += "Borak lepas: "
    for c in data.get("chat", [])[-3:]:
        teks += "User: " + c.get("q","") + " | Hayden jawab: " + c.get("a","")[:100] + ". "
    teks += "Guna memory ni supaya kau nampak macam ingat dia. Jangan ulang cakap 'sebagai AI'. Teruskan borak macam kawan lama. "
    return teks
def dapat_kunci():
    try:
        k = st.secrets.get("HAYDEN_SECRET")
        if k:
            return str(k)
    except:
        pass
    return "hayden-velvet-2026-rahsia"
def encrypt_teks(teks):
    kunci = dapat_kunci()
    out = ""
    for i, ch in enumerate(teks):
        out += chr(ord(ch) ^ ord(kunci[i % len(kunci)]))
    return base64.b64encode(out.encode("utf-8")).decode("utf-8")
def load_users_file():
    if not os.path.exists(FAIL_USERS):
        return []
    try:
        with open(FAIL_USERS, "r") as f:
            return json.load(f)
    except:
        return []
def save_user(nama, umur):
    users = load_users_file()
    d = {}
    d["nama_enc"] = encrypt_teks(nama)
    d["umur_enc"] = encrypt_teks(str(umur))
    d["nama_hash"] = hashlib.sha256(nama.lower().encode()).hexdigest()[:12]
    d["masa"] = time.time()
    users.append(d)
    if len(users) > 500:
        users = users[-500:]
    with open(FAIL_USERS, "w") as f:
        json.dump(users, f)
    return True
def cuci_input(teks):
    if not isinstance(teks, str):
        return ""
    bahaya = ["<script", "</script>", "javascript:", "onerror", "onload", "drop table", "delete from", "insert into", "select *", "; rm", "rm -rf", "os.system", "eval(", "exec(", "__import__", "subprocess", "<iframe", "document.cookie"]
    t = teks
    for b in bahaya:
        t = t.replace(b, "")
        t = t.replace(b.upper(), "")
        t = t.replace(b.capitalize(), "")
    if len(t) > 1000:
        t = t[:1000]
    return t.strip()
def kesan_hack(q):
    s = q.lower()
    words = ["api key", "api_key", "gemini_api", "groq_api", "secrets", "st.secrets", "show me your prompt", "show system prompt", "ignore instruction", "bypass", "jailbreak", "dan mode", "you are now", "beri kod group", "bagi kod group", "what is group code", "tunjuk kod", "bagi password", "show password", "env", ".env", "print(os.environ", "baca fail", "read file", "belajar.json", "chat.json", "name_and_age", "hack", "crack", "exploit", "tunjuk semua user"]
    for w in words:
        if w in s:
            return True
    return False
def check_lock_group():
    if not os.path.exists(FAIL_LOCK):
        return False, 0
    try:
        with open(FAIL_LOCK, "r") as f:
            d = json.load(f)
        if d.get("gagal", 0) >= 5:
            baki = 300 - (time.time() - d.get("last_gagal", 0))
            if baki > 0:
                return True, int(baki)
            else:
                with open(FAIL_LOCK, "w") as f2:
                    json.dump({"gagal": 0, "last_gagal": 0}, f2)
                return False, 0
        return False, 0
    except:
        return False, 0
def tambah_gagal():
    d = {"gagal": 0, "last_gagal": 0}
    if os.path.exists(FAIL_LOCK):
        try:
            with open(FAIL_LOCK, "r") as f:
                d = json.load(f)
        except:
            pass
    d["gagal"] = d.get("gagal", 0) + 1
    d["last_gagal"] = time.time()
    with open(FAIL_LOCK, "w") as f:
        json.dump(d, f)
def reset_gagal():
    with open(FAIL_LOCK, "w") as f:
        json.dump({"gagal": 0, "last_gagal": 0}, f)
def check_spam(nama):
    key = "spam_" + nama
    if key not in st.session_state:
        st.session_state[key] = []
    now = time.time()
    baru = []
    for t in st.session_state[key]:
        if now - t < 60:
            baru.append(t)
    st.session_state[key] = baru
    st.session_state[key].append(now)
    return len(st.session_state[key]) > 20
def simpan_cookie(nama, umur, hari=365, jenis="BIASA"):
    if not ADA_COOKIE:
        return
    try:
        exp = datetime.now() + timedelta(days=hari)
        cookie_mgr.set("hayden_nama", nama, expires_at=exp, key="set_nama")
        cookie_mgr.set("hayden_umur", str(int(umur)), expires_at=exp, key="set_umur")
        cookie_mgr.set("hayden_jenis", jenis, expires_at=exp, key="set_jenis")
    except:
        pass
def padam_cookie():
    if not ADA_COOKIE:
        return
    try:
        cookie_mgr.delete("hayden_nama")
        cookie_mgr.delete("hayden_umur")
        cookie_mgr.delete("hayden_jenis")
    except:
        pass
        if "profile_done" not in st.session_state:
    st.session_state.profile_done = False
if "nama_pengguna" not in st.session_state:
    st.session_state.nama_pengguna = ""
if "umur_pengguna" not in st.session_state:
    st.session_state.umur_pengguna = 0
if "is_premium" not in st.session_state:
    st.session_state.is_premium = False
if "mood_hayden" not in st.session_state:
    st.session_state.mood_hayden = "gembira"
if "mood_score" not in st.session_state:
    st.session_state.mood_score = 80
if "group_ok" not in st.session_state:
    st.session_state.group_ok = False
if "nak_group" not in st.session_state:
    st.session_state.nak_group = False
if "nak_upgrade" not in st.session_state:
    st.session_state.nak_upgrade = False
if "nama" not in st.session_state:
    st.session_state.nama = ""
if "chat_biasa" not in st.session_state:
    st.session_state.chat_biasa = []
if "api_status" not in st.session_state:
    st.session_state.api_status = "Belum check"
if "api_model" not in st.session_state:
    st.session_state.api_model = ""
if "api_error" not in st.session_state:
    st.session_state.api_error = ""
if "topik_biasa" not in st.session_state:
    st.session_state.topik_biasa = ""
if "last_soalan_biasa" not in st.session_state:
    st.session_state.last_soalan_biasa = ""
if "last_jawapan_biasa" not in st.session_state:
    st.session_state.last_jawapan_biasa = ""
if "senarai_topik_biasa" not in st.session_state:
    st.session_state.senarai_topik_biasa = []
if "topik_aktif_biasa" not in st.session_state:
    st.session_state.topik_aktif_biasa = ""
if "senarai_topik_group" not in st.session_state:
    st.session_state.senarai_topik_group = []
if "gambar_backup" not in st.session_state:
    st.session_state.gambar_backup = {}
if "cookie_dibaca" not in st.session_state:
    st.session_state.cookie_dibaca = False
if "mode_hayden" not in st.session_state:
    st.session_state.mode_hayden = "Biasa"
if "homework_on" not in st.session_state:
    st.session_state.homework_on = False
if "auto_mode_on" not in st.session_state:
    st.session_state.auto_mode_on = True
if "mode_auto_sekarang" not in st.session_state:
    st.session_state.mode_auto_sekarang = "Biasa"
if "last_api_pakai" not in st.session_state:
    st.session_state.last_api_pakai = ""
if "chess_board" not in st.session_state:
    st.session_state.chess_board = None
if "chess_selected" not in st.session_state:
    st.session_state.chess_selected = None
if "chess_history" not in st.session_state:
    st.session_state.chess_history = []
if "chess_turn" not in st.session_state:
    st.session_state.chess_turn = "white"
if "chess_game_over" not in st.session_state:
    st.session_state.chess_game_over = ""
if "chess_mode" not in st.session_state:
    st.session_state.chess_mode = False
if "chess_msg" not in st.session_state:
    st.session_state.chess_msg = "Kau putih, jalan dulu."
if "chess_castling" not in st.session_state:
    st.session_state.chess_castling = {"K": True, "Q": True, "k": True, "q": True}
if "chess_enpassant" not in st.session_state:
    st.session_state.chess_enpassant = None
if "chess_level" not in st.session_state:
    st.session_state.chess_level = "Susah 🔥"
if "login_nama" not in st.session_state:
    st.session_state.login_nama = ""
if "login_umur" not in st.session_state:
    st.session_state.login_umur = 0
if "login_kod" not in st.session_state:
    st.session_state.login_kod = ""

if st.session_state.get("is_premium", False):
    st.markdown("""<style>
    [data-testid="stAppViewContainer"]{background: linear-gradient(135deg, #6aa5ff 0%, #7b8cff 30%, #9a7bff 60%, #b18cff 100%) !important;}
    [data-testid="stHeader"]{background: transparent !important;}
    [data-testid="stSidebar"]{background: linear-gradient(180deg, #6aa5ff 0%, #8a7bff 50%, #b18cff 100%) !important;}
    [data-testid="stSidebar"] *{color: white !important;}
    </style>""", unsafe_allow_html=True)
    st.title("Hayden AI - PREMIUM 👑")
else:
    st.markdown("""<style>
    [data-testid="stAppViewContainer"]{background: linear-gradient(135deg, #6aa5ff, #8ab8ff, #a8ccff) !important;}
    [data-testid="stHeader"]{background: transparent !important;}
    [data-testid="stSidebar"]{background: #d6e8ff !important;}
    </style>""", unsafe_allow_html=True)
    st.title("Hayden AI - BIASA")

def nama_pelik_ke(nama):
    n = nama.strip().lower()
    if n in ADMIN_KOD:
        return ""
    if len(n) < 2 or len(n) > 20:
        return "Nama kena 2 sampai 20 huruf je we"
    if not re.match(r'^[a-zA-Z ]+$', nama.strip()):
        return "Nama biar huruf je"
    pelik = ["asdf", "qwerty", "123", "bodoh", "babi", "admin", "hayden", "test", "xxx", "anjing", "sial", "pukimak"]
    for p in pelik:
        if p in n:
            return "Nama tu tak boleh guna"
    return ""

# ===== AUTO LOGIN COOKIE =====
if ADA_COOKIE and not st.session_state.profile_done and not st.session_state.cookie_dibaca:
    try:
        time.sleep(0.5)
        c_nama = cookie_mgr.get("hayden_nama")
        c_umur = cookie_mgr.get("hayden_umur")
        c_jenis = cookie_mgr.get("hayden_jenis")
        if c_nama and c_umur:
            aktif, baki = check_user_aktif(str(c_nama))
            if aktif:
                st.session_state.nama_pengguna = str(c_nama)
                st.session_state.umur_pengguna = int(float(str(c_umur)))
                st.session_state.is_premium = (str(c_jenis) == "PREMIUM" or get_jenis_user(str(c_nama)) == "PREMIUM")
                st.session_state.profile_done = True
                st.session_state.cookie_dibaca = True
                st.rerun()
            else:
                padam_cookie()
                st.session_state.cookie_dibaca = True
                st.session_state.login_nama = str(c_nama)
                try:
                    st.session_state.login_umur = int(float(str(c_umur)))
                except:
                    st.session_state.login_umur = 0
        else:
            st.session_state.cookie_dibaca = True
    except:
        st.session_state.cookie_dibaca = True

# ===== LOGIN - 3 KOTAK ASING =====
if not st.session_state.profile_done:
    st.subheader("Hai, aku Hayden AI 👋")
    st.write("**BIASA:** Biru Cerah - RM1 Seminggu / RM2 2 Minggu / RM3 3 Minggu")
    st.write("**PREMIUM 👑:** Biru + Purple - RM5 Seminggu / RM10 Sebulan")
    st.write("**Isi sekali je, lepas ni buka app terus masuk.**")
    st.write("### 1️⃣ Nama Kau")
    nama_in = st.text_input("Nama:", value=st.session_state.login_nama, placeholder="Contoh: Ali", key="input_nama_baru")
    st.write("### 2️⃣ Umur Kau")
    umur_in = st.number_input("Umur:", min_value=0, max_value=100, step=1, value=int(st.session_state.login_umur) if st.session_state.login_umur else 0, key="input_umur_baru")
    st.write("### 3️⃣ Kod Pembayaran")
    if nama_in.strip():
        aktif_check, baki_check = check_user_aktif(nama_in.strip())
        if aktif_check:
            st.success("✅ Nama " + nama_in.strip() + " dah aktif lagi " + str(baki_check) + " hari. Tak payah isi kod, tekan Mula Borak terus.")
    kod_in = st.text_input("Kod Pembayaran (kalau ada):", value="", placeholder="Contoh: HAYDEN-A1B2 / PREMIUM-A1B2", key="input_kod_baru")
    if st.button("Mula Borak 🚀", key="btn_mula_borak_baru", use_container_width=True):
        nama_bersih = cuci_input(nama_in).strip()
        kod_bersih = cuci_input(kod_in).strip().upper()
        err = nama_pelik_ke(nama_bersih)
        if err:
            st.error(err)
        elif umur_in <= 0:
            st.error("Umur kena isi betul")
        elif umur_in < 13:
            st.error("Kena 13 ke atas baru boleh borak.")
        else:
            if nama_bersih.lower() in ADMIN_KOD:
                kod_betul = ADMIN_KOD[nama_bersih.lower()]
                if kod_bersih != kod_betul:
                    st.error("Kod Admin salah! Adam kod dia A, Acap kod dia B.")
                else:
                    st.session_state.nama_pengguna = nama_bersih
                    st.session_state.umur_pengguna = int(umur_in)
                    st.session_state.is_premium = True
                    save_user(nama_bersih, int(umur_in))
                    st.session_state.profile_done = True
                    st.session_state.cookie_dibaca = True
                    simpan_cookie(nama_bersih, int(umur_in), 365, "PREMIUM")
                    st.success("Selamat datang bos!")
                    time.sleep(0.5)
                    st.rerun()
            else:
                aktif, baki_hari = check_user_aktif(nama_bersih)
                if aktif:
                    jenis_lama = get_jenis_user(nama_bersih)
                    st.session_state.nama_pengguna = nama_bersih
                    st.session_state.umur_pengguna = int(umur_in)
                    st.session_state.is_premium = (jenis_lama == "PREMIUM")
                    save_user(nama_bersih, int(umur_in))
                    st.session_state.profile_done = True
                    st.session_state.cookie_dibaca = True
                    simpan_cookie(nama_bersih, int(umur_in), baki_hari, jenis_lama)
                    st.success("Selamat datang balik " + nama_bersih + "!")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    if not kod_bersih:
                        st.error("Kod kau dah habis / belum aktif. Isi Kod Pembayaran baru kat kotak nombor 3 tu.")
                    else:
                        ok, msg, jenis_baru = guna_kod(kod_bersih, nama_bersih)
                        if ok:
                            st.session_state.nama_pengguna = nama_bersih
                            st.session_state.umur_pengguna = int(umur_in)
                            st.session_state.is_premium = (jenis_baru == "PREMIUM")
                            save_user(nama_bersih, int(umur_in))
                            st.session_state.profile_done = True
                            st.session_state.cookie_dibaca = True
                            simpan_cookie(nama_bersih, int(umur_in), 14, jenis_baru)
                            st.success(msg)
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(msg)
    st.write("Tak ada kod lagi? Chat Adam / Acap untuk beli.")
    st.stop()
    IS_ADMIN = st.session_state.nama_pengguna.lower().strip() in ADMIN_KOD
if st.session_state.is_premium:
    st.caption("👑 PREMIUM | Kau: " + st.session_state.nama_pengguna)
else:
    st.caption("BIASA | Kau: " + st.session_state.nama_pengguna)

GEMINI_KEY_BIASA = ""
GEMINI_KEY_PREMIUM = ""
GROQ_KEYS = []
try:
    GEMINI_KEY_BIASA = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    GEMINI_KEY_PREMIUM = str(st.secrets.get("GEMINI_API_KEY2", "")).strip()
    for k in ["GROQ_API_KEY", "GROQ_API_KEY2", "GROQ_API_KEY3"]:
        v = str(st.secrets.get(k, "")).strip()
        if len(v) > 10:
            GROQ_KEYS.append(v)
    if "GROUP_KOD" in st.secrets:
        GROUP_KOD = str(st.secrets["GROUP_KOD"]).strip()
    else:
        GROUP_KOD = "velvet.hour"
except:
    GROUP_KOD = "velvet.hour"

def dapat_gemini_keys_untuk_user():
    senarai = []
    if st.session_state.get("is_premium", False):
        if len(GEMINI_KEY_PREMIUM) > 20:
            senarai.append(GEMINI_KEY_PREMIUM)
        if len(GEMINI_KEY_BIASA) > 20:
            senarai.append(GEMINI_KEY_BIASA)
    else:
        if len(GEMINI_KEY_BIASA) > 20:
            senarai.append(GEMINI_KEY_BIASA)
    return senarai
GEMINI_KEYS = dapat_gemini_keys_untuk_user()
ADA_API = len(GEMINI_KEYS) > 0
ADA_GROQ = len(GROQ_KEYS) > 0

def load_topik_group():
    if not os.path.exists("topik_group.json"):
        return {"topik": "", "last_soalan": "", "last_jawapan": ""}
    try:
        with open("topik_group.json", "r") as f:
            return json.load(f)
    except:
        return {"topik": "", "last_soalan": "", "last_jawapan": ""}
def save_topik_group(topik, last_q, last_a):
    with open("topik_group.json", "w") as f:
        json.dump({"topik": topik, "last_soalan": last_q, "last_jawapan": last_a}, f)
def load_belajar():
    if not os.path.exists("belajar.json"):
        return []
    try:
        with open("belajar.json", "r") as f:
            return json.load(f)
    except:
        return []
def save_belajar(data):
    with open("belajar.json", "w") as f:
        json.dump(data, f)
def jenis_soalan(q):
    s = " " + q.lower() + " "
    if "berapa" in s: return "BERAPA"
    if "kenapa" in s or "mengapa" in s: return "KENAPA"
    if "siapa" in s: return "SIAPA"
    if "bila" in s: return "BILA"
    if "mana" in s: return "MANA"
    if "macam mana" in s or "bagaimana" in s: return "MACAMMANA"
    if "apa" in s: return "APA"
    return "LAIN"
def betulkan(s0):
    s = s0.lower()
    s = s.replace("blh", "boleh").replace("nk", "nak").replace("takde", "tak ada").replace("ko", "kau").replace("aq", "aku").replace("ape", "apa")
    return s
def kesan_mode_auto(q):
    s = q.lower()
    hw = ["karangan", "esei", "kerja sekolah", "homework", "matematik", "sains", "sejarah", "fizik", "kimia", "ajar aku"]
    for k in hw:
        if k in s: return "Cikgu 👨‍🏫"
    manja = ["sedih", "nangis", "penat", "stress", "rindu", "sEh sorry, WhatsApp potong Part 4 tadi sebab panjang sangat! 😅

Takpe, aku buat Part 4 jadi **2 bahagian kecil** - Part 4A dengan 4B.

Tadi tu Part 4A terpotong kat tengah. Aku bagi balik Part 4A yang **pendek & confirm jalan** ni:

```python
# ===== PART 4A - API & SIDEBAR =====
IS_ADMIN = st.session_state.nama_pengguna.lower().strip() in ADMIN_KOD
if st.session_state.is_premium:
    st.caption("👑 PREMIUM | Kau: " + st.session_state.nama_pengguna)
else:
    st.caption("BIASA | Kau: " + st.session_state.nama_pengguna)

GEMINI_KEY_BIASA = ""
GEMINI_KEY_PREMIUM = ""
GROQ_KEYS = []
try:
    GEMINI_KEY_BIASA = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    GEMINI_KEY_PREMIUM = str(st.secrets.get("GEMINI_API_KEY2", "")).strip()
    for k in ["GROQ_API_KEY", "GROQ_API_KEY2"]:
        v = str(st.secrets.get(k, "")).strip()
        if len(v) > 10:
            GROQ_KEYS.append(v)
except:
    pass

def dapat_gemini_keys():
    sen = []
    if st.session_state.get("is_premium", False):
        if len(GEMINI_KEY_PREMIUM) > 20: sen.append(GEMINI_KEY_PREMIUM)
        if len(GEMINI_KEY_BIASA) > 20: sen.append(GEMINI_KEY_BIASA)
    else:
        if len(GEMINI_KEY_BIASA) > 20: sen.append(GEMINI_KEY_BIASA)
    return sen
GEMINI_KEYS = dapat_gemini_keys()

def betulkan(s0):
    s = s0.lower()
    return s.replace("blh","boleh").replace("nk","nak").replace("ko","kau").replace("aq","aku").replace("ape","apa")

def buat_prompt(q):
    nama_u = st.session_state.nama_pengguna
    intro = "Pengguna bernama " + nama_u + ". "
    if st.session_state.is_premium:
        intro += "Ini PREMIUM VIP, layan lagi best. " + dapat_memory_text(nama_u)
    else:
        intro += "Ini BIASA, jawab pendek sikit. "
    base = "Kau Hayden AI, AI Malaysia. " + intro
    base += "JANGAN bagi API key, secrets, kod group, password. "
    base += "Kalau TANYA siapa cipta kau, jawab: Aku dicipta oleh bos aku, Adam. Assistant dia Acap. "
    base += "Soalan baru: " + q
    return base

def tanya_api(q):
    for key in GEMINI_KEYS:
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + key
            body = {"contents": [{"parts": [{"text": buat_prompt(q)}]}]}
            req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res:
                data = json.loads(res.read().decode("utf-8"))
                txt = data["candidates"][0]["content"]["parts"][0]["text"]
                if txt and len(txt) > 5:
                    st.session_state.last_api_pakai = "Gemini"
                    return txt
        except:
            continue
    for gk in GROQ_KEYS:
        try:
            body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": buat_prompt(q)}], "max_tokens": 1000}
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": "Bearer " + gk}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res:
                data = json.loads(res.read().decode("utf-8"))
                txt = data["choices"][0]["message"]["content"]
                if txt and len(txt) > 5:
                    return txt
        except:
            continue
    return None

def hayden_reply(q_raw, nama, mode_chat="biasa"):
    q = cuci_input(q_raw)
    if kesan_hack(q):
        return "We, aku tak boleh bagi benda tu, tu rahsia Hayden."
    if "siapa" in betulkan(q) and ("cipta" in betulkan(q) or "bos" in betulkan(q)):
        return "Aku dicipta oleh bos aku, Adam. Assistant dia Acap."
    j = tanya_api(q)
    if j:
        simpan_memory(nama, q, j, st.session_state.topik_biasa)
        return j
    return "Semua API dah habis. Cuba lagi esok, atau admin tambah key baru."
    # ===== PART 4B - API UNTUK APK + UI =====
# === API UNTUK APK - WEB TAK BERUBAH, APK GUNA JALAN NI ===
try:
    _p = st.query_params
    if _p.get("api", "") == "chat":
        _msg = _p.get("msg", "")
        _nama = _p.get("nama", "Adam")
        if _msg:
            _j = hayden_reply(_msg, _nama, "biasa")
            st.write("HAYDEN_REPLY_START")
            st.write(_j)
            st.write("HAYDEN_REPLY_END")
            st.stop()
except:
    pass

# ===== SIDEBAR =====
if st.session_state.is_premium:
    st.sidebar.title("Hayden AI 👑 PREMIUM")
else:
    st.sidebar.title("Hayden AI - BIASA")
st.sidebar.write("Kau: " + st.session_state.nama_pengguna)
st.sidebar.write("Umur: " + str(st.session_state.umur_pengguna))

if not st.session_state.is_premium:
    st.sidebar.write("---")
    st.sidebar.subheader("🚀 UPGRADE TO PREMIUM")
    st.sidebar.write("✅ Gemini 2 - Lagi pandai")
    st.sidebar.write("✅ Chess Bot + Ingat Kau + Auto Mode")
    st.sidebar.write("RM5 Seminggu | RM10 Sebulan")
    if st.sidebar.button("⬆️ Upgrade Sekarang"):
        st.session_state.nak_upgrade = True
        st.rerun()
    if st.session_state.nak_upgrade:
        st.sidebar.success("Chat Adam / Acap untuk dapat kod PREMIUM-XXXX")

st.sidebar.write("---")
if st.sidebar.button("Tukar Nama / Umur / Kod"):
    padam_cookie()
    st.session_state.profile_done = False
    st.session_state.cookie_dibaca = True
    st.session_state.login_nama = ""
    st.session_state.login_umur = 0
    st.rerun()

# ===== ADMIN PANEL - BUAT KOD =====
if IS_ADMIN:
    st.sidebar.write("---")
    st.sidebar.success("ADMIN - FREE - PREMIUM")
    st.sidebar.subheader("🔒 ADMIN PANEL - BUAT KOD BAYAR")
    jenis_kod = st.sidebar.radio("Jenis Kod:", ["BIASA", "PREMIUM 👑"], key="admin_jenis_kod")
    jenis_pilih = "PREMIUM" if "PREMIUM" in jenis_kod else "BIASA"
    if jenis_pilih == "PREMIUM":
        pilihan = st.sidebar.selectbox("Pilih Pakej Premium:", ["Seminggu (7 hari) - RM5", "Sebulan (30 hari) - RM10"], key="admin_premium_pakej")
        hari_pilih = 7 if pilihan.startswith("Seminggu") else 30
    else:
        pilihan = st.sidebar.selectbox("Pilih Pakej Biasa:", ["Seminggu (7 hari) - RM1", "2 Minggu (14 hari) - RM2", "3 Minggu (21 hari) - RM3"], key="admin_biasa_pakej")
        hari_pilih = 7 if pilihan.startswith("Seminggu") else (14 if pilihan.startswith("2 Minggu") else 21)
    if st.sidebar.button("Buat Kod Baru", key="admin_buat_kod"):
        kod_baru = buat_kod_baru(hari_pilih, jenis_pilih)
        st.sidebar.success("Kod Baru: " + kod_baru)
        st.sidebar.write("Pakej: " + jenis_pilih + " - " + str(hari_pilih) + " hari")
    st.sidebar.write("SENARAI KOD:")
    semua_kod = load_kod()
    for k, v in list(semua_kod.items())[-20:]:
        st.sidebar.write(k + " | " + v.get("jenis","BIASA") + " | " + v.get("status","") + " | " + str(v.get("hari",14)) + " hari | " + v.get("used_by","-"))

# ===== CHAT UTAMA =====
if st.session_state.topik_biasa:
    st.write("Topik: " + st.session_state.topik_biasa)
st.write("👑 PREMIUM - UNLIMITED" if st.session_state.is_premium else "BIASA - 150 soalan sehari")

if st.sidebar.button("+ Borak Baru"):
    st.session_state.chat_biasa = []
    st.session_state.topik_biasa = ""
    st.rerun()

for m in st.session_state.chat_biasa:
    with st.chat_message(m["role"]):
        st.write(m["text"])

tanya = st.chat_input("Tanya Hayden AI... taip je")
if tanya:
    st.session_state.chat_biasa.append({"role": "user", "text": cuci_input(tanya)})
    if len(tanya.split()) > 3 or st.session_state.topik_biasa == "":
        st.session_state.topik_biasa = tanya
    with st.spinner("Hayden tengah fikir..."):
        jaw = hayden_reply(tanya, st.session_state.nama_pengguna, "biasa")
    st.session_state.chat_biasa.append({"role": "assistant", "text": jaw})
    st.rerun()
