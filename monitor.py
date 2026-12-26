import os, re, urllib.request, urllib.parse

TOKEN = "".join(os.environ["TELEGRAM_TOKEN"].split())
CHAT = "".join(os.environ["TELEGRAM_CHAT_ID"].split())

PRODUCTS = [
    ("Afnan 9PM", 85),
    ("Afnan 9PM Rebel", 85),
    ("Lattafa His Confession", 65),
    ("Lattafa Asad", 55),
    ("Lattafa Yara", 40),
    ("Lattafa Khamrah", 70),
    ("Armaf Club de Nuit Intense Man", 75),
    ("Ard Al Zaafaran Jazab Gold", 45),
    ("Ard Al Zaafaran Dirham", 40),
    ("Layali Caramel Essence", 45),
    ("Rayhaan Crimson", 85),
    ("Rayhaan Elixir", 85),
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

def ceny(url, nazwa):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    zle = ["mini", "woman", "spray", "probka", "próbka", "tester", "10 ml", "10ml", "30 ml", "30ml", "body mist", "odlewka"]
    znalezione = []
    for m in re.finditer(r"(\d{2,3})[,.](\d{2})\s*zł", html):
        kontekst = html[max(0, m.start()-600):m.end()+100].lower()
        dobre = ["100 ml", "100ml", "105 ml", "105ml", "90 ml", "85 ml", "75 ml"]
        if any(z in kontekst for z in zle):
            continue
        if not any(d in kontekst for d in dobre):
            continue
        if nazwa.lower().split()[-1] not in kontekst:
            continue
        cena = float(m.group(1) + "." + m.group(2))
        if 45 <= cena <= 250:
            znalezione.append(cena) 
    return min(znalezione) if znalezione else None
alerty = []

for nazwa, prog in PRODUCTS:
    for sklep, wzor in SHOPS:
        url = wzor.format(urllib.parse.quote_plus(nazwa))
        try:
            cena = ceny(url,nazwa)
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
    print("Brak cen ponizej progu")
