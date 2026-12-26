#!/usr/bin/env python3
"""Rendert de media voor posts in data/queue.json die nog geen bestanden hebben.

Gebruik:  python3 tools/render.py            (alleen ontbrekende media)
          python3 tools/render.py --force ID  (één post opnieuw renderen)

Uitvoer per post in docs/media/<id>/ :
  post      -> 1.jpg
  carousel  -> 1.jpg ... n.jpg
  reel      -> reel.mp4 + cover.jpg
Plus voor elke post een TikTok-video (tiktok.mp4; bij reels is dat reel.mp4) in het veld tiktok_media.
"""
import json, os, re, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_styles import chat_frames, list_frames, knal_frames, make_icon, paste_icon, CLOU_PAUSE, CLOU_HOLD, DEEL_HOLD

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "data", "queue.json")
MEDIA = os.path.join(ROOT, "docs", "media")

BG, INK, SUBC, ORANGE = (255, 246, 229), (43, 26, 15), (120, 80, 50), (252, 110, 0)
EMOJI = re.compile("[\U0001F000-\U0001FFFF☀-➿️←-⇿]")


def font_path(name):
    for d in ("/usr/share/fonts/truetype/google-fonts/", os.path.join(ROOT, "brand/")):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    out = subprocess.run(["fc-match", "-f", "%{file}", name.replace(".ttf", "").replace("-", ":style=")],
                         capture_output=True, text=True).stdout
    return out or name


BOLD, MED = font_path("Poppins-Bold.ttf"), font_path("Poppins-Medium.ttf")
LOGO = Image.open(os.path.join(ROOT, "brand", "logo_mask.png")).convert("L")


def clean(t):
    return EMOJI.sub("", t or "").replace("→", "»").strip()


def wrap(d, text, font, maxw):
    out = []
    for part in clean(text).split("|"):
        cur = ""
        for w in part.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw or not cur:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return [l for l in out if l]


def fit(d, text, size, maxw, maxlines):
    need = text.count("|") + 1 if "|" in text else 0
    while True:
        f = ImageFont.truetype(BOLD, size)
        lines = wrap(d, text, f, maxw)
        ok = (not need or len(lines) == need) and len(lines) <= maxlines \
            and all(d.textlength(l, font=f) <= maxw for l in lines)
        if ok or size <= 48:
            return f, lines
        size -= 4


def center(d, lines, font, y, color, lh, W):
    for l in lines:
        d.text(((W - d.textlength(l, font=font)) / 2, y), l, font=font, fill=color)
        y += lh
    return y


