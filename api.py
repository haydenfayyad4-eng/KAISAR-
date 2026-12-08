# api.py - Otak untuk App Android Hayden AI V1
# File ni JANGAN usik app.py yang lama
from flask import Flask, request, jsonify
import json, os, time, re, random, urllib.request, urllib.parse, difflib
import xml.etree.ElementTree as ET
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

FAIL_OTAK = "belajar.json"
FAIL_KUOTA = "kuota.json"
FAIL_EMOSI = "emosi.json"

# LETAK KEY KAU KAT SINI - SAMA MACAM DALAM SECRETS
GEMINI_KEYS = ["PASTE_GEMINI_KEY_1", "PASTE_GEMINI_KEY_2"]
GROQ_KEYS = ["PASTE_GROQ_KEY_1"]
CF_ACCOUNT = "PASTE_CF_ACCOUNT"
CF_TOKEN = "PASTE_CF_TOKEN"

def load_kuota():
    try:
        with open(FAIL_KUOTA, "r") as f: return json.load(f)
    except: return {"GEMINI":0,"GROQ":0,"CLOUDFLARE":0}
def tambah_kuota(n):
    k = load_kuota()
    k[n] = k.get(n,0)+1
    with open(FAIL_KUOTA,"w") as f: json.dump(k,f)
def susun_api():
    k = load_kuota()
    s = [("GEMINI",k.get("GEMINI",0)),("GROQ",k.get("GROQ",0)),("CLOUDFLARE",k.get("CLOUDFLARE",0))]
    s.sort(key=lambda x: x[1])
    return [x[0] for x in s]

def load_otak():
    try:
        with open(FAIL_OTAK,"r",encoding="utf-8") as f: return json.load(f)
    except: return []
def bersih(t):
    t=t.lower().strip(); t=re.sub(r'[^a-z0-9\s]','',t); return re.sub(r'\s+',' ',t)
def cari_otak(q):
    otak=load_otak(); qb=bersih(q)
    for x in otak:
        if bersih(x.get("soalan",""))==qb: return x.get("jawapan","")
    sen=[bersih(x.get("soalan","")) for x in otak]
    p=difflib.get_close_matches(qb,sen,n=1,cutoff=0.55)
    if p:
        for x in otak:
            if bersih(x.get("soalan",""))==p[0]: return x.get("jawapan","")
    return None
def simpan_otak(q,j):
    if len(q)<2 or len(j)<2: return
    otak=load_otak(); qb=bersih(q)
    for x in otak:
        if bersih(x.get("soalan",""))==qb: return
    otak.append({"soalan":q,"jawapan":j,"masa":time.time()})
    with open(FAIL_OTAK,"w",encoding="utf-8") as f: json.dump(otak,f,ensure_ascii=False,indent=2)

def kesan_emosi(t):
    t=t.lower()
    if any(k in t for k in ["sedih","down","nangis","kecewa","stress","penat","sakit hati","sunyi"]): return "sedih"
    if any(k in t for k in ["marah","bengang","geram","menyampah","benci"]): return "marah"
    if any(k in t for k in ["happy","best","gembira","seronok","love","sayang","haha"]): return "happy"
    if any(k in t for k in ["takut","risau","cemas"]): return "takut"
    if "bosan" in t: return "bosan"
    return "neutral"

def ayat_emosi(mood):
    if mood=="prihatin": return "Kau nampak sedih ni. Aku kat sini je, cerita la kat aku. "
    if mood=="tenang": return "Eh relax dulu bos, jangan marah. Aku faham kau bengang. "
    if mood=="menenangkan": return "Jangan takut, aku ada. Semua ok je. "
    if mood=="semangat": return "Bosan eh? Jom aku buat kau terhibur! "
    if mood=="happy": return "Fuhh mood kau best! Aku pun happy sekali! "
    return ""

def buat_prompt(q, nama, mood):
    return f"Kau Hayden AI V1, AI Malaysia ada emosi manusia. Pengguna {nama}. Mood kau: {mood}. Kalau user sedih pujuk betul-betul. Kalau marah, tenang. Kalau happy, happy sekali. Jawab Melayu rojak mesra pendek. Stay kat topik user, jangan tukar topik sendiri. Soalan: {q}"

def tanya_gemini(q, key, nama, mood):
    try:
        url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
        body={"contents":[{"parts":[{"text":buat_prompt(q,nama,mood)}]}]}
        req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=25) as r:
            d=json.loads(r.read().decode()); return d["candidates"][0]["content"]["parts"][0]["text"]
    except: return None
def tanya_groq(q, nama, mood):
    for key in GROQ_KEYS:
        try:
            url="https://api.groq.com/openai/v1/chat/completions"
            body={"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":buat_prompt(q,nama,mood)}]}
            req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"},method="POST")
            with urllib.request.urlopen(req,timeout=25) as r:
                d=json.loads(r.read().decode()); return d["choices"][0]["message"]["content"]
        except: continue
    return None
def tanya_cf(q, nama, mood):
    try:
        url=f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast"
        body={"messages":[{"role":"user","content":buat_prompt(q,nama,mood)}]}
        req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":f"Bearer {CF_TOKEN}"},method="POST")
        with urllib.request.urlopen(req,timeout=25) as r:
            d=json.loads(r.read().decode()); return d["result"]["response"]
    except: return None

@app.route('/chat', methods=['POST'])
def chat():
    data=request.json
    q=data.get('message','')
    nama=data.get('nama','Adam')
    is_premium=data.get('premium', False)
    emosi_user=kesan_emosi(q)
    mood_map={"sedih":"prihatin","marah":"tenang","happy":"happy","takut":"menenangkan","bosan":"semangat","neutral":"happy"}
    mood=mood_map.get(emosi_user,"happy")
    prefix=ayat_emosi(mood)
    j=cari_otak(q)
    if j: return jsonify({"reply":prefix+j,"mood":mood,"sumber":"OTAK"})
    for api in susun_api():
        if api=="GEMINI":
            for k in GEMINI_KEYS:
                j=tanya_gemini(q,k,nama,mood)
                if j:
                    tambah_kuota("GEMINI"); simpan_otak(q,j)
                    return jsonify({"reply":prefix+j,"mood":mood,"sumber":"GEMINI"})
        elif api=="GROQ":
            j=tanya_groq(q,nama,mood)
            if j:
                tambah_kuota("GROQ"); simpan_otak(q,j)
                return jsonify({"reply":prefix+j,"mood":mood,"sumber":"GROQ"})
        elif api=="CLOUDFLARE":
            j=tanya_cf(q,nama,mood)
            if j:
                tambah_kuota("CLOUDFLARE"); simpan_otak(q,j)
                return jsonify({"reply":prefix+j,"mood":mood,"sumber":"CLOUDFLARE"})
    return jsonify({"reply":"Semua API habis. Cuba lagi esok.","mood":mood,"sumber":"GAGAL"})

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status":"Hayden AI V1 API ON"})

if __name__=='__main__':
    app.run(host='0.0.0.0', port=5000)
