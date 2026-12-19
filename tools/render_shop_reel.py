"""Sir Dee 'Puyat Essentials' shopping reel (affiliate). Same look as render_reels.py, plus price chips and a links CTA.
Usage: python3 render_shop_reel.py reel.json out.mp4"""
import json, os, subprocess, sys, tempfile, zlib
from PIL import Image, ImageDraw, ImageFont
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0], tempfile.mkdtemp()]
import render_reels as rr
sys.argv = sys.argv_saved
W, H, NAVY, INK, AMBER, MUTED, CARD = rr.W, rr.H, rr.NAVY, rr.INK, rr.AMBER, rr.MUTED, rr.CARD
FD = rr.FD
F_NAME = ImageFont.truetype(FD + "Poppins-Bold.ttf", 50)
F_WHY = ImageFont.truetype(FD + "Poppins-Medium.ttf", 38)
F_CHIP = ImageFont.truetype(FD + "Poppins-Bold.ttf", 34)
F_CTA = ImageFont.truetype(FD + "Poppins-Bold.ttf", 64)
F_SMALL = ImageFont.truetype(FD + "Poppins-Medium.ttf", 32)
F_PESO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)

def chip_text(d, x, y, text, fill):
    """Draw text in Poppins, but the peso sign (missing from Poppins) in DejaVu."""
    for ch in text:
        f = F_PESO if ch == "\u20b1" else F_CHIP
        d.text((x, y + (3 if f is F_PESO else 0)), ch, font=f, fill=fill); x += d.textlength(ch, font=f)
    return x

def chip_len(d, text):
    return sum(d.textlength(ch, font=F_PESO if ch == "\u20b1" else F_CHIP) for ch in text)

def item_h(d, it):
    return 40 + 62 * len(rr.wrap(d, it["name"], F_NAME, W - 330)) + 50 * len(rr.wrap(d, it["why"], F_WHY, W - 330)) + 70

def frame(r, n):
    im, d = rr.base(r["label"])
    hook = rr.wrap(d, r["hook"], rr.F_HOOK, W - 180)
    total = 92 * len(hook) + 50 + sum(item_h(d, it) + 30 for it in r["items"])
    y = max(240, int(240 + (1450 - 240 - total) / 2))
    for line in hook:
        d.text((90, y), line, font=rr.F_HOOK, fill=INK); y += 92
    y += 50
    for i, it in enumerate(r["items"][:n]):
        h = item_h(d, it)
        d.rounded_rectangle([90, y, W - 90, y + h], radius=28, fill=CARD)
        d.ellipse([120, y + 30, 196, y + 106], fill=AMBER)
        num = str(i + 1); tw = d.textlength(num, font=rr.F_NUM)
        d.text((158 - tw / 2, y + 32), num, font=rr.F_NUM, fill=NAVY)
        ty = y + 26
        for line in rr.wrap(d, it["name"], F_NAME, W - 330):
            d.text((230, ty), line, font=F_NAME, fill=INK); ty += 62
        for line in rr.wrap(d, it["why"], F_WHY, W - 330):
            d.text((230, ty), line, font=F_WHY, fill=MUTED); ty += 50
        chip = it["price"]; cw = chip_len(d, chip) + 44
        d.rounded_rectangle([230, ty + 8, 230 + cw, ty + 58], radius=25, fill=AMBER)
        chip_text(d, 252, ty + 12, chip, NAVY)
        y += h + 30
    if n > len(r["items"]):  # CTA strip
        cy = 1560
        d.rounded_rectangle([90, cy, W - 90, cy + 150], radius=34, outline=AMBER, width=4)
        t = "Links nasa comments"; tw = d.textlength(t, font=F_CTA)
        d.text(((W - tw) / 2, cy + 36), t, font=F_CTA, fill=AMBER)
        t = "Affiliate links · walang dagdag sa presyo mo"; tw = d.textlength(t, font=F_SMALL)
        d.text(((W - tw) / 2, cy + 180), t, font=F_SMALL, fill=MUTED)
    return im

def render(r, out):
    tmp = tempfile.mkdtemp(); paths = []
    for n in range(len(r["items"]) + 2):
        p = os.path.join(tmp, f"s{n}.png"); frame(r, n).save(p); paths.append(p)
    p = os.path.join(tmp, "end.png"); rr.endcard().save(p); paths.append(p)
    durs = [2.2] + [2.8] * len(r["items"]) + [3.0, 2.2]; fade = 0.4
    total = sum(durs) - fade * (len(durs) - 1)
    wav = os.path.join(tmp, "m.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_music.py"),
                    wav, str(zlib.crc32(out.encode()) % 1000), str(total)], check=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p, dur in zip(paths, durs):
        cmd += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", p]
    cmd += ["-i", wav]
    chain, prev, off = [], "[0:v]", 0.0
    for i in range(1, len(paths)):
        off += durs[i - 1] - fade
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}[v{i}]"); prev = f"[v{i}]"
    chain.append(f"{prev}format=yuv420p[vout]")
    cmd += ["-filter_complex", ";".join(chain), "-map", "[vout]", "-map", f"{len(paths)}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
