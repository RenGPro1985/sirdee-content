"""Build the 12MN 'Good Vibes' schedule (Dec 20 2026 - Dec 31 2027): vibes.json for render_vibes.py + MN rows for sirdee_2027.csv."""
import csv, datetime as dt, io, json, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "content")
def bank(n): return [l.split("|") for l in open(os.path.join(C, f"vibes_{n}.txt"), encoding="utf-8").read().splitlines() if "|" in l]
THEMES = [("encourage", "12MN Good Vibes"), ("selfcare", "Self-Care Check"), ("gratitude", "Salamat Sa'yo"),
          ("okay", "Okay Lang 'Yan"), ("hope", "May Pag-asa"), ("light", "Puyat Good Vibes"), ("extra", "Pahinga Muna")]
banks = {k: bank(k) for k, _ in THEMES}
hot = bank("hotline")
SPECIAL = {
    "2026-12-25": ("Maligayang Pasko, ka-puyat!", "Sa mga nagtatrabaho ngayong Pasko: salamat sa sakripisyo mo. Kasama ka namin."),
    "2027-01-01": ("Happy New Year, ka-puyat!", "Bagong taon, bagong pag-asa. Proud kami sa lahat ng nalampasan mo."),
    "2027-02-14": ("Happy Valentine's sa mga nagmamahal habang gising.", "Mahalin mo rin ang sarili mo ngayong gabi. Deserve mo 'yan."),
    "2027-12-25": ("Maligayang Pasko, ka-puyat!", "Isang taon na naman ng tiyaga. Salamat sa pagiging matatag."),
    "2027-12-31": ("Huling gabi ng 2027. Ang galing mo.", "Anuman ang nangyari ngayong taon, nalampasan mo. Saludo kami."),
}
CTA = ["I-share mo sa ka-shift mo na kailangan 'to ngayong gabi. 💛", "Comment \"kaya ko 'to\" kung kasama ka sa puyat ngayon. 🌙",
       "I-tag ang ka-puyat mo para sabay kayong lumaban. ✨", "I-save mo 'to para sa mga mabibigat na gabi. 🤍",
       "Kumusta ka ngayong gabi? Nandito lang kami. 🌙", "Paalala ito para sa'yo, ka-puyat. Huwag kang susuko. 💪"]
VIRAL = ["#fyp #viral #foryou", "#reelsfb #trending #fyp", "#foryou #viral #reelsfb", "#trending #fyp #foryou"]
WELL = "#MentalHealthPH #KumustaKa #SelfCarePH #GoodVibes #NightShiftPH #BuhayPuyat #SirDee #KasamaSaPuyat"
RAW = "https://raw.githubusercontent.com/RenGPro1985/sirdee-content/main/reels/vibes/"

random.seed(2027)
for k in banks: random.shuffle(banks[k])
ptr = {k: 0 for k in banks}
order = [k for k, _ in THEMES]; labels = dict(THEMES)
day, end = dt.date(2026, 12, 20), dt.date(2027, 12, 31)
items, rows, ti, hi, i = [], [], 0, 0, 0
while day <= end:
    d = day.isoformat()
    if d in SPECIAL:
        (main, sub), label, hotline = SPECIAL[d], "12MN Good Vibes", False
    elif day.weekday() == 6:
        main, sub = hot[hi % len(hot)]; hi += 1; label, hotline = "Hindi Ka Nag-iisa", True
    else:
        for _ in range(len(order)):  # next theme that still has unused lines
            k = order[ti % len(order)]; ti += 1
            if ptr[k] < len(banks[k]): break
        main, sub = banks[k][ptr[k]]; ptr[k] += 1; label, hotline = labels[k], False
    f = f"{d}.mp4"
    items.append({"file": f, "label": label, "main": main, "sub": sub})
    cap = f"{main} {sub}" if not hotline else f"{main} {sub} (24/7, libre at kumpidensyal). Kung may kaibigan kang nahihirapan, i-share mo 'to sa kanila. 🤍"
    if not hotline: cap += " " + CTA[i % len(CTA)]
    rows.append([d, "00:00", "Good Vibes", "Reel", cap, VIRAL[i % len(VIRAL)] + " " + WELL, RAW + f, "Ready", d + "_MN"])
    day += dt.timedelta(days=1); i += 1

json.dump(items, open(os.path.join(ROOT, "vibes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
# merge into the main CSV (drop any old MN rows first), keep date order
path = os.path.join(ROOT, "sirdee_2027.csv")
old = [r for r in csv.reader(open(path, encoding="utf-8")) if not r[-1].endswith("_MN")]
allr = sorted(old + rows, key=lambda r: (r[0], r[1]))
with open(path, "w", encoding="utf-8", newline="") as fh: csv.writer(fh).writerows(allr)
print(len(rows), "MN rows;", len(allr), "total rows; unused:", {k: len(banks[k]) - ptr[k] for k in banks})
