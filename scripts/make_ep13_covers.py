#!/usr/bin/env python3
"""Generate EP13 Dual Covers (16:9 1920x1080 & 4:3 1440x1080)."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]


def get_font(sz):
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def build_cover(hero_png, out_png, w, h, tag, title, sub):
    base = Image.open(hero_png).convert("RGBA")
    bw, bh = base.size
    tar = w / h
    if bw / bh > tar:
        nw = int(bh * tar); x0 = (bw - nw) // 2; base = base.crop((x0, 0, x0 + nw, bh))
    else:
        nh = int(bw / tar); y0 = (bh - nh) // 2; base = base.crop((0, y0, bw, y0 + nh))
    base = base.resize((w, h), Image.Resampling.LANCZOS)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for y in range(h):
        if y < int(h * 0.22):
            d.line([(0, y), (w, y)], fill=(6, 8, 16, int(170 * (1.0 - y / (h * 0.22)))))
        elif y > int(h * 0.56):
            f = (y - h * 0.56) / (h * 0.44)
            d.line([(0, y), (w, y)], fill=(6, 8, 16, int(228 * (f ** 1.2))))
    pad = int(w * 0.042)
    ft = get_font(int(h * 0.036))
    tb = d.textbbox((0, 0), tag, font=ft)
    d.rounded_rectangle((pad, pad, pad + (tb[2] - tb[0]) + 40, pad + (tb[3] - tb[1]) + 24),
                        radius=10, fill=(14, 22, 38, 215), outline=(255, 204, 72, 240), width=3)
    d.text((pad + 20, pad + 10), tag, font=ft, fill=(255, 224, 118, 255))
    fb, fs = get_font(int(h * 0.090)), get_font(int(h * 0.043))
    y1, y2 = int(h * 0.72), int(h * 0.85)
    for dx, dy in [(-4, 4), (4, 4), (0, 6)]:
        d.text((pad + dx, y1 + dy), title, font=fb, fill=(0, 0, 0, 215))
    d.text((pad, y1), title, font=fb, fill=(255, 216, 98, 255))
    for dx, dy in [(-3, 3), (3, 3)]:
        d.text((pad + dx, y2 + dy), sub, font=fs, fill=(0, 0, 0, 215))
    d.text((pad, y2), sub, font=fs, fill=(242, 248, 255, 255))
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    Image.alpha_composite(base, ov).convert("RGB").save(out_png, quality=96)
    print(f"[COVER] {w}x{h} -> {out_png}")


def main():
    hero_png, out_dir = sys.argv[1], sys.argv[2]
    tag = "我的世界小游戏起源 · EP13"
    title = "四大传奇整合包"
    sub = "RLCraft × GTNH × 空岛工厂 × All the Mods"
    build_cover(hero_png, os.path.join(out_dir, "cover.png"), 1920, 1080, tag, title, sub)
    build_cover(hero_png, os.path.join(out_dir, "cover-4x3.png"), 1440, 1080, tag, title, sub)


if __name__ == "__main__":
    main()
