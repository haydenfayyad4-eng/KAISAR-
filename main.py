import streamlit as st
import json, os, time, re, random, string, urllib.request, urllib.parse, difflib
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
st.set_page_config(page_title="Hayden AI")
FAIL_KOD = "kod.json"
FAIL_OTAK = "belajar.json"
FAIL_CHAT_GROUP = "chat.json"
FAIL_TOPIK_GROUP = "topik_group.json"
FAIL_RECENTS = "recents.json"
FAIL_KUOTA = "kuota.json"

try:
    from extra_streamlit_components import CookieManager
    cookie_mgr = CookieManager()
    ADA_COOKIE = True
except:
    ADA_COOKIE = False
    cookie_mgr = None

ADMIN_KOD = "170511"
ADMIN_NAMA = ["adam", "acap"]

# ===== KUOTA SAMA RATA - BARU =====
def load_kuota():
    if not os.path.exists(FAIL_KUOTA):
        return {"GEMINI":0, "GROQ":0, "CLOUDFLARE":0, "tarikh": str(datetime.now().date())}
    try:
        with open(FAIL_KUOTA, "r") as f:
            d = json.load(f)
            # Reset setiap hari baru
            if d.get("tarikh") != str(datetime.now().date()):
                return {"GEMINI":0, "GROQ":0, "CLOUDFLARE":0, "tarikh": str(datetime.now().date())}
            return d
    except:
        return {"GEMINI":0, "GROQ":0, "CLOUDFLARE":0, "tarikh": str(datetime.now().date())}

def tambah_kuota(nama_api):
    k = load_kuota()
    k[nama_api] = k.get(nama_api, 0) + 1
    k["tarikh"] = str(datetime.now().date())
    with open(FAIL_KUOTA, "w") as f:
        json.dump(k, f)
    return k

def susun_api_sama_rata():
    # Susun ikut paling sikit guna dulu - memang sama rata
    k = load_kuota()
    senarai = [("GEMINI", k.get("GEMINI",0)), ("GROQ", k.get("GROQ",0)), ("CLOUDFLARE", k.get("CLOUDFLARE",0))]
    senarai.sort(key=lambda x: x[1])
    return [x[0] for x in senarai]

def load_otak():
    if not os.path.exists(FAIL_OTAK): return []
    try:
        with open(FAIL_OTAK, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, list) else []
    except: return []
