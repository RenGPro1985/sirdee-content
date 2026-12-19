"""Sir Dee 12MN 'Good Vibes' mini-reels: one warm message + gentle follow-up line, soft music, ~8s.
Usage: python3 render_vibes.py vibes.json OUTDIR   (vibes.json: list of {file, label, main, sub})"""
import json, os, subprocess, sys, tempfile, zlib
from PIL import Image, ImageDraw, ImageFont
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0], tempfile.mkdtemp()]
import render_reels as rr
sys.argv = sys.argv_saved
W, H = rr.W, rr.H
BG, INK, AMBER, MUTED = (24, 22, 48), (246, 242, 232), (245, 184, 74), (196, 190, 222)
FD = rr.FD
F_MAIN = ImageFont.truetype(FD + "Poppins-Bold.ttf", 84)
F_SUB = ImageFont.truetype(FD + "Poppins-Medium.ttf", 46)
F_LAB = ImageFont.truetype(FD + "Poppins-Medium.ttf", 34)
F_FOOT = ImageFont.truetype(FD + "Poppins-Medium.ttf", 36)

def card(v, show_sub):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):  # soft vertical gradient toward a warmer bottom
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(24 + 26 * t), int(22 + 12 * t), int(48 + 18 * t)))
    for (sx, sy, s) in [(160, 330, 5), (930, 260, 4), (840, 560, 3), (130, 1300, 3), (950, 1430, 5), (440, 200, 3), (700, 1620, 3)]:
        d.ellipse([sx, sy, sx + s, sy + s], fill=(214, 208, 236))
    d.ellipse([W // 2 - 70, 300, W // 2 + 70, 440], fill=AMBER)
    d.ellipse([W // 2 - 40, 280, W // 2 + 100, 420], fill=(30, 26, 54))
    lab = "SIR DEE  ·  " + v["label"].upper(); tw = d.textlength(lab, font=F_LAB)
    d.text(((W - tw) / 2, 500), lab, font=F_LAB, fill=AMBER)
    main = rr.wrap(d, v["main"], F_MAIN, W - 200)
    sub = rr.wrap(d, v["sub"], F_SUB, W - 240)
    total = 104 * len(main) + 60 + 64 * len(sub)
    y = int(620 + (1500 - 620 - total) / 2)
    for line in main:
        tw = d.textlength(line, font=F_MAIN); d.text(((W - tw) / 2, y), line, font=F_MAIN, fill=INK); y += 104
    y += 60
    if show_sub:
        for line in sub:
            tw = d.textlength(line, font=F_SUB); d.text(((W - tw) / 2, y), line, font=F_SUB, fill=MUTED); y += 64
    foot = "Kasama mo sa puyat  ·  @sirdee.ph"; tw = d.textlength(foot, font=F_FOOT)
    d.text(((W - tw) / 2, 1700), foot, font=F_FOOT, fill=MUTED)
    return im

def render(v, out):
    tmp = tempfile.mkdtemp(); a, b = os.path.join(tmp, "a.png"), os.path.join(tmp, "b.png")
    card(v, False).save(a); card(v, True).save(b)
    durs, fade = [3.0, 5.4], 0.6; total = sum(durs) - fade
    wav = os.path.join(tmp, "m.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_music.py"),
                    wav, str(zlib.crc32(out.encode()) % 1000), str(total)], check=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p, du in zip([a, b], durs): cmd += ["-loop", "1", "-framerate", "30", "-t", str(du), "-i", p]
    cmd += ["-i", wav, "-filter_complex", f"[0:v][1:v]xfade=transition=fade:duration={fade}:offset={durs[0]-fade}[v];[v]format=yuv420p[vout]",
            "-map", "[vout]", "-map", "2:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", "-af", "loudnorm=I=-18:TP=-1.5", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    items = json.load(open(sys.argv[1], encoding="utf-8")); os.makedirs(sys.argv[2], exist_ok=True)
    for v in items: render(v, os.path.join(sys.argv[2], v["file"]))
