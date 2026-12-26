import os, re, urllib.request, urllib.parse

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

PRODUCTS = [
    ("Afnan 9PM", 110),
    ("Afnan 9PM Rebel", 110),
    ("Lattafa His Confession", 90),
    ("Lattafa Asad", 85),
    ("Lattafa Yara", 80),
    ("Lattafa Khamrah", 95),
    ("Armaf Club de Nuit Intense Man", 110),
    ("Ard Al Zaafaran Jazab Gold", 70),
    ("Ard Al Zaafaran Dirham", 70),
    ("Layali Caramel Essence", 70),
    ("Rayhaan Crimson", 120),
    ("Rayhaan Elixir", 120),
]

SHOPS = [
    ("Notino", "https://www.notino.pl/search.asp?exps={}"),
    ("Brasty", "https://www.brasty.pl/szukaj/?q={}"),
    ("eZebra", "https://www.ezebra.pl/szukaj?controller=search&s={}"),
    ("Makeup.pl", "https://makeup.pl/search/?q={}"),
    ("Drogerie Natura", "https://www.drogerienatura.pl/szukaj?query={}"),
    ("Hebe", "https://www.hebe.pl/search?q={}"),
    ("Douglas", "https://www.douglas.pl/pl/search?query={}"),
    ("Sephora", "https://www.sephora.pl/search?q={}"),
]

def telegram(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, timeout=20)

def ceny(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    znalezione = []
    for m in re.findall(r"(\d{2,3})[,.](\d{2})\s*zł", html):
        cena = float(m[0] + "." + m[1])
        if 45 <= cena <= 250:
            znalezione.append(cena)
    return min(znalezione) if znalezione else None

alerty = []

for nazwa, prog in PRODUCTS:
    for sklep, wzor in SHOPS:
        url = wzor.format(urllib.parse.quote_plus(nazwa))
        try:
            cena = ceny(url)
        except Exception as e:
            print(nazwa, sklep, "blad", e)
            continue
        print(nazwa, "|", sklep, "|", cena, "| prog", prog)
        if cena and cena < prog:
            alerty.append(f"🔥 {nazwa}\n{cena:.2f} zł w {sklep} (prog {prog} zł)\n{url}")

if alerty:
    telegram("\n\n".join(alerty))
    print("Wyslano alertow:", len(alerty))
else:
    print("Brak cen ponizej progu") os, json, re, urllib.request

TOKEN = "".join(os.environ["TELEGRAM_TOKEN"].split())
CHAT_ID = "".join(os.environ["TELEGRAM_CHAT_ID"].split())
def send(text):
    data = json.dumps({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)

def price(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    found = []
    for m in re.finditer(r'"price"\s*:\s*"?(\d+[.,]\d{2})', html):
        found.append(float(m.group(1).replace(",", ".")))
    for m in re.finditer(r'(\d{2,3})[.,](\d{2})\s*zł', html):
        found.append(float(m.group(1) + "." + m.group(2)))
    found = [p for p in found if 20 < p < 1000]
    return min(found) if found else None

try:
    items = json.load(open("config.json", encoding="utf-8"))
except Exception:
    items = []

if not items:
    send("✅ Monitor Perfum działa. Telegram podłączony poprawnie.")
else:
    for it in items:
        try:
            p = price(it["url"])
            print(it["name"], p)
            if p and p <= it["max_price"]:
                send(f"🔥 PROMKA\n{it['name']}\nCena: {p:.2f} zł\nLimit: {it['max_price']} zł\n{it['url']}")
        except Exception as e:
            print("BŁĄD", it.get("name"), e)