def save_otak(d):
    with open(FAIL_OTAK, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
def bersih_teks(t):
    t = t.lower().strip()
    t = re.sub(r'[^a-z0-9\s]', '', t)
    return re.sub(r'\s+', ' ', t)
def cari_dalam_otak(q):
    otak = load_otak()
    if not otak: return None
    qb = bersih_teks(q)
    if not qb: return None
    for x in otak:
        if bersih_teks(x.get("soalan","")) == qb:
            return x.get("jawapan","")
    senarai = [bersih_teks(x.get("soalan","")) for x in otak]
    cutoff = 0.40 if len(qb) <= 10 else 0.55
    padan = difflib.get_close_matches(qb, senarai, n=1, cutoff=cutoff)
    if padan:
        for x in otak:
            if bersih_teks(x.get("soalan","")) == padan[0]:
                return x.get("jawapan","")
    for x in otak:
        s = bersih_teks(x.get("soalan",""))
        if s and (qb in s or s in qb) and len(qb) >= 3:
            return x.get("jawapan","")
    return None
def simpan_ke_otak(q, j):
    if len(q.strip()) < 2 or len(j.strip()) < 2: return
    if "API key" in j or "secrets" in j.lower(): return
    if j.startswith("SVG_CODE::"): return
    otak = load_otak()
    qb = bersih_teks(q)
    for x in otak:
        if bersih_teks(x.get("soalan","")) == qb:
            if len(j) > len(x.get("jawapan","")):
                x["jawapan"] = j
                save_otak(otak)
            return
    otak.append({"soalan": q.strip(), "jawapan": j.strip(), "masa": time.time()})
    if len(otak) > 5000: otak = otak[-5000:]
    save_otak(otak)

# ===== PELUKIS SVG =====
def lukis_svg(prompt):
    p = prompt.lower()
    head = '<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg" style="background:#FFF8E1;border-radius:16px">'
    end = '</svg>'
    if "kucing" in p or "cat" in p:
        body = '''
        <circle cx="150" cy="150" r="80" fill="#FFA726"/>
        <polygon points="90,100 70,30 130,70" fill="#FFA726"/>
        <polygon points="210,100 230,30 170,70" fill="#FFA726"/>
        <polygon points="95,85 85,50 115,70" fill="pink"/>
        <polygon points="205,85 215,50 185,70" fill="pink"/>
        <circle cx="120" cy="140" r="10" fill="black"/><circle cx="180" cy="140" r="10" fill="black"/>
        <circle cx="122" cy="138" r="3" fill="white"/><circle cx="182" cy="138" r="3" fill="white"/>
        <ellipse cx="150" cy="170" rx="12" ry="8" fill="pink"/>
        <path d="M140 185 Q150 200 160 185" stroke="black" fill="none" stroke-width="3"/>
        <line x1="60" y1="160" x2="110" y2="165" stroke="black" stroke-width="2"/>
        <line x1="60" y1="175" x2="110" y2="172" stroke="black" stroke-width="2"/>
        <line x1="240" y1="160" x2="190" y2="165" stroke="black" stroke-width="2"/>
        <line x1="240" y1="175" x2="190" y2="172" stroke="black" stroke-width="2"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Kucing by Hayden</text>
        '''
        return head + body + end, "kucing"
    if "rumah" in p or "house" in p:
        body = '''
        <rect x="70" y="130" width="160" height="110" fill="#FFCC80" stroke="#8D6E63" stroke-width="3"/>
        <polygon points="150,40 50,130 250,130" fill="#EF5350"/>
        <rect x="130" y="180" width="40" height="60" fill="#8D6E63"/><circle cx="145" cy="210" r="3" fill="yellow"/>
        <rect x="90" y="150" width="35" height="35" fill="#81D4FA" stroke="#333" stroke-width="2"/>
        <rect x="175" y="150" width="35" height="35" fill="#81D4FA" stroke="#333" stroke-width="2"/>
        <rect x="30" y="100" width="30" height="60" fill="#BDBDBD"/>
        <circle cx="250" cy="50" r="25" fill="#FFEB3B"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Rumah by Hayden</text>
        '''
        return head + body + end, "rumah"
    if "kereta" in p or "car" in p:
        body = '''
        <rect x="40" y="150" width="220" height="50" rx="20" fill="#42A5F5"/>
        <polygon points="80,150 110,110 190,110 220,150" fill="#42A5F5"/>
        <rect x="115" y="118" width="35" height="30" fill="#E3F2FD"/><rect x="155" y="118" width="35" height="30" fill="#E3F2FD"/>
        <circle cx="90" cy="200" r="28" fill="black"/><circle cx="90" cy="200" r="12" fill="#BDBDBD"/>
        <circle cx="210" cy="200" r="28" fill="black"/><circle cx="210" cy="200" r="12" fill="#BDBDBD"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Kereta by Hayden</text>
        '''
        return head + body + end, "kereta"
    if "bunga" in p or "flower" in p:
        body = '''
        <line x1="150" y1="240" x2="150" y2="140" stroke="green" stroke-width="6"/>
        <ellipse cx="120" cy="200" rx="25" ry="12" fill="green"/><ellipse cx="180" cy="200" rx="25" ry="12" fill="green"/>
        <circle cx="150" cy="100" r="18" fill="yellow"/>
        <circle cx="150" cy="60" r="20" fill="#F06292"/><circle cx="190" cy="100" r="20" fill="#F06292"/><circle cx="150" cy="140" r="20" fill="#F06292"/><circle cx="110" cy="100" r="20" fill="#F06292"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Bunga by Hayden</text>
        '''
        return head + body + end, "bunga"
    if "anjing" in p or "dog" in p:
        body = '''
        <circle cx="150" cy="150" r="75" fill="#BCAAA4"/>
        <ellipse cx="75" cy="130" rx="18" ry="35" fill="#8D6E63"/><ellipse cx="225" cy="130" rx="18" ry="35" fill="#8D6E63"/>
        <circle cx="125" cy="140" r="10" fill="black"/><circle cx="175" cy="140" r="10" fill="black"/>
        <ellipse cx="150" cy="175" rx="22" ry="16" fill="black"/><circle cx="150" cy="168" r="6" fill="pink"/>
        <path d="M135 195 Q150 210 165 195" stroke="black" fill="none" stroke-width="3"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Anjing by Hayden</text>
        '''
        return head + body + end, "anjing"
    if "robot" in p:
        body = '''
        <rect x="90" y="60" width="120" height="90" rx="20" fill="#90CAF9" stroke="#333" stroke-width="3"/>
        <circle cx="125" cy="100" r="12" fill="white"/><circle cx="125" cy="100" r="5" fill="black"/>
        <circle cx="175" cy="100" r="12" fill="white"/><circle cx="175" cy="100" r="5" fill="black"/>
        <rect x="135" y="125" width="30" height="8" rx="4" fill="#333"/>
        <line x1="150" y1="60" x2="150" y2="35" stroke="#333" stroke-width="4"/><circle cx="150" cy="30" r="10" fill="red"/>
        <rect x="110" y="160" width="80" height="70" rx="12" fill="#BDBDBD" stroke="#333" stroke-width="3"/>
        <text x="150" y="270" text-anchor="middle" font-size="18" font-weight="bold">Robot by Hayden</text>
        '''
        return head + body + end, "robot"
    warna = ["#FF7043","#42A5F5","#66BB6A","#AB47BC","#FFCA28","#26C6DA"]
    c = random.choice(warna)
    body = f'''
    <circle cx="150" cy="140" r="80" fill="{c}"/>
    <circle cx="120" cy="125" r="10" fill="black"/><circle cx="180" cy="125" r="10" fill="black"/>
    <path d="M120 170 Q150 195 180 170" stroke="black" fill="none" stroke-width="4"/>
    <text x="150" y="270" text-anchor="middle" font-size="16" font-weight="bold">Hayden Lukis: {prompt[:20]}</text>
    '''
    return head + body + end, "rawak"
def perlu_lukis(q):
    ql = q.lower()
    return any(k in ql for k in ["lukis", "lukiskan", "buat gambar", "draw", "gambar"])

# ===== WIKIPEDIA =====
def cari_wikipedia(q):
    try:
        qq = q.lower().strip()
        for buang in ["apa itu", "apa itu ", "siapa itu", "siapa", "apa maksud", "apa dia", "apa itu", "cerita pasal", "cerita tentang", "sejarah", "tentang", "apa", "siapa"]:
            if qq.startswith(buang):
                qq = qq[len(buang):].strip()
                break
        if len(qq) < 2: return None
        for lang in ["ms", "en"]:
            search_url = f"https://{lang}.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(qq)}&limit=1&namespace=0&format=json"
            req = urllib.request.Request(search_url, headers={"User-Agent": "HaydenAI/1.0"})
            with urllib.request.urlopen(req, timeout=10) as res:
                d = json.loads(res.read().decode())
                if not d[1]: continue
                tajuk = d[1][0]
            sum_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(tajuk)}"
            req2 = urllib.request.Request(sum_url, headers={"User-Agent": "HaydenAI/1.0"})
            with urllib.request.urlopen(req2, timeout=10) as res2:
                d2 = json.loads(res2.read().decode())
                ringkasan = d2.get("extract", "")
                if ringkasan and len(ringkasan) > 50:
                    ayat = ringkasan.split(". ")
                    pendek = ". ".join(ayat[:2])
                    if not pendek.endswith("."): pendek += "."
                    return f"{pendek}\n\n(Sumber: Wikipedia - {tajuk})"
        return None
    except: return None
