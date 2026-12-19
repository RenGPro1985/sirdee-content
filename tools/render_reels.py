"""Render Sir Dee animated reels: 1080x1920, ~10s, text reveals with crossfades. Free tools only (Pillow + ffmpeg)."""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
NAVY, INK, AMBER, MUTED, CARD = (20, 26, 46), (243, 241, 234), (245, 184, 74), (201, 204, 216), (34, 42, 68)
FD = "/usr/share/fonts/truetype/google-fonts/"
F_LABEL = ImageFont.truetype(FD + "Poppins-Medium.ttf", 34)
F_HOOK = ImageFont.truetype(FD + "Poppins-Bold.ttf", 76)
F_PT = ImageFont.truetype(FD + "Poppins-Medium.ttf", 50)
F_NUM = ImageFont.truetype(FD + "Poppins-Bold.ttf", 50)
F_END1 = ImageFont.truetype(FD + "Poppins-Bold.ttf", 92)
F_END2 = ImageFont.truetype(FD + "Poppins-Medium.ttf", 44)
EMOJI = re.compile("[\U0001F000-\U0001FFFF☀-➿️]")
OUT = sys.argv[1] if len(sys.argv) > 1 else "reels"
os.makedirs(OUT, exist_ok=True)

def clean(t):
    t = EMOJI.sub("", t).strip()
    return t or "*kape ulit*"

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= width: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def moon(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=AMBER)
    d.ellipse([x - r + r * 0.45, y - r - r * 0.25, x + r + r * 0.45, y + r - r * 0.25], fill=NAVY)

def base(label):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    for (sx, sy, s) in [(150, 300, 4), (930, 230, 3), (820, 520, 3), (120, 1250, 3), (960, 1380, 4), (420, 180, 3)]:
        d.ellipse([sx, sy, sx + s, sy + s], fill=(180, 186, 205))
    moon(d, 930, 140, 46)
    d.text((90, 120), "SIR DEE  ·  " + label.upper(), font=F_LABEL, fill=AMBER)
    return im, d

def block_height(d, r):
    h = 92 * len(wrap(d, clean(r["hook"]), F_HOOK, W - 180)) + 60
    for i in range(3):
        h += 50 + 66 * len(wrap(d, clean(r["points"][i]), F_PT, W - 330)) + 34
    return h

def frame(r, n):
    im, d = base(r["label"])
    y = max(260, int(260 + (1400 - 260 - block_height(d, r)) / 2))
    for line in wrap(d, clean(r["hook"]), F_HOOK, W - 180):
        d.text((90, y), line, font=F_HOOK, fill=INK); y += 92
    y += 60
    for i in range(n):
        lines = wrap(d, clean(r["points"][i]), F_PT, W - 330)
        h = 50 + 66 * len(lines)
        d.rounded_rectangle([90, y, W - 90, y + h], radius=28, fill=CARD)
        d.ellipse([120, y + 28, 196, y + 104], fill=AMBER)
        num = str(i + 1); tw = d.textlength(num, font=F_NUM)
        d.text((158 - tw / 2, y + 30), num, font=F_NUM, fill=NAVY)
        ty = y + 26
        for line in lines:
            d.text((230, ty), line, font=F_PT, fill=INK); ty += 66
        y += h + 34
    return im

def endcard():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    moon(d, W // 2, 640, 110)
    for t, f, c, yy in [("Sir Dee", F_END1, INK, 840), ("Kasama mo sa puyat.", F_END2, MUTED, 970),
                        ("I-follow ang @sirdee.ph", F_END2, AMBER, 1060), ("Bagong post gabi-gabi, 7PM", F_END2, MUTED, 1130)]:
        tw = d.textlength(t, font=f); d.text(((W - tw) / 2, yy), t, font=f, fill=c)
    return im

END = None
def render(r):
    global END
    out = os.path.join(OUT, r["file"])
    if os.path.exists(out) and os.path.getsize(out) > 10000: return
    tmp = tempfile.mkdtemp()
    paths = []
    for n in range(4):
        p = os.path.join(tmp, f"s{n}.png"); frame(r, n).save(p); paths.append(p)
    if END is None:
        END = os.path.join(OUT, "_end.png"); endcard().save(END)
    paths.append(END)
    durs = [2.4, 2.2, 2.2, 3.2, 2.2]; fade = 0.4
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p, dur in zip(paths, durs):
        cmd += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", p]
    # original lo-fi music bed (make_music.py), seeded by file name so each reel differs
    import zlib
    wav = os.path.join(tmp, "music.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_music.py"),
                    wav, str(zlib.crc32(os.path.basename(out).encode()) % 1000), str(sum(durs) - fade * 4)], check=True)
    cmd += ["-i", wav]
    chain, prev, off = [], "[0:v]", 0.0
    for i in range(1, 5):
        off += durs[i - 1] - fade
        lab = f"[v{i}]"
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}{lab}")
        prev = lab
    chain.append(f"{prev}format=yuv420p[vout]")
    cmd += ["-filter_complex", ";".join(chain), "-map", "[vout]", "-map", "5:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    for p in paths[:4]: os.remove(p)

if __name__ == "__main__":
    reels = json.load(open("reels.json", encoding="utf-8"))
    part, parts = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    sel = [r for i, r in enumerate(reels) if i % parts == part]
    if len(sys.argv) > 4: sel = sel[: int(sys.argv[4])]
    for i, r in enumerate(sel):
        render(r)
        if i % 20 == 0: print(part, i, r["file"], flush=True)
    print("done", part, flush=True)
