import json
from datetime import datetime, timezone
from pathlib import Path

STAWKI = {1: 4, 2: 18, 3: 15, 4: 0, 5: 7, 6: 11, 7: 9, 8: 14}
JSON_FILE = Path("ksiega.json")
MAGAZYNY_FILE = Path("magazyny.json")
TXT_FILE = Path("BUDZET.txt")

TYPY_MAGAZYNOW = {
    "portowy_cargo": {
        "start_tys_h": 16,
        "wzrost_24h_tys_h": 2,
        "max_tys_h": 30,
        "oplata_pct": 10,
    },
    "lotniskowy_cargo": {
        "start_tys_h": 26,
        "wzrost_24h_tys_h": 4,
        "max_tys_h": 48,
        "oplata_pct": 10,
    },
}

dane = json.loads(JSON_FILE.read_text(encoding="utf-8"))
konta = dane["konta"] if "konta" in dane else dane.setdefault("konto", {})

for d in dane["domy"]:
    if d["kto"] in konta:
        konta[d["kto"]] += STAWKI.get(d["sektor"], 0)

now = datetime.now(timezone.utc)
magazyny = (
    json.loads(MAGAZYNY_FILE.read_text(encoding="utf-8"))
    if MAGAZYNY_FILE.exists()
    else []
)

zysk_magazynow = {}
for m in magazyny:
    cfg = TYPY_MAGAZYNOW.get(m["typ"])
    if not cfg:
        continue

    kupiony = datetime.fromisoformat(m["kupiony_utc"])
    dni = max(0, int((now - kupiony).total_seconds() // 86400))
    stawka_brutto = min(cfg["max_tys_h"], cfg["start_tys_h"] + dni * cfg["wzrost_24h_tys_h"])
    oplata = stawka_brutto * (cfg["oplata_pct"] / 100)
    netto = stawka_brutto - oplata

    bufor = float(m.get("bufor_tys_g", 0.0)) + netto
    wyplata = int(bufor)
    m["bufor_tys_g"] = round(bufor - wyplata, 4)
    m["aktualna_stawka_tys_h"] = stawka_brutto

    wlasciciel = m["kto"]
    konta.setdefault(wlasciciel, 0)
    konta[wlasciciel] += wyplata
    zysk_magazynow[wlasciciel] = zysk_magazynow.get(wlasciciel, 0) + wyplata

JSON_FILE.write_text(json.dumps(dane, ensure_ascii=False, indent=2), encoding="utf-8")
MAGAZYNY_FILE.write_text(json.dumps(magazyny, ensure_ascii=False, indent=2), encoding="utf-8")

linie = [f"Aktualizacja: {datetime.now():%Y-%m-%d %H:%M:%S}", "", "KONTA:"]
for k, v in konta.items():
    linie.append(f"- {k}: {v} tys. G")

linie += ["", "DOMY:"]
for d in dane["domy"]:
    linie.append(f"- Sektor {d['sektor']} (+{STAWKI.get(d['sektor'], 0)}/h): {d['nazwa']} ({d['kto']})")

if magazyny:
    linie += ["", "MAGAZYNY:"]
    for m in magazyny:
        cfg = TYPY_MAGAZYNOW.get(m["typ"])
        if not cfg:
            linie.append(f"- {m['nazwa']} ({m['typ']}, {m['kto']}): brak konfiguracji typu")
            continue
        stawka = m.get("aktualna_stawka_tys_h", cfg["start_tys_h"])
        linie.append(
            f"- {m['nazwa']} ({m['typ']}, {m['kto']}): {stawka}/h brutto, -{cfg['oplata_pct']}% opłaty"
        )

TXT_FILE.write_text("\n".join(linie) + "\n", encoding="utf-8")