def perlu_wikipedia(q):
    ql = q.lower()
    kata = ["apa itu", "siapa", "apa maksud", "apa dia", "sejarah", "tentang", "cerita pasal", "siapa itu", "di mana", "bila", "kenapa", "bagaimana", "apa itu"]
    return any(k in ql for k in kata)
# ===== BERITA =====
def cari_berita(q):
    try:
        ql = q.lower()
        if "berita" in ql and len(ql) < 20:
            keyword = "Malaysia"
        else:
            keyword = q.replace("berita", "").replace("terkini", "").replace("hari ni", "").replace("hari ini", "").replace("apa jadi", "").strip()
            if len(keyword) < 2: keyword = "Malaysia"
        url = f"https://news.google.com/rss/search?q={urllib.parse.quote(keyword)}&hl=ms&gl=MY&ceid=MY:ms"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as res:
            data = res.read()
        root = ET.fromstring(data)
        items = []
        for item in root.findall(".//item")[:5]:
            t = item.find("title")
            pub = item.find("pubDate")
            if t is not None and t.text:
                items.append(f"• {t.text.strip()} ({pub.text[:16] if pub is not None and pub.text else ''})")
        if not items: return None
        return f"Ni berita terkini pasal {keyword} 📰:\n\n" + "\n\n".join(items) + "\n\nNak aku cerita detail mana satu?"
    except: return None
def perlu_berita(q):
    ql = q.lower()
    kata = ["berita", "terkini", "news", "apa jadi", "viral", "semasa", "hari ni apa", "isu semasa"]
    return any(k in ql for k in kata)