def put_logo(img, width, y):
    m = LOGO.resize((width, int(LOGO.height * width / LOGO.width)), Image.LANCZOS)
    img.paste(Image.new("RGB", m.size, ORANGE), ((img.width - m.width) // 2, y), m)


def card(main, sub="", label=None, W=1080, H=1350):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    fm, lm = fit(d, main, 84, 880, 4)
    lhm = int(fm.size * 1.24)
    fs = ImageFont.truetype(MED, 48)
    ls = wrap(d, sub, fs, 860) if sub else []
    th = len(lm) * lhm + (70 + len(ls) * 66 if ls else 0)
    y = (1150 - th) / 2 + 40
    if label and label not in ("cover", "end"):
        fl = ImageFont.truetype(BOLD, 40)
        d.text(((W - d.textlength(label, font=fl)) / 2, y - 90), label, font=fl, fill=ORANGE)
    y = center(d, lm, fm, y, INK, lhm, W)
    d.rounded_rectangle(((W - 120) / 2, y + 22, (W + 120) / 2, y + 34), 6, fill=ORANGE)
    if ls:
        center(d, ls, fs, y + 70, SUBC, 66, W)
    put_logo(img, 300, 1180)
    return img


def reel(lines, outdir, W=1080, H=1920, fps=30, name="reel", cover=True, kicker=None, icon=None, deel=None):
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    fonts = [fit(probe, t, 92 if i < len(lines) - 1 else 100, 880, 3) for i, t in enumerate(lines)]
    gap = 70
    heights = [len(ls) * int(f.size * 1.24) for f, ls in fonts]
    icon_img = make_icon(icon, 260, INK, ORANGE, BG) if icon else None
    extra = (300 if icon_img else 0) + (110 if kicker else 0)
    y0 = (H - (sum(heights) + gap * (len(lines) - 1) + extra)) / 2 - 80 + extra
    fk = ImageFont.truetype(BOLD, 62)
    kicker = clean(kicker) if kicker else None
    # langere reels (± 13–14 s): meer leestijd en een rustig einde, zodat muziek niet abrupt afkapt
    step, fade = 3.0, 0.6
    starts = [i * step + (CLOU_PAUSE if i == len(lines) - 1 and i > 0 else 0) for i in range(len(lines))]
    t_deel = starts[-1] + CLOU_HOLD
    n = int((t_deel + (DEEL_HOLD if deel else 0.8)) * fps)

    def frame(t):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        y = y0
        if kicker:
            d.text(((W - d.textlength(kicker, font=fk)) / 2, y0 - 110), kicker, font=fk, fill=ORANGE)
        if icon_img:
            paste_icon(img, icon_img, W / 2, y0 - (110 if kicker else 0) - 170, t)
        for i, (f, ls) in enumerate(fonts):
            # de eerste zin (de hook) staat er meteen vanaf het eerste beeld
            a = 1 if i == 0 else min(max((t - starts[i]) / fade, 0), 1)
            if a > 0:
                col = ORANGE if i == len(fonts) - 1 and len(fonts) > 1 else INK
                col = tuple(int(BG[c] + (col[c] - BG[c]) * a) for c in range(3))
                lh = int(f.size * 1.24)
                for j, l in enumerate(ls):
                    d.text(((W - d.textlength(l, font=f)) / 2, y + (1 - a) * 30 + j * lh), l, font=f, fill=col)
            y += heights[i] + gap
        if deel and t >= t_deel:
            dd = ImageDraw.Draw(img)
            fdl = ImageFont.truetype(MED, 50)
            a2 = min((t - t_deel) / 0.4, 1)
            for j, l in enumerate(wrap(dd, clean(deel), fdl, 860)):
                dd.text(((W - dd.textlength(l, font=fdl)) / 2, 1370 + j * 64), l, font=fdl,
                        fill=tuple(int(BG[c] + (INK[c] - BG[c]) * a2 * 0.85) for c in range(3)))
        put_logo(img, 260, H - 300)
        return img

    return video(frame, n / fps, outdir, name, cover, fps)


def zoomed(frame, dur, W=1080, H=1920):
    """Rustige inzoom (1,00 → 1,05) zodat het beeld leeft en niet als een stilstaand plaatje voelt."""
    def f(t):
        img = frame(t)
        z = 1 + 0.05 * min(t / dur, 1)
        if z > 1.001:
            zw, zh = int(W * z), int(H * z)
            img = img.resize((zw, zh), Image.BICUBIC).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
        return img
    return f


def video(frame, dur, outdir, name="reel", cover=True, fps=30, zoom=True):
    # omslag = vroeg beeld (titel/eerste regel), nooit de clou verklappen
    cover_t = getattr(frame, "cover_t", 0.2)
    f = zoomed(frame, dur) if zoom else frame
    n = int(dur * fps)
    encode(f, n, fps, os.path.join(outdir, name + ".mp4"))
    if cover:
        f(cover_t).save(os.path.join(outdir, "cover.jpg"), quality=92)
        return [name + ".mp4", "cover.jpg"]
    return [name + ".mp4"]


def encode(frame, n, fps, path):
    tmp = tempfile.mkdtemp()
    try:
        for k in range(n):
            frame(k / fps).save(f"{tmp}/{k:04d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{tmp}/%04d.png",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", path], check=True)
    finally:
        shutil.rmtree(tmp)


def slideshow(slides, outdir, name="tiktok", W=1080, H=1920, fps=30, per=2.8):
    """Carrousel als video: slide na slide met een zachte overgang (voor TikTok)."""
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    fs = ImageFont.truetype(MED, 54)
    fl = ImageFont.truetype(BOLD, 44)
    prepared = []
    for s in slides:
        fm, lm = fit(probe, s["main"], 92, 900, 4)
        ls = wrap(probe, s.get("sub", ""), fs, 900) if s.get("sub") else []
        prepared.append((s.get("label"), fm, lm, ls))
    n = int(per * len(slides) * fps + fps)

    def frame(t):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        i = min(int(t / per), len(slides) - 1)
        local = t - i * per
        a = min(local / 0.4, 1) if i < len(slides) - 1 or local < per else 1
        if i < len(slides) - 1 and local > per - 0.3:
            a = max((per - local) / 0.3, 0)
        label, fm, lm, ls = prepared[i]
        lhm = int(fm.size * 1.24)
        th = len(lm) * lhm + (80 + len(ls) * 72 if ls else 0)
        y = (H - th) / 2 - 80
        mix = lambda col: tuple(int(BG[c] + (col[c] - BG[c]) * a) for c in range(3))
        if label and label not in ("cover", "end"):
            d.text(((W - d.textlength(label, font=fl)) / 2, y - 110), label, font=fl, fill=mix(ORANGE))
        for j, l in enumerate(lm):
            d.text(((W - d.textlength(l, font=fm)) / 2, y + j * lhm), l, font=fm, fill=mix(INK))
        y += len(lm) * lhm
        d.rounded_rectangle(((W - 130) / 2, y + 26, (W + 130) / 2, y + 40), 7, fill=mix(ORANGE))
        for j, l in enumerate(ls):
            d.text(((W - d.textlength(l, font=fs)) / 2, y + 80 + j * 72), l, font=fs, fill=mix(SUBC))
        put_logo(img, 320, H - 330)
        return img

    encode(frame, n, fps, os.path.join(outdir, name + ".mp4"))
    return [name + ".mp4"]


def tiktok_video(p):
    """Videoversie voor TikTok (TikTok is video-first). Reels gebruiken gewoon reel.mp4."""
    outdir = os.path.join(MEDIA, p["id"])
    os.makedirs(outdir, exist_ok=True)
    if p["format"] == "reel":
        return f"media/{p['id']}/reel.mp4"
    if p["format"] == "post":
        reel([p["main"]] + ([p["sub"]] if p.get("sub") else []), outdir, name="tiktok", cover=False)
    else:
        slideshow(p["slides"], outdir)
    return f"media/{p['id']}/tiktok.mp4"


def render_post(p):
    outdir = os.path.join(MEDIA, p["id"])
    shutil.rmtree(outdir, ignore_errors=True)
    os.makedirs(outdir)
    fmt = p["format"]
    if fmt == "post":
        card(p["main"], p.get("sub", "")).save(os.path.join(outdir, "1.jpg"), quality=92)
        files = ["1.jpg"]
    elif fmt == "carousel":
        files = []
        for i, s in enumerate(p["slides"], 1):
            card(s["main"], s.get("sub", ""), s.get("label")).save(os.path.join(outdir, f"{i}.jpg"), quality=92)
            files.append(f"{i}.jpg")
    elif fmt == "reel":
        style = p.get("style", "tekst")
        R = sys.modules[__name__]
        if style == "knal":
            fr, dur = knal_frames(p, R)
            files = video(fr, dur, outdir, zoom=False)
        elif style == "chat":
            fr, dur = chat_frames(p, R)
            files = video(fr, dur, outdir)
        elif style == "lijst":
            icon = make_icon(p["icon"], 240, INK, ORANGE, BG) if p.get("icon") else None
            fr, dur = list_frames(p, R, icon)
            files = video(fr, dur, outdir)
        else:
            files = reel(p["lines"], outdir, kicker=p.get("kicker"), icon=p.get("icon"), deel=p.get("deel"))
    else:
        raise ValueError(f"onbekend formaat {fmt}")
    return [f"media/{p['id']}/{f}" for f in files]


def main():
    force = sys.argv[2:] if len(sys.argv) > 2 and sys.argv[1] == "--force" else []
    with open(QUEUE) as fh:
        q = json.load(fh)
    done = 0
    for p in q["posts"]:
        have = p.get("media") and all(os.path.exists(os.path.join(ROOT, "docs", m)) for m in p["media"])
        if have and p["id"] not in force:
            continue
        p["media"] = render_post(p)
        p.pop("tiktok_media", None)
        done += 1
        print("gerenderd:", p["id"])
    tiktok_on = json.load(open(os.path.join(ROOT, "config.json"))).get("tiktok", True)
    for p in q["posts"] if tiktok_on else []:
        tm = p.get("tiktok_media")
        if not tm or not os.path.exists(os.path.join(ROOT, "docs", tm)):
            p["tiktok_media"] = tiktok_video(p)
            print("TikTok-video:", p["id"])
    with open(QUEUE, "w") as fh:
        json.dump(q, fh, ensure_ascii=False, indent=2)
    print(f"{done} post(s) gerenderd")


if __name__ == "__main__":
    main()
