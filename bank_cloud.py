import json
from datetime import datetime
from pathlib import Path

STAWKI = {1: 4, 2: 18, 3: 15, 4: 0, 5: 7, 6: 11, 7: 9, 8: 14}
JSON_FILE = Path("ksiega.json")
TXT_FILE = Path("BUDZET.txt")

dane = json.loads(JSON_FILE.read_text(encoding="utf-8"))
konta = dane["konta"] if "konta" in dane else dane.setdefault("konto", {})

for d in dane["domy"]:
    if d["kto"] in konta:
        konta[d["kto"]] += STAWKI.get(d["sektor"], 0)

JSON_FILE.write_text(json.dumps(dane, ensure_ascii=False, indent=2), encoding="utf-8")
linie = [f"Aktualizacja: {datetime.now():%Y-%m-%d %H:%M:%S}", "", "KONTA:"]
for k, v in konta.items():
    linie.append(f"- {k}: {v} tys. G")
linie += ["", "DOMY:"]
for d in dane["domy"]:
    linie.append(f"- Sektor {d['sektor']} (+{STAWKI.get(d['sektor'], 0)}/h): {d['nazwa']} ({d['kto']})")
TXT_FILE.write_text("\n".join(linie) + "\n", encoding="utf-8")