def hayden_self_heal():
    for fail, deflt in [(FAIL_OTAK, []), (FAIL_KOD, {}), (FAIL_CHAT_GROUP, []), (FAIL_RECENTS, {}), (FAIL_KUOTA, {"GEMINI":0,"GROQ":0,"CLOUDFLARE":0,"tarikh":str(datetime.now().date())})]:
        if not os.path.exists(fail):
            with open(fail, "w", encoding="utf-8") as f: json.dump(deflt, f)
        else:
            try:
                with open(fail, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if type(d) != type(deflt): raise ValueError("rosak")
            except:
                try: os.rename(fail, f"{fail}.rosak-{int(time.time())}")
                except: pass
                with open(fail, "w", encoding="utf-8") as f: json.dump(deflt, f)
    try:
        otak = load_otak()
        bersih = [x for x in otak if isinstance(x, dict) and len(x.get("soalan","")) >= 2 and len(x.get("jawapan","")) >= 2]
        if len(bersih) != len(otak): save_otak(bersih)
    except: pass
try: hayden_self_heal()
except: pass
def load_kod():
    if not os.path.exists(FAIL_KOD): return {}
    try:
        with open(FAIL_KOD, "r") as f: return json.load(f)
    except: return {}
def save_kod(d):
    with open(FAIL_KOD, "w") as f: json.dump(d, f)
def buat_kod_baru(hari=14, jenis="BIASA"):
    prefix = "PREMIUM-" if jenis=="PREMIUM" else "HAYDEN-"
    kod = prefix + "".join(random.choice(string.ascii_uppercase+string.digits) for _ in range(4))
    semua = load_kod()
    semua[kod] = {"status":"BELUM GUNA","used_by":"","created":time.time(),"expiry":0,"hari":hari,"jenis":jenis}
    save_kod(semua)
    return kod
def check_user_aktif(nama):
    if nama.lower().strip() in ADMIN_NAMA: return True, 999
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by","").lower()==nama.lower().strip() and info.get("status")=="DAH GUNA":
            baki = (info.get("expiry",0)-time.time())/86400
            if baki > 0: return True, int(baki)+1
            else: info["status"]="DAH EXPIRED"; save_kod(semua)
    return False, 0
def get_jenis_user(nama):
    if nama.lower().strip() in ADMIN_NAMA: return "ADMIN"
    semua = load_kod()
    for kod, info in semua.items():
        if info.get("used_by","").lower()==nama.lower().strip() and info.get("status")=="DAH GUNA":
            return info.get("jenis","BIASA")
    return "BIASA"
def guna_kod(kod_input, nama):
    kod_input = kod_input.strip().upper()
    semua = load_kod()
    if kod_input not in semua: return False, "Kod tak wujud.", "BIASA"
    info = semua[kod_input]
    if info.get("status")=="DAH GUNA": return False, f"Kod ni DAH TERBAKAR! Dah guna oleh {info.get('used_by','')}. Beli kod baru.", "BIASA"
    if info.get("status")=="DAH EXPIRED": return False, "Kod dah expired.", "BIASA"
    hari = info.get("hari",14); jenis = info.get("jenis","BIASA")
    info["status"]="DAH GUNA"; info["used_by"]=nama.strip(); info["expiry"]=time.time()+(hari*86400)
    semua[kod_input]=info; save_kod(semua)
    return True, f"Ngam! Kod {jenis} aktif {hari} hari.", jenis
def load_chat_group():
    if not os.path.exists(FAIL_CHAT_GROUP): return []
    try:
        with open(FAIL_CHAT_GROUP, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, list) else []
    except: return []
def save_chat_group(c):
    with open(FAIL_CHAT_GROUP, "w", encoding="utf-8") as f: json.dump(c[-100:], f, ensure_ascii=False)
def load_topik_group():
    if not os.path.exists(FAIL_TOPIK_GROUP): return {"topik":""}
    try:
        with open(FAIL_TOPIK_GROUP, "r") as f: return json.load(f)
    except: return {"topik":""}
def save_topik_group(topik):
    with open(FAIL_TOPIK_GROUP, "w") as f: json.dump({"topik":topik}, f)
def load_recents(nama):
    if not os.path.exists(FAIL_RECENTS): return []
    try:
        with open(FAIL_RECENTS, "r", encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict): return d.get(nama.lower(), [])
            return []
    except: return []
def save_recents(nama, senarai):
    try:
        with open(FAIL_RECENTS, "r", encoding="utf-8") as f: d = json.load(f)
        if not isinstance(d, dict): d = {}
    except: d = {}
    d[nama.lower()] = senarai[-20:]
    with open(FAIL_RECENTS, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
def tambah_recent(nama, tajuk, chat_list):
    if not chat_list: return
    senarai = load_recents(nama)
    for s in senarai:
        if s.get("id") == st.session_state.chat_id:
            s["tajuk"] = tajuk; s["chat"] = chat_list; s["masa"] = time.time()
            save_recents(nama, senarai); return
    senarai.insert(0, {"id": st.session_state.chat_id, "tajuk": tajuk, "chat": chat_list, "masa": time.time()})
    save_recents(nama, senarai[:20])
def buat_tajuk_auto(msg_pertama):
    t = msg_pertama.strip()
    tajuk = " ".join(t.split()[:5])
    if len(tajuk) > 35: tajuk = tajuk[:35]
    return tajuk[0].upper() + tajuk[1:] if tajuk else "Chat Baru"
def simpan_cookie(nama, umur, hari=365, jenis="BIASA"):
    if not ADA_COOKIE: return
    try:
        exp = datetime.now()+timedelta(days=hari)
        cookie_mgr.set("hayden_nama", nama, expires_at=exp, key="set_nama")
        cookie_mgr.set("hayden_umur", str(int(umur)), expires_at=exp, key="set_umur")
        cookie_mgr.set("hayden_jenis", jenis, expires_at=exp, key="set_jenis")
    except: pass
def padam_cookie():
    if not ADA_COOKIE: return
    try:
        cookie_mgr.delete("hayden_nama"); cookie_mgr.delete("hayden_umur"); cookie_mgr.delete("hayden_jenis")
    except: pass
def papar_msg(msg_text):
    if isinstance(msg_text, str) and msg_text.startswith("SVG_CODE::"):
        try:
            svg_part = msg_text.split("SVG_CODE::")[1].split("||")[0]
            teks_part = msg_text.split("||")[1]
            st.markdown(svg_part, unsafe_allow_html=True)
            st.write(teks_part)
        except:
            st.write(msg_text)
    else:
        st.write(msg_text)
    return None
for k, v in [("profile_done", False), ("nama_pengguna", ""), ("umur_pengguna", 0), ("is_premium", False), ("is_admin", False), ("chat_biasa", []), ("login_nama", ""), ("login_umur", 0), ("cookie_dibaca", False), ("admin_mode", "PREMIUM"), ("mode_chat", "biasa"), ("chat_id", str(int(time.time()))), ("tajuk_chat", "Chat Baru")]: st.session_state.setdefault(k, v)
if st.session_state.is_premium:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#0000CC 0%, #3B00FF 40%, #7B00FF 75%, #B800FF 100%) !important;}[data-testid="stSidebar"]{background:#1400A0 !important;}[data-testid="stSidebar"] *{color:#FFD700 !important;} [data-testid="stChatMessage"]{background:rgba(0,0,0,0.35) !important; border-radius:15px !important; border:1px solid #FFD700 !important;} h1,h2,h3,p,span,div{color:#FFD700 !important;} [data-testid="stChatMessage"] p{color:#FFD700 !important;} input,textarea{color:#FFD700 !important; background-color:rgba(0,0,0,0.5) !important; caret-color:#FFD700 !important;} [data-testid="stChatInput"]{background-color:rgba(0,0,0,0.5) !important;} [data-testid="stChatInput"] *{color:#FFD700 !important;} input::placeholder,textarea::placeholder{color:rgba(255,215,0,0.6) !important;}</style>""", unsafe_allow_html=True)
    st.title("Hayden AI - PREMIUM 👑" if st.session_state.mode_chat=="biasa" else "Hayden AI - GROUP CHAT 💬")
else:
    st.markdown("""<style>[data-testid="stAppViewContainer"]{background: linear-gradient(135deg,#001AFF,#005CFF,#00C6FF) !important;}[data-testid="stSidebar"]{background:#0033CC !important;}[data-testid="stSidebar"] *{color:white !important;} [data-testid="stChatMessage"]{background:rgba(0,0,0,0.35) !important; border-radius:15px !important; border:1px solid white !important;} h1,h2,h3,p,span,div{color:white !important;} [data-testid="stChatMessage"] p{color:white !important;} input,textarea{color:white !important; background-color:rgba(0,0,0,0.4) !important; caret-color:white !important;} [data-testid="stChatInput"]{background-color:rgba(0,0,0,0.4) !important;} [data-testid="stChatInput"] *{color:white !important;} input::placeholder,textarea::placeholder{color:rgba(255,255,255,0.6) !important;}</style>""", unsafe_allow_html=True)
    st.title("Hayden AI - BIASA" if st.session_state.mode_chat=="biasa" else "Hayden AI - GROUP CHAT 💬")
if ADA_COOKIE and not st.session_state.profile_done and not st.session_state.cookie_dibaca:
    try:
        time.sleep(0.5)
        c_nama = cookie_mgr.get("hayden_nama"); c_umur = cookie_mgr.get("hayden_umur"); c_jenis = cookie_mgr.get("hayden_jenis")
        if c_nama and c_umur:
            aktif,baki = check_user_aktif(str(c_nama))
            if aktif:
                st.session_state.nama_pengguna=str(c_nama); st.session_state.umur_pengguna=int(float(str(c_umur)))
                st.session_state.is_admin = str(c_nama).lower() in ADMIN_NAMA
                st.session_state.is_premium = (str(c_jenis)=="PREMIUM") if st.session_state.is_admin else (str(c_jenis)=="PREMIUM" or get_jenis_user(str(c_nama))=="PREMIUM")
                st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; st.rerun()
            else:
                padam_cookie(); st.session_state.cookie_dibaca=True; st.session_state.login_nama=str(c_nama); st.session_state.login_umur=int(float(str(c_umur)))
        else: st.session_state.cookie_dibaca=True
    except: st.session_state.cookie_dibaca=True
if not st.session_state.profile_done:
    st.subheader("Hai, aku Hayden AI 👋")
    st.write("BIASA: RM1 Seminggu | PREMIUM 👑: RM5 Seminggu")
    st.write("### 1️⃣ Nama Kau")
    nama_in = st.text_input("Nama:", value=st.session_state.login_nama, placeholder="Contoh: Ali")
    st.write("### 2️⃣ Umur Kau")
    umur_in = st.number_input("Umur:", min_value=0, max_value=100, step=1, value=int(st.session_state.login_umur) if st.session_state.login_umur else 0)
    st.write("### 3️⃣ Kod Pembayaran")
    is_admin_nama = nama_in.strip().lower() in ADMIN_NAMA
    if is_admin_nama:
        st.success("✅ Selamat datang bos!")
        st.session_state.admin_mode = "PREMIUM"
    else:
        if nama_in.strip():
            aktif_c,baki_c = check_user_aktif(nama_in.strip())
            if aktif_c: st.success(f"✅ {nama_in.strip()} dah aktif lagi {baki_c} hari. Tak payah isi kod.")
            else: st.info("Isi kod baru kat bawah.")
    kod_in = st.text_input("Kod Pembayaran (kalau ada):", placeholder="Masukkan Kod...", type="password")
    if st.button("Mula Borak 🚀", use_container_width=True):
        nama_b = nama_in.strip(); kod_b = kod_in.strip()
        if len(nama_b)<2: st.error("Nama kena 2 huruf ke atas")
        elif umur_in<=0: st.error("Isi umur betul")
        elif umur_in<13: st.error("Kena 13 ke atas")
        elif nama_b.lower() in ADMIN_NAMA:
            if kod_b != ADMIN_KOD: st.error("Kod salah!")
            else:
                nak_premium = (st.session_state.admin_mode == "PREMIUM")
                st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in)
                st.session_state.is_admin=True; st.session_state.is_premium=nak_premium
                st.session_state.profile_done=True; st.session_state.cookie_dibaca=True
                simpan_cookie(nama_b,int(umur_in),365,"PREMIUM" if nak_premium else "BIASA")
                st.success("Selamat datang bos!"); time.sleep(0.5); st.rerun()
        else:
            aktif,baki_h = check_user_aktif(nama_b)
            if aktif:
                jenis_l = get_jenis_user(nama_b)
                st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in); st.session_state.is_admin=False; st.session_state.is_premium=(jenis_l=="PREMIUM"); st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; simpan_cookie(nama_b,int(umur_in),baki_h,jenis_l); st.success(f"Selamat datang balik {nama_b}! Aktif lagi {baki_h} hari."); time.sleep(0.5); st.rerun()
            else:
                if not kod_b: st.error("Kod kau dah habis / belum aktif. Isi Kod Pembayaran baru.")
                else:
                    ok,msg,jenis_b = guna_kod(kod_b, nama_b)
                    if ok:
                        st.session_state.nama_pengguna=nama_b; st.session_state.umur_pengguna=int(umur_in); st.session_state.is_admin=False; st.session_state.is_premium=(jenis_b=="PREMIUM"); st.session_state.profile_done=True; st.session_state.cookie_dibaca=True; simpan_cookie(nama_b,int(umur_in),14,jenis_b); st.success(msg); time.sleep(0.5); st.rerun()
                    else: st.error(msg)
    st.write("Tak ada kod? Chat Adam / Acap.")
    st.stop()
