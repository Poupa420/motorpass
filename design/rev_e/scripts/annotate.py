"""Post-process stills: light denoise (no denoiser in this Blender build), plain background for flat views,
numbered callouts with a legend, caption strip. usage: annotate.py RAW_DIR OUT_DIR  (docenv python)"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

TITLES = {"hero_b1": "MP-B1 base station", "hero_e1": "MP-E1: base station + water module (design provision)", "front": "MP-B1 front",
          "rear": "MP-B1 rear", "side": "MP-B1 right side", "top": "MP-B1 top", "iso": "MP-B1 isometric", "exploded": "MP-B1 exploded view",
          "sensors": "Sensor placement (hood hidden)", "tower": "Electrical tower, lower door open", "install": "Motor installation, hood open",
          "section": "Section through the buffer line: inertia base and mounts", "maintenance": "Maintenance access: hood and door open",
          "docking": "MP-E1 water module docking (design provision, loaded pump test not done)", "report_hero": "", "report_exploded": ""}
FLAT = {"front", "rear", "side", "top", "iso", "section", "report_exploded"}
PLAIN = {"report_exploded": (250, 250, 248, 255)}
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)  # noqa: E731


def legend_panel(im, items, width):
    """numbered legend in its own white column, so it never covers the model."""
    W, H = im.size
    cv = Image.new("RGB", (W + width, H), "white")
    cv.paste(im, (0, 0))
    d = ImageDraw.Draw(cv)
    fs = width // 24
    d.line([W + 1, 0, W + 1, H], fill=(200, 200, 196), width=2)
    y = 36
    for c in items:
        words, line, lines = c["title"].split(), "", []
        for w in words:
            if d.textlength(f"{line} {w}".strip(), font=F(fs)) > width - 90:
                lines.append(line)
                line = w
            else:
                line = f"{line} {w}".strip()
        lines.append(line)
        d.ellipse([W + 20, y - 2, W + 20 + fs * 1.6, y - 2 + fs * 1.6], fill=(242, 183, 5), outline=(20, 20, 20), width=2)
        d.text((W + 20 + fs * 0.8, y - 2 + fs * 0.8), str(c["n"]), font=F(int(fs * 0.85)), fill=(20, 20, 20), anchor="mm")
        for k, t in enumerate(lines):
            d.text((W + 34 + fs * 1.6, y + k * fs * 1.25), t, font=F(fs), fill=(20, 20, 20))
        y += len(lines) * fs * 1.25 + fs * 0.9
    return cv


def process(name, raw, out):
    src = os.path.join(raw, name + ".png")
    im = Image.open(src)
    tmp = os.path.join(raw, name + "_dn.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", ("nlmeans=s=2.4:p=5:r=11" if name in ("exploded", "report_exploded", "hero_e1", "tower") else "nlmeans=s=1.6:p=5:r=11"), "-pix_fmt", "rgba", tmp], check=True)
    dn = Image.open(tmp).convert("RGBA")
    if name in FLAT:
        base = Image.new("RGBA", dn.size, PLAIN.get(name, (236, 236, 233, 255)))
        base.alpha_composite(Image.merge("RGBA", (*dn.split()[:3], im.convert("RGBA").split()[3])))
        dn = base
    im = dn.convert("RGB")
    W, H = im.size
    d = ImageDraw.Draw(im)
    jf = os.path.join(raw, name + ".json")
    items = json.load(open(jf)) if os.path.exists(jf) else []
    if items:
        placed = []
        for c in items:
            x, y = c["xy"]
            tx, ty = x, y
            for _ in range(40):          # keep the discs from sitting on each other
                if all((tx - a) ** 2 + (ty - b) ** 2 > 46 ** 2 for a, b in placed):
                    break
                ty -= 16
                tx += 14
            placed.append((tx, ty))
            if (tx, ty) != (x, y):
                d.line([x, y, tx, ty], fill=(20, 20, 20), width=3)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(20, 20, 20))
            d.ellipse([tx - 18, ty - 18, tx + 18, ty + 18], fill=(242, 183, 5), outline=(20, 20, 20), width=3)
            d.text((tx, ty), str(c["n"]), font=F(20), fill=(20, 20, 20), anchor="mm")
        im = legend_panel(im, items, 400 if name.startswith("report") else 480)
        W, H = im.size
        d = ImageDraw.Draw(im)
    if name == "maintenance":
        note = ["Lifting eyes: fitted only to lift the inertia base,", "removed after installation.",
                "Do not lean on the station while the inertia base is removed."]
        top = H - 56 - 36 * len(note) - 52
        d.rectangle([28, top, 28 + max(d.textlength(t, font=F(24)) for t in note) + 40, top + 36 * len(note) + 24], fill="white",
                    outline=(242, 183, 5), width=4)
        for i, t in enumerate(note):
            d.text((48, top + 14 + 36 * i), t, font=F(24), fill=(20, 20, 20))
    if name.startswith("report"):
        final = os.path.join(out, {"report_hero": "revE_hero", "report_exploded": "revE_exploded"}[name] + ".png")
        strip = 40
        cv = Image.new("RGB", (W, H + strip), "white")
        cv.paste(im, (0, 0))
        ImageDraw.Draw(cv).text((W / 2, H + strip / 2), "MotorPass Rev E MP-B1 - design render, not built", font=F(22), fill=(60, 60, 60), anchor="mm")
        cv.thumbnail((1600, 1600), Image.LANCZOS)
        cv.save(final, optimize=True)
        if os.path.getsize(final) > 1_500_000:
            cv.convert("P", palette=Image.ADAPTIVE, colors=256).save(final, optimize=True)
    else:
        final = os.path.join(out, name + ".jpg")
        d.rectangle([0, H - 52, W, H], fill=(36, 40, 45))
        d.rectangle([0, H - 56, W, H - 52], fill=(242, 183, 5))
        d.text((24, H - 26), f"MotorPass Rev E  |  {TITLES[name]}", font=F(24), fill="white", anchor="lm")
        d.text((W - 24, H - 26), "design render - not built", font=F(20), fill=(242, 183, 5), anchor="rm")
        im.save(final, quality=92)
    os.remove(tmp)
    print(final, os.path.getsize(final) // 1024, "kB")


if __name__ == "__main__":
    raw, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for n in sys.argv[3:] or [f[:-4] for f in os.listdir(raw) if f.endswith(".png") and f[:-4] in TITLES]:
        process(n, raw, out)
