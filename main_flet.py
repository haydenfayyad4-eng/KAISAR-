import flet as ft
import json, os, re, difflib, urllib.request, urllib.parse

def bersih(t):
    t = t.lower().strip()
    t = re.sub(r'[^a-z0-9\s]', '', t)
    return re.sub(r'\s+', ' ', t)

def load_otak():
    if not os.path.exists("belajar.json"):
        return []
    try:
        with open("belajar.json", "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, list) else []
    except:
        return []

def cari_otak(q):
    otak = load_otak()
    qb = bersih(q)
    for x in otak:
        if bersih(x.get("soalan","")) == qb:
            return x.get("jawapan","")
    senarai = [bersih(x.get("soalan","")) for x in otak]
    p = difflib.get_close_matches(qb, senarai, n=1, cutoff=0.55)
    if p:
        for x in otak:
            if bersih(x.get("soalan","")) == p[0]:
                return x.get("jawapan","")
    return None

def cari_wiki(q):
    try:
        qq = q.lower().replace("apa itu","").replace("siapa","").strip()
        url = f"https://ms.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(qq)}"
        req = urllib.request.Request(url, headers={"User-Agent": "HaydenAI/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
            s = d.get("extract","")
            if len(s) > 50:
                return s[:500] + "\n\n(Sumber: Wikipedia)"
    except:
        return None
    return None

def main(page: ft.Page):
    page.title = "Hayden AI"
    page.theme_mode = ft.ThemeMode.DARK
    chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)

    def hantar(e):
        q = kotak.value.strip()
        if not q:
            return
        chat.controls.append(ft.Text(f"Kau: {q}", size=16, weight=ft.FontWeight.BOLD))
        kotak.value = ""
        page.update()
        j = cari_otak(q)
        if not j and ("apa itu" in q.lower() or "siapa" in q.lower()):
            j = cari_wiki(q)
        if not j:
            if "kucing" in q.lower():
                j = "Meow! 🐱"
            elif "hi" in q.lower() or "hello" in q.lower():
                j = "Hi! Aku Hayden AI."
            else:
                j = "Aku tak tahu lagi. Ajar aku?"
        chat.controls.append(ft.Text(f"Hayden AI: {j}", size=16))
        page.update()

    kotak = ft.TextField(hint_text="Tanya Hayden AI...", expand=True, on_submit=hantar)
    page.add(
        ft.Text("Hayden AI 👑", size=28, weight=ft.FontWeight.BOLD),
        chat,
        ft.Row([kotak, ft.ElevatedButton("Hantar", on_click=hantar)])
    )

ft.app(target=main)