if st.session_state.nama_pengguna.lower() not in ADMIN_NAMA:
    aktif2,_ = check_user_aktif(st.session_state.nama_pengguna)
    if not aktif2:
        st.error("Tempoh kau dah habis! Isi Kod Baru kat bawah.")
        kod_baru = st.text_input("Kod Baru:", placeholder="Masukkan Kod...", type="password")
        if st.button("Aktifkan Kod Baru"):
            ok,msg,jenis_b = guna_kod(kod_baru, st.session_state.nama_pengguna)
            if ok:
                st.session_state.is_premium=(jenis_b=="PREMIUM"); simpan_cookie(st.session_state.nama_pengguna, st.session_state.umur_pengguna,14,jenis_b); st.success(msg); st.rerun()
            else: st.error(msg)
        st.stop()
IS_ADMIN = st.session_state.get("is_admin", False) or st.session_state.nama_pengguna.lower().strip() in ADMIN_NAMA
if st.session_state.mode_chat=="group":
    st.caption(f"💬 GROUP CHAT | Adam + Acap + Hayden | Otak: {len(load_otak())} soalan")
elif IS_ADMIN:
    st.caption(f"🔒 ADMIN {st.session_state.nama_pengguna} | Mode: {'PREMIUM 👑' if st.session_state.is_premium else 'BIASA'} | Otak: {len(load_otak())} soalan")
