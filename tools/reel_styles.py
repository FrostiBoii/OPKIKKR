"""Extra reelvormen in de OPKIKKR-huisstijl (beige, Poppins, oranje):

  style "tekst" (standaard)  lines = 2–3 zinnen; optioneel "kicker" (bv. "POV:") en "icon"
  style "chat"               chat_name + chat = [{"van": "ander"|"ik", "tekst": ...}, ...]
  style "lijst"              titel + items (3 stuks); optioneel "icon"

Iconen (zelf getekend, met een licht wiebeltje): wekker, koffie, telefoon, kalender, bank, zon, wolk.
Alles blijft binnen de veilige zone van Instagram (niet onder de knoppen rechts of de caption onderin).
"""
import math
from PIL import Image, ImageDraw, ImageFont

WHITE = (255, 255, 255)
CARD = (255, 255, 255)


def mix(bg, col, a):
    return tuple(int(bg[c] + (col[c] - bg[c]) * a) for c in range(3))


# ---------------------------------------------------------------- iconen
def make_icon(name, size, INK, ORANGE, BG):
    """Tekent een eenvoudig plat icoon op 4× resolutie en schaalt terug (zachte randen)."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = S // 22
    c = S // 2
    if name == "wekker":
        for sx in (-1, 1):  # belletjes
            bx = c + sx * S * 0.26
            d.pieslice((bx - S * 0.17, S * 0.10, bx + S * 0.17, S * 0.44), 180, 360, fill=ORANGE)
        for sx in (-1, 1):  # pootjes
            d.line((c + sx * S * 0.22, S * 0.80, c + sx * S * 0.32, S * 0.93), fill=INK, width=lw)
        r = S * 0.33
        d.ellipse((c - r, S * 0.56 - r, c + r, S * 0.56 + r), fill=BG, outline=INK, width=lw)
        d.line((c, S * 0.56, c, S * 0.56 - r * 0.62), fill=INK, width=lw)
        d.line((c, S * 0.56, c + r * 0.45, S * 0.56 + r * 0.2), fill=ORANGE, width=lw)
        d.ellipse((c - lw, S * 0.56 - lw, c + lw, S * 0.56 + lw), fill=INK)
    elif name == "koffie":
        d.rounded_rectangle((S * 0.18, S * 0.38, S * 0.70, S * 0.88), S // 14, fill=ORANGE)
        d.ellipse((S * 0.60, S * 0.48, S * 0.86, S * 0.74), outline=ORANGE, width=lw)
        d.rectangle((S * 0.12, S * 0.86, S * 0.78, S * 0.90), fill=INK)
        for x in (0.32, 0.44, 0.56):  # stoom
            pts = [(S * x + math.sin(k / 3) * S * 0.03, S * (0.32 - k * 0.022)) for k in range(10)]
            d.line(pts, fill=INK, width=lw // 2 + 2, joint="curve")
    elif name == "telefoon":
        d.rounded_rectangle((S * 0.28, S * 0.08, S * 0.72, S * 0.92), S // 12, fill=INK)
        d.rounded_rectangle((S * 0.32, S * 0.16, S * 0.68, S * 0.80), S // 30, fill=BG)
        for k, w in enumerate((0.26, 0.20, 0.24)):
            y = S * (0.26 + k * 0.12)
            d.rounded_rectangle((S * 0.37, y, S * (0.37 + w), y + S * 0.06), S // 40, fill=ORANGE if k == 0 else (210, 190, 170))
        d.ellipse((S * 0.62, S * 0.02, S * 0.80, S * 0.20), fill=ORANGE)
    elif name == "kalender":
        d.rounded_rectangle((S * 0.12, S * 0.18, S * 0.88, S * 0.88), S // 14, fill=BG, outline=INK, width=lw)
        d.rounded_rectangle((S * 0.12, S * 0.18, S * 0.88, S * 0.36), S // 14, fill=ORANGE)
        d.rectangle((S * 0.12, S * 0.30, S * 0.88, S * 0.36), fill=ORANGE)
        for x in (0.32, 0.68):
            d.line((S * x, S * 0.10, S * x, S * 0.26), fill=INK, width=lw)
        for i in range(3):
            for j in range(3):
                x, y = S * (0.27 + i * 0.23), S * (0.48 + j * 0.13)
                d.ellipse((x - S * 0.03, y - S * 0.03, x + S * 0.03, y + S * 0.03), fill=INK)
        d.line((S * 0.66, S * 0.69, S * 0.80, S * 0.83), fill=ORANGE, width=lw)
        d.line((S * 0.80, S * 0.69, S * 0.66, S * 0.83), fill=ORANGE, width=lw)
    elif name == "bank":
        d.rounded_rectangle((S * 0.14, S * 0.30, S * 0.86, S * 0.62), S // 12, fill=ORANGE)
        d.rounded_rectangle((S * 0.06, S * 0.48, S * 0.94, S * 0.76), S // 14, fill=(230, 95, 0))
        d.rounded_rectangle((S * 0.20, S * 0.50, S * 0.80, S * 0.62), S // 30, fill=ORANGE)
        for x in (0.14, 0.86):
            d.line((S * x, S * 0.76, S * x, S * 0.88), fill=INK, width=lw)
    elif name == "zon":
        r = S * 0.20
        for k in range(8):
            a = k * math.pi / 4
            d.line((c + math.cos(a) * S * 0.28, c + math.sin(a) * S * 0.28,
                    c + math.cos(a) * S * 0.42, c + math.sin(a) * S * 0.42), fill=ORANGE, width=lw)
        d.ellipse((c - r, c - r, c + r, c + r), fill=ORANGE)
    elif name == "wolk":
        g = (120, 110, 105)
        for (x, y, r) in ((0.34, 0.50, 0.17), (0.54, 0.40, 0.22), (0.70, 0.54, 0.15)):
            d.ellipse((S * (x - r), S * (y - r), S * (x + r), S * (y + r)), fill=g)
        d.rounded_rectangle((S * 0.17, S * 0.50, S * 0.85, S * 0.69), S // 10, fill=g)
        for x in (0.32, 0.50, 0.68):
            d.line((S * x, S * 0.76, S * (x - 0.04), S * 0.90), fill=ORANGE, width=lw)
    else:
        return None
    return im.resize((size, size), Image.LANCZOS)


def paste_icon(img, icon, cx, cy, t, appear=1.0):
    """Icoon met een rustig wiebeltje (± 6°) en een klein sprongetje bij het verschijnen."""
    if icon is None:
        return
    ang = 6 * math.sin(t * 2 * math.pi / 1.6)
    sc = 0.6 + 0.4 * min(appear, 1) + 0.08 * math.sin(min(appear, 1) * math.pi)
    ic = icon.resize((max(1, int(icon.width * sc)), max(1, int(icon.height * sc))), Image.LANCZOS)
    ic = ic.rotate(ang, resample=Image.BICUBIC, expand=True)
    if appear < 1:
        a = ic.split()[3].point(lambda v: int(v * appear))
        ic.putalpha(a)
    img.paste(ic, (int(cx - ic.width / 2), int(cy - ic.height / 2)), ic)


# ---------------------------------------------------------------- chat
def chat_frames(p, R):
    """Geeft (frame(t), aantal_seconden) voor een appgesprek-reel. R = render-module (kleuren, fonts, helpers)."""
    W, H = 1080, 1920
    fb = ImageFont.truetype(R.BOLD, 46)
    fs = ImageFont.truetype(R.MED, 32)
    fk = ImageFont.truetype(R.BOLD, 58)
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    gap = 30
    top, bottom = 500, 1320
    for fsz in range(60, 40, -4):
        fm = ImageFont.truetype(R.MED, fsz)
        lh = int(fsz * 1.33)
        msgs = []
        for m in p["chat"]:
            lines = R.wrap(probe, m["tekst"], fm, 640)
            w = max(probe.textlength(l, font=fm) for l in lines) + 72
            msgs.append(dict(ik=m.get("van") == "ik", lines=lines, w=w, h=len(lines) * lh + 48))
        total = sum(m["h"] for m in msgs) + gap * (len(msgs) - 1)
        if total <= bottom - top:
            break
    y = top + max(0, (bottom - top - total) / 2)
    times = [0.0]
    for m in msgs[:-1]:
        times.append(times[-1] + 1.1 + 0.04 * sum(len(l) for l in m["lines"]))
    times[-1] += CLOU_PAUSE
    for m, t0 in zip(msgs, times):
        m["y"], m["t"] = y, t0
        y += m["h"] + gap
    deel = p.get("deel")
    t_deel = times[-1] + CLOU_HOLD
    dur = t_deel + (DEEL_HOLD if deel else 0.8)
    name = R.clean(p.get("chat_name") or "")
    kicker = R.clean(p.get("kicker") or "")

    def frame(t):
        img = Image.new("RGB", (W, H), R.BG)
        d = ImageDraw.Draw(img)
        if kicker:
            d.text(((W - d.textlength(kicker, font=fk)) / 2, 230), kicker, font=fk, fill=R.ORANGE)
        hy = 320
        d.rounded_rectangle((70, hy, W - 70, hy + 120), 36, fill=CARD)
        d.ellipse((100, hy + 20, 180, hy + 100), fill=R.ORANGE)
        ini = name[:1].upper() or "?"
        d.text((140 - d.textlength(ini, font=fb) / 2, hy + 30), ini, font=fb, fill=WHITE)
        d.text((205, hy + 16), name, font=fb, fill=R.INK)
        typing = any(m["t"] - 0.9 < t < m["t"] and not m["ik"] for m in msgs)
        d.text((205, hy + 72), "typt..." if typing else "online", font=fs, fill=R.ORANGE if typing else R.SUBC)
        for i, m in enumerate(msgs):
            a = 1 if i == 0 else min(max((t - m["t"]) / 0.25, 0), 1)
            if not m["ik"] and i > 0 and m["t"] - 0.9 < t < m["t"]:  # typ-bolletjes
                by = m["y"]
                d.rounded_rectangle((90, by, 90 + 150, by + 84), 40, fill=CARD)
                for k in range(3):
                    off = 8 * math.sin((t * 6) - k * 0.9)
                    cx = 125 + k * 40
                    d.ellipse((cx - 11, by + 42 - 11 - off, cx + 11, by + 42 + 11 - off), fill=R.SUBC)
                continue
            if a <= 0:
                continue
            last = i == len(msgs) - 1
            fill = R.ORANGE if m["ik"] else CARD
            tcol = WHITE if m["ik"] else (R.ORANGE if last else R.INK)
            x = (W - 150 - m["w"]) if m["ik"] else 90
            yy = m["y"] + (1 - a) * 24
            d.rounded_rectangle((x, yy, x + m["w"], yy + m["h"]), 40, fill=mix(R.BG, fill, a))
            for j, l in enumerate(m["lines"]):
                d.text((x + 36, yy + 18 + j * lh), l, font=fm, fill=mix(fill if a < 1 else fill, tcol, a))
        draw_deel(img, R, deel, t, t_deel, 1370)
        R.put_logo(img, 260, H - 300)
        return img

    frame.cover_t = 0.2
    return frame, dur


# ---------------------------------------------------------------- deel-regel
CLOU_PAUSE = 1.0   # extra pauze vóór de clou (bovenop de normale tussenpauze)
CLOU_HOLD = 3.6    # zo lang staat de clou alleen in beeld (twee keer lezen)
DEEL_HOLD = 2.6    # daarna verschijnt de deel-regel ("Stuur dit naar die oom.")


def draw_deel(img, R, text, t, t0, y, col=None, bg=None):
    """Korte deel-regel die pas ná de clou verschijnt, rustig infadend."""
    if not text or t < t0:
        return
    a = min((t - t0) / 0.4, 1)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(R.MED, 50)
    bg = bg or R.BG
    col = col or R.INK
    for j, l in enumerate(R.wrap(d, R.clean(text), f, 860)):
        d.text((90, y + j * 64), l, font=f, fill=mix(bg, col, a * 0.85))


# ---------------------------------------------------------------- lijst
def list_frames(p, R, icon=None):
    """Titel (staat er meteen) + 3 regels die één voor één verschijnen; vóór de laatste (de clou) een
    langere pauze. Links uitgelijnd, groot, zonder bolletjes of streepjes. Binnen de veilige zone."""
    W, H = 1080, 1920
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    items = p["items"]
    top, bottom = 280, 1320           # veilige zone; daaronder komt de deel-regel (1370) en het logo
    for tsz in (100, 88, 76):
        ft, tl = R.fit(probe, p["titel"], tsz, 860, 3)
        done = False
        for sz in range(80, 50, -4):
            fi = ImageFont.truetype(R.BOLD, sz)
            wrapped = [R.wrap(probe, it, fi, 840) for it in items]
            lht, lhi = int(ft.size * 1.15), int(fi.size * 1.22)
            ih = [len(w) * lhi for w in wrapped]
            gap = 56
            block = len(tl) * lht + 80 + sum(ih) + gap * (len(items) - 1)
            if block <= bottom - top:
                done = True
                break
        if done:
            break
    deel = p.get("deel")
    y0 = top + max(0, (bottom - top - block) / 2)
    step = 2.4
    times = [1.0 + i * step for i in range(len(items))]
    times[-1] += CLOU_PAUSE
    t_deel = times[-1] + CLOU_HOLD
    dur = t_deel + (DEEL_HOLD if deel else 0.8)
    cover_t = 0.2

    def frame(t):
        img = Image.new("RGB", (W, H), R.BG)
        d = ImageDraw.Draw(img)
        y = y0
        for j, l in enumerate(tl):
            d.text((90, y + j * lht), l, font=ft, fill=R.INK)
        y += len(tl) * lht + 80
        for i, (ls, t0) in enumerate(zip(wrapped, times)):
            a = min(max((t - t0) / 0.35, 0), 1)
            if a > 0:
                last = i == len(items) - 1
                col = R.ORANGE if last else R.INK
                yy = y + (1 - a) * 22
                for j, l in enumerate(ls):
                    d.text((90, yy + j * lhi), l, font=fi, fill=mix(R.BG, col, a))
            y += ih[i] + gap
        draw_deel(img, R, deel, t, t_deel, 1370)
        R.put_logo(img, 240, H - 300)
        return img

    frame.cover_t = cover_t
    return frame, dur


# ---------------------------------------------------------------- knal (kinetische tekst)
DARK = (43, 26, 15)


def knal_frames(p, R):
    """Strakke, volwassen kinetische tekst. p["scenes"] = lijst met teksten ('|' = nieuwe regel,
    *woord* = accent). Scène 1 = oranje opener (staat er vanaf het eerste beeld), middenscènes op beige
    (woord voor woord), laatste scène = de clou op donker."""
    W, H = 1080, 1920
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    scenes = p["scenes"]
    n = len(scenes)

    def parse(text):
        lines = []
        for raw in R.clean(text).split("|"):
            words = []
            for w in raw.split():
                acc = w.startswith("*") and w.rstrip(".,!?:;").endswith("*") or (w.startswith("*") and w.endswith("*"))
                words.append((w.replace("*", ""), acc))
            lines.append(words)
        return lines

    def fit_size(lines, maxs, width=920, maxlines=4, mins=96, keep_min=120):
        """Grootste letter waarbij de tekst (zo nodig automatisch afgebroken) in max. `maxlines` regels past.
        Eigen regelafbrekingen ('|') gaan voor, zolang de letter dan nog groot genoeg is (≥ 120)."""
        for sz in range(maxs, max(mins, keep_min) - 1, -4):
            f = ImageFont.truetype(R.BOLD, sz)
            if all(probe.textlength(" ".join(x[0] for x in ln), font=f) <= width for ln in lines):
                return f, lines
        for sz in range(maxs, mins - 1, -4):
            f = ImageFont.truetype(R.BOLD, sz)
            sp = probe.textlength(" ", font=f)
            out = []
            for ln in lines:
                cur, w = [], 0
                for word in ln:
                    ww = probe.textlength(word[0], font=f)
                    if cur and w + sp + ww > width:
                        out.append(cur); cur, w = [], 0
                    w = w + (sp if cur else 0) + ww
                    cur.append(word)
                out.append(cur)
            if len(out) <= maxlines and all(sum(probe.textlength(x[0], font=f) for x in l) + sp * (len(l) - 1) <= width for l in out):
                return f, out
        return f, out

    plan, t = [], 0.0
    for i, txt in enumerate(scenes):
        lines = parse(txt)
        nw = sum(len(l) for l in lines)
        kind = "open" if i == 0 else ("clou" if i == n - 1 else "mid")
        if kind == "clou" and len(lines) > 1:
            f, top = fit_size(lines[:-1], 150, maxlines=3)
            f2, last = fit_size(lines[-1:], 280, maxlines=2, mins=120, keep_min=200)
            lines = top + last
            nlast = len(last)
        else:
            f, lines = fit_size(lines, 170)
            f2, nlast = None, 0
        if kind == "open":
            d = 2.3
        elif kind == "mid":
            d = 1.3 + 0.16 * nw
        else:
            d = 0.55 + CLOU_HOLD + (DEEL_HOLD if p.get("deel") else 0.6)
        plan.append(dict(lines=lines, kind=kind, font=f, font2=f2, nlast=nlast, t0=t, dur=d))
        t += d
    total = t
    kicker = R.clean(p.get("kicker") or "")
    fk = ImageFont.truetype(R.BOLD, 54)

    def draw_scene(img, d, sc, lt):
        f = sc["font"]
        f2 = sc.get("font2")
        lh = int(f.size * 1.08)
        nl = sc.get("nlast", 0)
        bh = (len(sc["lines"]) - nl) * lh + (nl * int(f2.size * 1.05) if f2 else 0)
        y0 = (H - bh) / 2 - 120
        bg, ink, acc = {"open": (R.ORANGE, WHITE, DARK), "mid": (R.BG, DARK, R.ORANGE), "clou": (DARK, R.BG, R.ORANGE)}[sc["kind"]]
        # binnenkomst: korte 'klap' (schaal) en daarna woord voor woord (alleen middenscènes)
        slam = 1 + 0.06 * max(0, 1 - lt / 0.18) if sc["kind"] != "open" or lt > 0 else 1.0
        if kicker and sc["kind"] == "open":
            d.text((80, y0 - 100), kicker, font=fk, fill=DARK)
        k = 0
        for li, ln in enumerate(sc["lines"]):
            x = 80
            big_last = f2 is not None and li >= len(sc["lines"]) - nl
            if big_last:
                y = y0 + (len(sc["lines"]) - nl) * lh + (li - (len(sc["lines"]) - nl)) * int(f2.size * 1.05) + int(f.size * 0.15)
            else:
                y = y0 + li * lh
            for w, is_acc in ln:
                show = True
                if sc["kind"] == "mid":
                    show = lt >= k * 0.16
                elif sc["kind"] == "clou":
                    show = lt >= (0.55 if big_last else 0)
                k += 1
                ww = d.textlength(w, font=f2 if big_last else f)
                if show and big_last:
                    pl = lt - 0.55
                    sc_ = 1 + 0.3 * max(0, 1 - pl / 0.16)
                    fs = ImageFont.truetype(R.BOLD, int(f2.size * sc_))
                    d.text((x, y - (fs.size - f2.size) * 0.5), w, font=fs, fill=acc)
                elif show:
                    if is_acc and sc["kind"] == "mid":  # markeerstift die erachter schuift
                        grow = min(max((lt - (k - 1) * 0.16) / 0.25, 0), 1)
                        d.rectangle((x - 10, y + f.size * 0.18, x - 10 + (ww + 20) * grow, y + f.size * 1.02), fill=acc)
                        col = WHITE if grow > 0.6 else ink
                    else:
                        col = acc if is_acc else ink
                    d.text((x, y), w, font=f, fill=col)
                x += ww + d.textlength(" ", font=f2 if big_last else f)
        return bg

    def frame(tt):
        sc = next((s for s in plan if s["t0"] <= tt < s["t0"] + s["dur"]), plan[-1])
        lt = tt - sc["t0"]
        bg = {"open": R.ORANGE, "mid": R.BG, "clou": DARK}[sc["kind"]]
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img)
        # klein schokje bij elke scènewissel
        if 0 < lt < 0.12 and sc["kind"] != "open":
            dx = int(10 * math.sin(lt * 120))
        else:
            dx = 0
        draw_scene(img, d, sc, lt)
        if dx:
            img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, 0), fillcolor=bg)
        # voortgangsbalkje onderaan houdt de kijker vast
        prog = min(tt / total, 1)
        d = ImageDraw.Draw(img)
        d.rectangle((80, H - 470, 80 + (W - 160) * prog, H - 462), fill=(DARK if bg == R.ORANGE else R.ORANGE))
        if sc["kind"] == "clou":
            draw_deel(img, R, p.get("deel"), lt, 0.55 + CLOU_HOLD, 1370, col=R.BG, bg=DARK)
        if sc["kind"] != "open":
            R.put_logo(img, 200, H - 400)
        return img

    frame.cover_t = 0.2
    return frame, total
