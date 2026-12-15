import csv, datetime, json, random

random.seed(2027)
RAW = "https://raw.githubusercontent.com/RenGPro1985/sirdee-content/main/reels/"

def load(name, split=False):
    lines = [l.strip() for l in open(name, encoding="utf-8") if l.strip()]
    return [l.split(" || ") for l in lines] if split else lines

banks = {
    "va": iter(load("va_tips.txt", True)),
    "ai": iter(load("ai_tools.txt", True)),
    "bts": iter(load("bts.txt", True)),
    "puyat": iter(load("puyat.txt", True)),
    "community": iter(load("community.txt")),
    "oneliner": iter(load("oneliners.txt")),
    "poll": iter(load("polls.txt")),
    "mindset": iter(load("mindset.txt")),
    "question": iter(load("questions.txt")),
    "career": iter(load("career.txt")),
    "motivation": iter(load("motivation.txt")),
    "savetip": iter(load("savetips.txt")),
}

BROAD_REEL = ["#fbreels", "#reelsfb", "#fyp", "#viral", "#trending", "#foryou"]
BROAD_TEXT = ["#fyp", "#viral", "#trending", "#foryou"]
NICHE = {
    "va": ["#BuhayVA", "#VirtualAssistantPH", "#VAPhilippines", "#VirtualAssistantTips", "#OnlineJobsPH", "#WorkFromHomePH", "#CareerTipsPH", "#VAInterview", "#ResumeTips", "#FreelancePH", "#HomeBasedJobsPH"],
    "ai": ["#AIforVA", "#VirtualAssistantTips", "#RemoteWorkPH", "#PinoyFreelancer", "#WorkFromHomePH", "#BuhayVA", "#VAPhilippines", "#OnlineJobsPH"],
    "bts": ["#BuhayVA", "#NightShiftPH", "#GraveyardShift", "#VirtualAssistantPH", "#RemoteWorkPH", "#BuhayPuyat", "#WFHPinoy"],
    "puyat": ["#BuhayPuyat", "#NightShiftPH", "#GraveyardShift", "#BuhayBPO", "#CallCenterLife", "#BuhayVA", "#WFHPinoy"],
    "community": ["#BuhayVA", "#VirtualAssistantPH", "#WorkFromHomePH", "#FreelancePH", "#WFHPinoy", "#AskSirDee"],
    "oneliner": ["#BuhayPuyat", "#NightShiftPH", "#GraveyardShift", "#BuhayVA", "#CallCenterLife", "#WFHPinoy"],
    "poll": ["#BuhayVA", "#WorkFromHomePH", "#NightShiftPH", "#WFHPinoy", "#VirtualAssistantPH", "#BuhayBPO"],
    "mindset": ["#BuhayVA", "#CareerTipsPH", "#WorkFromHomePH", "#PinoyFreelancer", "#VirtualAssistantPH"],
    "question": ["#BuhayVA", "#VirtualAssistantPH", "#WorkFromHomePH", "#FreelancePH", "#AskSirDee"],
    "career": ["#CareerTipsPH", "#OnlineJobsPH", "#HomeBasedJobsPH", "#VirtualAssistantPH", "#ResumeTips", "#WorkFromHomePH"],
    "motivation": ["#BuhayPuyat", "#BuhayVA", "#NightShiftPH", "#WFHPinoy", "#PinoyFreelancer"],
    "savetip": ["#VirtualAssistantTips", "#BuhayVA", "#CareerTipsPH", "#WorkFromHomePH", "#VAPhilippines"],
}
BRAND = ["#SirDee", "#KasamaSaPuyat"]

CTA = {
    "va": ["Save mo 'to para may kopya ka.", "I-share mo sa kaibigang nag-a-apply.", "Alin dito ang pinakamahirap para sa'yo?", "Ano pa ang idadagdag mo? I-comment mo.", "Balikan mo 'to bago ang susunod mong interview.", "Tag mo ang ka-puyat mong kailangan nito."],
    "ai": ["Save mo para masubukan mo mamaya.", "Anong AI tool ang gamit mo? I-comment mo.", "I-share sa ka-team mong mahilig mag-explore ng tools.", "Subukan mo 'to sa susunod mong shift."],
    "bts": ["Ano ang natutunan mo sa night shift? Kwentuhan tayo.", "Relate ka ba? I-comment mo.", "Para sa lahat ng tahimik na nagsisikap.", "I-share sa ka-team mo."],
    "puyat": ["Tag mo ang ka-shift mong naka-relate. 😂", "Sino ang ganito? 🙋", "Relate much? ☕", "I-share mo sa ka-puyat mo."],
}
PILLAR = {"va": "VA Tips", "ai": "AI and Tools", "bts": "Behind the Shift", "puyat": "Buhay Puyat",
          "community": "Community", "oneliner": "Buhay Puyat", "poll": "Community", "mindset": "Mindset",
          "question": "Community", "career": "Career Friday", "motivation": "Motivation", "savetip": "Save-This Tip"}

PM = {0: "va", 1: "ai", 2: "va", 3: "bts", 4: "puyat", 5: "va", 6: "community"}
AM = {0: "oneliner", 1: "poll", 2: "mindset", 3: "question", 4: "career", 5: "motivation", 6: "savetip"}

def tags(kind, reel):
    broad = random.sample(BROAD_REEL if reel else BROAD_TEXT, 2)
    niche = random.sample(NICHE[kind], min(4 + random.randint(0, 1), len(NICHE[kind])))
    return " ".join(broad + niche + BRAND)

rows, reels = [], []
d = datetime.date(2027, 1, 1)
cta_i = {k: 0 for k in CTA}
while d.year == 2027:
    wd = d.weekday()
    for slot, kind in (("AM", AM[wd]), ("PM", PM[wd])):
        reel = kind in ("va", "ai", "bts", "puyat")
        item = next(banks[kind])
        if reel:
            hook, p1, p2, p3 = item
            cta = CTA[kind][cta_i[kind] % len(CTA[kind])]; cta_i[kind] += 1
            if kind == "puyat":
                caption = f"{hook} {p1}... {p2}... {p3} {cta}"
            else:
                caption = f"{hook} ✅ {p1} ✅ {p2} ✅ {p3}. {cta}"
            fname = f"{d.isoformat()}.mp4"
            media = RAW + fname
            reels.append({"file": fname, "kind": kind, "label": PILLAR[kind], "hook": hook, "points": [p1, p2, p3]})
        else:
            caption, media = item, ""
        rows.append([d.isoformat(), "06:30" if slot == "AM" else "19:00", PILLAR[kind],
                     "Reel" if reel else "Text", caption.replace("\n", " "), tags(kind, reel), media, "Ready",
                     f"{d.isoformat()}_{slot}"])
    d += datetime.timedelta(days=1)

# leftovers check
for k, it in banks.items():
    left = sum(1 for _ in it)
    if left: print("unused", k, left)

with open("sirdee_2027.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(rows)  # no header: sheet rows 1-8 already hold the header and December posts
json.dump(reels, open("reels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(rows), "rows,", len(reels), "reels")