else:
    st.caption(f"👑 PREMIUM | Kau: {st.session_state.nama_pengguna} | Otak: {len(load_otak())} soalan" if st.session_state.is_premium else f"BIASA | Kau: {st.session_state.nama_pengguna} | Otak: {len(load_otak())} soalan")
try:
    GEMINI_BIASA = str(st.secrets.get("GEMINI_API_KEY","")).strip()
    GEMINI_PREMIUM = str(st.secrets.get("GEMINI_API_KEY2","")).strip()
    GROQ_KEYS = [str(st.secrets.get(k,"")).strip() for k in ["GROQ_API_KEY","GROQ_API_KEY2"] if len(str(st.secrets.get(k,"")).strip())>10]
    CF_ACCOUNT = str(st.secrets.get("CLOUDFLARE_ACCOUNT_ID","")).strip()
    CF_TOKEN = str(st.secrets.get("CLOUDFLARE_API_TOKEN","")).strip()
except:
    GEMINI_BIASA=""; GEMINI_PREMIUM=""; GROQ_KEYS=[]; CF_ACCOUNT=""; CF_TOKEN=""
def buat_prompt(q, mode="biasa"):
    base = f"Kau Hayden AI, AI Malaysia. Pengguna {st.session_state.nama_pengguna} umur {st.session_state.umur_pengguna}. "
    if mode=="group":
        tg = load_topik_group()
        base += f"Ini GROUP CHAT Adam + Acap + Hayden. Topik group: {tg.get('topik','')}. Jawab macam dalam group, mesra, panggil Adam bos, Acap assistant. "
    else:
        base += "Jawab Melayu rojak mesra, pendek. "
    base += "Jangan bagi API key / secrets. Kalau tanya siapa cipta kau, jawab: Aku dicipta oleh bos aku, Adam. Assistant dia Acap. Soalan: " + q
    return base
