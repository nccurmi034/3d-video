import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]; frames = [int(x) for x in sys.argv[3:]] or range(1, 721)
import os; os.makedirs(dst, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
try: F1 = ImageFont.truetype(FONT, 34); F2 = ImageFont.truetype(FONT, 17); F3 = ImageFont.truetype(FONT, 22)
except Exception: F1 = F2 = F3 = ImageFont.load_default()
V = 66.0; FPS = 24; SEG = 144
NAMES = ["TAIPEI STATION", "TAIPEI 101", "ALISHAN", "SUN MOON LAKE", "KENTING"]
def speed_kmh(f):
    k = (f - 1) // SEG; tau = ((f - 1) % SEG) / FPS
    if k == 0: v = min(V, 11 * tau)
    elif k == 4:
        if tau <= 2.0: v = V
        else:
            u = min((tau - 2.0) / 3.5, 1.0); v = V * (1 - 3 * u * u + 2 * u ** 3)
    else: v = V
    return v * 3.6
CY = (90, 235, 255); MG = (255, 80, 190); AM = (255, 190, 70); RD = (255, 70, 60)
yy, xx = np.mgrid[0:720, 0:1280]
vig = 1 - .38 * (((xx - 640) / 640) ** 2 + ((yy - 360) / 360) ** 2) ** 1.2
vig = np.clip(vig, .55, 1)[..., None]
rng = np.random.default_rng(3)
bounds = [145, 289, 433, 577]
def hud(f):
    im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = (f - 1) // SEG; tau = ((f - 1) % SEG) / FPS; t = (f - 1) / FPS
    a = 200
    # corner brackets
    for (x0, y0, sx, sy) in ((28, 28, 1, 1), (1252, 28, -1, 1), (28, 692, 1, -1), (1252, 692, -1, -1)):
        d.line([(x0, y0 + sy * 34), (x0, y0), (x0 + sx * 34, y0)], fill=CY + (a,), width=2)
    # speed
    sp = speed_kmh(f)
    d.text((54, 628), f"{sp:5.0f}", font=F1, fill=CY + (235,)); d.text((166, 646), "km/h", font=F2, fill=CY + (200,))
    d.text((54, 606), "SPEED", font=F2, fill=CY + (150,))
    d.rectangle([54, 676, 54 + 200, 681], outline=CY + (120,), width=1); d.rectangle([54, 676, 54 + int(200 * sp / 238), 681], fill=CY + (200,))
    # station / region
    d.text((1226 - d.textlength(NAMES[k], font=F3), 52), NAMES[k], font=F3, fill=MG + (235,))
    d.text((1226 - d.textlength("N700S  TAIWAN LINE", font=F2), 82), "N700S  TAIWAN LINE", font=F2, fill=CY + (170,))
    # status lines (bottom right)
    st = []
    if k == 0: st.append(("DOORS CLOSED" if tau >= 1.6 else ("DOORS CLOSING" if tau >= 1.0 else "DOORS OPEN"), AM if tau < 1.6 else CY))
    if k == 2 and tau >= 2.9: st.append(("IMPACT DETECTED" if int(tau * 6) % 2 == 0 else "", RD)); st.append(("HULL INTEGRITY 78%", AM))
    elif k == 2 and tau >= 2.0: st.append(("THREAT INBOUND", RD if int(tau * 6) % 2 == 0 else AM))
    if k == 3:
        if 1.75 <= tau < 4.0: st.append(("SHIELD ONLINE", CY)); st.append(("THREAT BLOCKED" if tau >= 2.75 else "THREAT INBOUND", AM if tau < 2.75 else CY))
        elif tau >= 4.0: st.append(("SHIELD STANDBY", CY))
    if k == 4:
        st.append(("DOORS OPEN" if tau >= 5.5 else "ARRIVING", CY if tau >= 5.5 else AM))
    for i, (s, c) in enumerate(reversed(st)):
        if s: d.text((1226 - d.textlength(s, font=F3), 660 - i * 28), s, font=F3, fill=c + (235,))
    return im
for f in frames:
    img = np.asarray(Image.open(f"{src}/f_{f:04d}.png").convert('RGB')).astype(np.float32)
    img *= vig
    for fb in bounds:   # scene change flash
        dist = abs(f - fb)
        if dist < 5: img = img + (255 - img) * (.55 * (1 - dist / 5))
    img += rng.standard_normal(img.shape[:2])[..., None] * 3.0
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    out = Image.alpha_composite(base, hud(f)).convert('RGB')
    out.save(f"{dst}/f_{f:04d}.png")
