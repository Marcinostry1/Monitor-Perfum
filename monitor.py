import os, json, re, urllib.request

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