def tanya_gemini(q, key, mode="biasa"):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
        body = {"contents":[{"parts":[{"text": buat_prompt(q, mode)}]}]}
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d = json.loads(res.read().decode())
            return d["candidates"][0]["content"]["parts"][0]["text"]
    except: return None
def tanya_groq(q, mode="biasa"):
    for key in GROQ_KEYS:
        try:
            url="https://api.groq.com/openai/v1/chat/completions"
            body={"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":buat_prompt(q, mode)}],"temperature":0.7}
            req=urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as res:
                d=json.loads(res.read().decode()); return d["choices"][0]["message"]["content"]
        except: continue
    return None
def tanya_cf(q, mode="biasa"):
    if not CF_ACCOUNT or not CF_TOKEN: return None
    try:
        url=f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast"
        body={"messages":[{"role":"user","content":buat_prompt(q, mode)}]}
        req=urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Authorization":f"Bearer {CF_TOKEN}"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as res:
            d=json.loads(res.read().decode()); return d["result"]["response"]
    except: return None

# ===== TANYA HAYDEN - KUOTA SAMA RATA =====
def tanya_hayden(q, mode="biasa"):
    for cubaan in range(3):
        try:
            if perlu_lukis(q):
                p = q.lower().replace("lukis","").replace("lukiskan","").replace("buat gambar","").replace("draw","").replace("gambar","").strip()
                if not p: p = "kucing"
                svg, jenis = lukis_svg(p)
                jawapan_svg = f"SVG_CODE::{svg}||Siap bos! Ni **{jenis}** 🎨"
                return jawapan_svg, "PELUKIS 🎨 - Hayden Sendiri (SVG)"
            if mode=="biasa":
                j = cari_dalam_otak(q)
                if j: return j, "OTAK HAYDEN 🧠"
            if perlu_berita(q):
                j = cari_berita(q)
                if j:
                    if mode=="biasa": simpan_ke_otak(q, j)
                    return j, "BERITA 📰"
            if perlu_wikipedia(q):
                j = cari_wikipedia(q)
                if j:
                    if mode=="biasa": simpan_ke_otak(q, j)
                    return j, "WIKIPEDIA 📚"

            # === KUOTA SAMA RATA START ===
            # Ambik susunan ikut siapa paling sikit guna hari ni
            susunan = susun_api_sama_rata()
            # Untuk BIASA, Cloudflare tetap boleh guna, tapi kalau nak jimat, boleh skip CF untuk biasa
            # Sekarang kita bagi semua sama rata untuk semua user
            for api_name in susunan:
                if api_name == "GEMINI":
                    keys = []
                    if st.session_state.is_premium or mode=="group":
                        if GEMINI_PREMIUM: keys.append(GEMINI_PREMIUM)
                        if GEMINI_BIASA: keys.append(GEMINI_BIASA)
                    else:
                        if GEMINI_BIASA: keys.append(GEMINI_BIASA)
                    for k in keys:
                        j = tanya_gemini(q, k, mode)
                        if j:
                            tambah_kuota("GEMINI")
                            if mode=="biasa": simpan_ke_otak(q, j)
                            return j, f"GEMINI ⚖️ Kuota sama rata"
                elif api_name == "GROQ":
                    j = tanya_groq(q, mode)
                    if j:
                        tambah_kuota("GROQ")
                        if mode=="biasa": simpan_ke_otak(q, j)
                        return j, "GROQ ⚖️ Kuota sama rata"
                elif api_name == "CLOUDFLARE":
                    j = tanya_cf(q, mode)
                    if j:
                        tambah_kuota("CLOUDFLARE")
                        if mode=="biasa": simpan_ke_otak(q, j)
                        return j, "CLOUDFLARE ⚖️ Kuota sama rata"
            # === KUOTA SAMA RATA END ===

            if mode=="biasa":
                j2 = cari_dalam_otak(q)
                if j2: return j2, "OTAK HAYDEN 🧠"
            return "Semua API habis. Cuba lagi esok.", "GAGAL"
        except Exception as e:
            print(f"Hayden crash {cubaan+1}:", e)
            hayden_self_heal(); time.sleep(1); continue
    return "Hayden pening sikit, dia tengah betulkan diri dia. Cuba tanya lagi.", "SELF-HEAL"

st.sidebar.title("Hayden AI")
st.sidebar.write(f"Kau: {st.session_state.nama_pengguna}")
# Papar Kuota Sama Rata kat sidebar
kuota_now = load_kuota()
st.sidebar.write(f"### ⚖️ Kuota Hari Ni (Sama Rata)")
st.sidebar.write(f"GEMINI: {kuota_now.get('GEMINI',0)} | GROQ: {kuota_now.get('GROQ',0)} | CF: {kuota_now.get('CLOUDFLARE',0)}")
st.sidebar.write("### Projects")
st.sidebar.write("No projects")
if st.sidebar.button("➕ Chat Baru", use_container_width=True):
    st.session_state.chat_biasa = []; st.session_state.chat_id = str(int(time.time())); st.session_state.tajuk_chat = "Chat Baru"; st.session_state.mode_chat = "biasa"; st.rerun()
st.sidebar.write("### Recents")
recents_saya = load_recents(st.session_state.nama_pengguna)
if not recents_saya:
    st.sidebar.write("Belum ada chat lagi. Borak la dulu.")
else:
    for r in recents_saya[:10]:
        tajuk_papar = r.get("tajuk","Chat Baru")
        label = f"• {tajuk_papar}" if r.get("id") != st.session_state.chat_id else f"▶ {tajuk_papar}"
        if st.sidebar.button(label, key=f"recent_{r.get('id')}"):
            st.session_state.chat_biasa = r.get("chat", []); st.session_state.chat_id = r.get("id"); st.session_state.tajuk_chat = tajuk_papar; st.session_state.mode_chat = "biasa"; st.rerun()
st.sidebar.write("---")
st.sidebar.write(f"🧠 Otak: {len(load_otak())} soalan | 📚 Wikipedia | 📰 Berita | 🎨 Lukis SVG")
if IS_ADMIN:
    st.sidebar.write("---")
    st.sidebar.write("### 🔒 ADMIN")
    st.sidebar.write(f"Mode Admin: {st.session_state.admin_mode}")
    if st.sidebar.button("Tukar Mode Admin"):
        st.session_state.admin_mode = "BIASA" if st.session_state.admin_mode=="PREMIUM" else "PREMIUM"
        st.session_state.is_premium = (st.session_state.admin_mode=="PREMIUM")
        st.rerun()
    if st.sidebar.button("Buat Kod BIASA"):
        st.sidebar.success(f"Kod: {buat_kod_baru(14, 'BIASA')}")
    if st.sidebar.button("Buat Kod PREMIUM 👑"):
        st.sidebar.success(f"Kod: {buat_kod_baru(14, 'PREMIUM')}")
    if st.sidebar.button("Masuk Group Chat 💬"):
        st.session_state.mode_chat = "group"; st.rerun()
    if st.sidebar.button("Keluar Group Chat"):
        st.session_state.mode_chat = "biasa"; st.rerun()
    if st.sidebar.button("Reset Kuota Hari Ni"):
        with open(FAIL_KUOTA, "w") as f:
            json.dump({"GEMINI":0,"GROQ":0,"CLOUDFLARE":0,"tarikh":str(datetime.now().date())}, f)
        st.rerun()
if st.session_state.mode_chat == "group":
    st.subheader("GROUP CHAT - Adam + Acap + Hayden")
    topik_now = load_topik_group().get("topik","")
    topik_baru = st.text_input("Topik Group:", value=topik_now)
    if st.button("Set Topik"):
        save_topik_group(topik_baru); st.rerun()
    chats = load_chat_group()
    for c in chats:
        with st.chat_message(c.get("role","user")):
            if c.get("role")=="assistant":
                papar_msg(c.get("msg",""))
            else:
                st.write(f"**{c.get('nama','')}**: {c.get('msg','')}")
            if c.get("sumber"): st.caption(f"Sumber: {c.get('sumber')}")
    msg_g = st.chat_input("Tulis dalam group...")
    if msg_g:
        chats.append({"role":"user","nama":st.session_state.nama_pengguna,"msg":msg_g})
        save_chat_group(chats)
        jawapan, sumber = tanya_hayden(msg_g, "group")
        chats.append({"role":"assistant","nama":"Hayden","msg":jawapan,"sumber":sumber})
        save_chat_group(chats)
        st.rerun()
else:
    st.subheader(st.session_state.tajuk_chat)
    for c in st.session_state.chat_biasa:
        with st.chat_message(c.get("role","user")):
            if c.get("role")=="assistant":
                papar_msg(c.get("msg",""))
            else:
                st.write(c.get("msg",""))
            if c.get("role")=="assistant" and c.get("sumber"): st.caption(f"Sumber: {c.get('sumber')}")
    msg_b = st.chat_input("Tanya Hayden... Cuba: lukis kucing")
    if msg_b:
        if not st.session_state.chat_biasa:
            st.session_state.tajuk_chat = buat_tajuk_auto(msg_b)
        st.session_state.chat_biasa.append({"role":"user","msg":msg_b})
        jawapan, sumber = tanya_hayden(msg_b, "biasa")
        st.session_state.chat_biasa.append({"role":"assistant","msg":jawapan,"sumber":sumber})
        tambah_recent(st.session_state.nama_pengguna, st.session_state.tajuk_chat, st.session_state.chat_biasa)
        st.rerun()
