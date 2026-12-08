#!/usr/bin/env python3
"""Render ultra-crisp 1920x1080 native 60fps Animated 2D Documentary Boards
for EP13 (zhb1): mp_rlcraft_2d, mp_gtnh_2d, mp_sky_2d, mp_atm_2d.
"""
import argparse
import math
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 60

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]
FONT_CACHE = {}


def get_font(size):
    if size in FONT_CACHE:
        return FONT_CACHE[size]
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                FONT_CACHE[size] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    FONT_CACHE[size] = f
    return f


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def col_a(rgb, a):
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(clamp(a, 0, 255)))


def draw_bg_grid(img, d, t, accent, bg_top=(10, 14, 24), bg_bot=(6, 8, 15)):
    for y in range(0, H, 12):
        f = y / H
        r = int(bg_top[0] * (1 - f) + bg_bot[0] * f)
        g = int(bg_top[1] * (1 - f) + bg_bot[1] * f)
        b = int(bg_top[2] * (1 - f) + bg_bot[2] * f)
        d.rectangle((0, y, W, y + 12), fill=(r, g, b, 255))
    gx_col = (int(bg_top[0] + accent[0] * 0.13), int(bg_top[1] + accent[1] * 0.13), int(bg_top[2] + accent[2] * 0.13), 255)
    ox = int((t * 14) % 80)
    for x in range(-ox, W + 80, 80):
        d.line([(x, 0), (x, H)], fill=gx_col, width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=gx_col, width=1)
    for k in range(26):
        px = int(((k * 173 + t * (18 + (k % 5) * 7)) % (W + 60)) - 30)
        py = int((H - ((k * 97 + t * (22 + (k % 4) * 9)) % (H + 60))))
        rad = 2 + (k % 3)
        pulse = 0.5 + 0.5 * math.sin(t * 3.0 + k)
        d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=col_a(accent, 45 + 75 * pulse))


def draw_header(d, title, subtitle, badge, accent, alpha=1.0):
    d.rounded_rectangle((72, 38, W - 72, 146), radius=16,
                        fill=(14, 18, 30, int(225 * alpha)),
                        outline=col_a(accent, int(195 * alpha)), width=2)
    d.rectangle((92, 58, 100, 126), fill=col_a(accent, int(255 * alpha)))
    d.text((120, 50), title, font=get_font(44), fill=(246, 248, 255, int(255 * alpha)))
    d.text((122, 108), subtitle, font=get_font(22), fill=(168, 182, 204, int(235 * alpha)))
    tb = d.textbbox((0, 0), badge, font=get_font(24))
    bw = tb[2] - tb[0] + 44
    bx = W - 96 - bw
    d.rounded_rectangle((bx, 64, bx + bw, 114), radius=10,
                        fill=col_a(accent, int(48 * alpha)),
                        outline=col_a(accent, int(220 * alpha)), width=2)
    d.text((bx + 22, 74), badge, font=get_font(24), fill=(248, 250, 255, int(255 * alpha)))


def draw_card(d, rect, title, accent, alpha=1.0, fill=(16, 22, 34)):
    if alpha <= 0.02:
        return
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=14,
                        fill=(fill[0], fill[1], fill[2], int(226 * alpha)),
                        outline=col_a(accent, int(195 * alpha)), width=2)
    if title:
        d.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 48), radius=12,
                            fill=col_a(accent, int(42 * alpha)))
        d.text((x0 + 20, y0 + 11), title, font=get_font(23), fill=(246, 249, 255, int(255 * alpha)))


# ==============================================================================
# BOARD 1: mp_rlcraft_2d — RLCraft Flint Start & First Aid Limb Health
# ==============================================================================
def render_mp_rlcraft_2d(img, d, t, dur):
    accent = (255, 86, 72)
    draw_bg_grid(img, d, t, accent, (24, 12, 14), (10, 6, 8))
    u = t / max(0.1, dur)
    draw_header(d, "RLCraft · 极限写实求生规则拆解",
                "SHIVAXI  |  废除空手撸树 × 体温口渴 × 局部肢体血量",
                "硬核求生天花板", accent, ease(t / 0.6))

    # Left: Flint Knife Opening Loop (cannot punch trees!)
    a_l = ease((u - 0.04) / 0.12)
    draw_card(d, (72, 174, 960, 868), "打破原版铁律：禁止空手撸树（开局生存链）", (255, 168, 58), a_l)
    steps = [
        ("① 砂砾中采集燧石", "无法徒手采木，先找河边砂砾", (220, 200, 170), 0.10, 255),
        ("② 砸向石头表面 → 获得燧石碎片", "敲打坚硬岩面劈出锋利石片", (255, 186, 74), 0.22, 395),
        ("③ 打树叶取木棍 → 合成燧石小刀", "割草采集植物纤维并搓出草绳", (128, 232, 146), 0.34, 535),
        ("④ 燧石碎片 + 草绳 + 木棍 → 第一把燧石斧", "此刻才真正拥有砍树与建庇护所的资格", (255, 108, 72), 0.46, 675),
    ]
    for title, sub, sc, tu, y0 in steps:
        sa = ease((u - tu) / 0.10)
        if sa <= 0.02:
            continue
        d.rounded_rectangle((112, y0, 920, y0 + 104), radius=12,
                            fill=(26, 18, 22, int(238 * sa)), outline=col_a(sc, int(235 * sa)), width=3)
        d.text((142, y0 + 18), title, font=get_font(24), fill=col_a(sc, int(255 * sa)))
        d.text((142, y0 + 58), sub, font=get_font(19), fill=(232, 236, 244, int(245 * sa)))

    # Right: First Aid Localized Limb Health + Tough As Nails Temperature/Thirst
    a_r = ease((u - 0.50) / 0.14)
    draw_card(d, (996, 174, W - 72, 868), "First Aid 局部血量 & Tough As Nails 环境压力", accent, a_r)
    if a_r > 0.04:
        # Stylized Pixel Human Body Diagram with glowing RED critical Head & Torso!
        pulse = 0.55 + 0.45 * math.sin(t * 7.5)
        cx = 1230
        # Head (CRITICAL RED)
        d.rounded_rectangle((cx - 48, 265, cx + 48, 360), radius=10,
                            fill=(255, 58, 58, int((150 + 95 * pulse) * a_r)), outline=(255, 120, 120, int(255 * a_r)), width=3)
        d.text((cx - 26, 298), "头部", font=get_font(22), fill=(255, 255, 255, int(255 * a_r)))
        # Torso (CRITICAL RED)
        d.rounded_rectangle((cx - 58, 376, cx + 58, 535), radius=10,
                            fill=(255, 72, 58, int((130 + 90 * pulse) * a_r)), outline=(255, 130, 110, int(255 * a_r)), width=3)
        d.text((cx - 26, 440), "躯干", font=get_font(22), fill=(255, 255, 255, int(255 * a_r)))
        # Arms & Legs (Green/Amber)
        for ax in (cx - 118, cx + 68):
            d.rounded_rectangle((ax, 376, ax + 50, 520), radius=8, fill=(56, 175, 112, int(210 * a_r)), outline=(120, 240, 175, int(230 * a_r)), width=2)
        for lx in (cx - 54, cx + 6):
            d.rounded_rectangle((lx, 548, lx + 48, 695), radius=8, fill=(235, 168, 52, int(210 * a_r)), outline=(255, 212, 110, int(230 * a_r)), width=2)

        # Callouts on far right
        d.rounded_rectangle((1410, 265, W - 108, 465), radius=12,
                            fill=(42, 16, 20, int(238 * a_r)), outline=(255, 76, 76, int(245 * a_r)), width=3)
        d.text((1438, 290), "致命部位独立判定", font=get_font(25), fill=(255, 118, 110, int(255 * a_r)))
        d.text((1438, 338), "• 头部或躯干血量归零", font=get_font(20), fill=(248, 238, 238, int(248 * a_r)))
        d.text((1438, 376), "• 即使四肢满血也瞬间阵亡！", font=get_font(20), fill=(255, 186, 112, int(255 * a_r)))
        d.text((1438, 414), "• 必须针对部位贴绷带回血", font=get_font(20), fill=(224, 232, 242, int(240 * a_r)))

        d.rounded_rectangle((1410, 495, W - 108, 695), radius=12,
                            fill=(18, 28, 42, int(238 * a_r)), outline=(68, 210, 255, int(235 * a_r)), width=3)
        d.text((1438, 520), "体温 + 口渴双生存条", font=get_font(25), fill=(96, 228, 255, int(255 * a_r)))
        d.text((1438, 568), "• 沙漠中暑 / 雪原失温持续扣血", font=get_font(20), fill=(236, 242, 250, int(245 * a_r)))
        d.text((1438, 606), "• 直接喝生水会中毒染寄生虫", font=get_font(20), fill=(236, 242, 250, int(245 * a_r)))
        d.text((1438, 644), "• 必须烧开净化饮水维持脱水值", font=get_font(20), fill=(138, 242, 186, int(245 * a_r)))

        d.text((1045, 765), "结论：把「活过第一个夜晚」本身，做成了一场高强度心理博弈。",
               font=get_font(22), fill=(255, 212, 128, int(250 * a_r)))


# ==============================================================================
# BOARD 2: mp_gtnh_2d — GTNH Voltage Tech Tree Ladder & Stargate Endgame
# ==============================================================================
def render_mp_gtnh_2d(img, d, t, dur):
    accent = (62, 198, 255)
    draw_bg_grid(img, d, t, accent, (8, 16, 28), (5, 9, 16))
    u = t / max(0.1, dur)
    draw_header(d, "格雷科技新视野（GTNH）· 电压科技树与星门",
                "GREGTECH: NEW HORIZONS  |  扎根 1.7.10 持续打磨十余年 · 千小时级终极挑战",
                "硬核工业终极圣杯", accent, ease(t / 0.6))

    # Full Voltage Tier Ladder (14 iconic tiers glowing sequentially!)
    draw_card(d, (72, 174, W - 72, 625), "严密电压纪元阶梯（每一级都是完整的工业化工体系）", accent, ease((u - 0.04) / 0.12))
    tiers = [
        ("Steam", "蒸汽", (190, 152, 112)), ("LV", "低压", (168, 184, 202)),
        ("MV", "中压", (255, 178, 72)), ("HV", "高压", (255, 224, 88)),
        ("EV", "超压", (166, 118, 255)), ("IV", "剧压", (102, 168, 255)),
        ("LuV", "极压", (255, 118, 196)), ("ZPM", "零点", (255, 86, 108)),
        ("UV", "终压", (66, 232, 216)), ("UHV", "超高", (112, 244, 138)),
        ("UEV", "超极", (184, 255, 96)), ("UIV", "超剧", (255, 148, 56)),
        ("UMV", "超微", (226, 98, 255)), ("UXV", "终极", (82, 244, 255)),
    ]
    for idx, (code, zh, tc) in enumerate(tiers):
        row = idx // 7
        col = idx % 7
        bx = 114 + col * 244
        by = 262 + row * 168
        ta = ease((u - 0.08 - idx * 0.038) / 0.08)
        if ta <= 0.02:
            continue
        d.rounded_rectangle((bx, by, bx + 216, by + 126), radius=12,
                            fill=(18, 24, 38, int(238 * ta)), outline=col_a(tc, int(240 * ta)), width=3)
        d.text((bx + 22, by + 20), code, font=get_font(32), fill=col_a(tc, int(255 * ta)))
        d.text((bx + 22, by + 70), f"{zh}时代  T{idx}", font=get_font(20), fill=(228, 236, 248, int(245 * ta)))
        if col < 6:
            d.text((bx + 222, by + 44), "→", font=get_font(24), fill=col_a(tc, int(210 * ta)))

    # Bottom Summary Strip: Chemical Lines -> Stargate
    a_bot = ease((u - 0.56) / 0.14)
    draw_card(d, (72, 655, W - 72, 868), "为什么玩家甘愿投入数千小时？", (255, 206, 76), a_bot)
    if a_bot > 0.04:
        d.text((112, 728), "• 真实化工与冶金逻辑：从原油裂解、铂系金属精炼到核聚变发电，每条产线环环相扣",
               font=get_font(23), fill=(238, 244, 252, int(248 * a_bot)))
        d.text((112, 782), "• 终极目标「星门（Stargate）」：汇聚全科技树顶级物流与能源，点亮瞬间即 MC 工业界最高勋章",
               font=get_font(23), fill=(255, 214, 108, int(255 * a_bot)))


# ==============================================================================
# BOARD 3: mp_sky_2d — SkyFactory Evolution: Ex Nihilo vs SkyFactory 4 Orchards
# ==============================================================================
def render_mp_sky_2d(img, d, t, dur):
    accent = (74, 232, 168)
    draw_bg_grid(img, d, t, accent, (9, 20, 18), (5, 11, 12))
    u = t / max(0.1, dur)
    draw_header(d, "空岛工厂（SkyFactory）· 从筛网到「空岛资源树」",
                "SKYFACTORY 4  |  Darkosto 主导开发 · 一棵树一块泥土造出浮空帝国",
                "CurseForge 1,420 万+ 下载", accent, ease(t / 0.6))

    # Left: Classic Ex Nihilo Sieve Era
    a_l = ease((u - 0.05) / 0.12)
    draw_card(d, (72, 174, 920, 868), "经典时代 · Ex Nihilo 无中生有筛网", (255, 176, 78), a_l)
    if a_l > 0.04:
        ex_steps = [
            "① 砍树做木桶堆肥，用树苗与树叶造出泥土",
            "② 合成圆石生成器，用锤子把圆石砸成砂砾与尘土",
            "③ 手动搭建筛网，一遍遍筛选出铁、金与钻石碎矿",
            "④ 痛点：前期重复点击量极大，手动肝度偏高",
        ]
        for i, txt in enumerate(ex_steps):
            y0 = 265 + i * 138
            d.rounded_rectangle((112, y0, 880, y0 + 105), radius=12,
                                fill=(26, 22, 20, int(235 * a_l)), outline=(255, 176, 78, int(200 * a_l)), width=2)
            d.text((140, y0 + 36), txt, font=get_font(22), fill=(242, 236, 224, int(248 * a_l)))

    # Right: SkyFactory 4 Sky Orchards Revolution
    a_r = ease((u - 0.36) / 0.14)
    draw_card(d, (966, 174, W - 72, 868), "第四代革命 · Sky Orchards「空岛资源树」", accent, a_r)
    if a_r > 0.04:
        trees = [
            ("泥土树 / 粘土树 / 沙树", "起步即全自动产出基础建材", (166, 214, 128), 265),
            ("铁树 / 金树 / 锡铅铜树", "直接把金属矿脉种进自动盆栽（Bonsai Pot）", (255, 206, 86), 410),
            ("钻石树 / 绿宝石树 / 下界石英树", "高阶树苗嫁接解锁全套中后期稀缺原料", (72, 228, 255), 555),
            ("全自动流水线接管一切", "盆栽直连箱子、管道与核电网络，彻底告别手摇筛网！", (98, 246, 176), 700),
        ]
        for title, sub, tc, y0 in trees:
            d.rounded_rectangle((1008, y0, W - 112, y0 + 115), radius=12,
                                fill=(14, 28, 26, int(238 * a_r)), outline=col_a(tc, int(235 * a_r)), width=3)
            d.text((1038, y0 + 18), title, font=get_font(24), fill=col_a(tc, int(255 * a_r)))
            d.text((1038, y0 + 62), sub, font=get_font(20), fill=(232, 244, 240, int(245 * a_r)))


# ==============================================================================
# BOARD 4: mp_atm_2d — All the Mods Kitchen Sink & ATM Star Endgame Web
# ==============================================================================
def render_mp_atm_2d(img, d, t, dur):
    accent = (255, 196, 68)
    draw_bg_grid(img, d, t, accent, (20, 14, 28), (9, 7, 15))
    u = t / max(0.1, dur)
    draw_header(d, "全模组系列（All the Mods）· 厨房槽哲学与「ATM 之星」",
                "ATMTEAM  |  ATM9（1.20.x / 400+ 模组）→ ATM10（1.21.1 NeoForge）",
                "ATM9 1,370 万+ 下载", accent, ease(t / 0.6))

    cx, cy = W // 2, 520
    # 4 Pillars radiating into the central ATM Star!
    pillars = [
        (88, 215, 520, 265, "01 · 顶级工业科技", "通用机械（Mekanism）聚变电厂\nAE2 自动化仓储网络 · 核电与反物质", (66, 218, 255), 0.14),
        (88, 545, 520, 265, "02 · 魔法与神秘学", "植物魔法 · 神秘农业资源种植\n新生魔艺与禁断魔导终极祭坛", (196, 110, 255), 0.28),
        (W - 608, 215, 520, 265, "03 · 多维度史诗探索", "暮色森林 / 灾变 Boss / 异界遗迹\n数百种传奇装备与饰品自由构筑", (255, 118, 68), 0.42),
        (W - 608, 545, 520, 265, "04 · 现代生态持续领跑", "ATM9：1.20.x 超 400 个主流模组\nATM10：率先迈入 1.21.1 NeoForge", (96, 242, 162), 0.56),
    ]
    for px, py, pw, ph, title, desc, pc, tu in pillars:
        pa = ease((u - tu) / 0.12)
        if pa <= 0.02:
            continue
        ex = px + pw if px < cx else px
        ey = py + ph // 2
        d.line([(ex, ey), (ex + (cx - ex) * pa, ey + (cy - ey) * pa)], fill=col_a(pc, int(195 * pa)), width=4)
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=14,
                            fill=(18, 18, 32, int(238 * pa)), outline=col_a(pc, int(235 * pa)), width=3)
        d.text((px + 26, py + 28), title, font=get_font(27), fill=col_a(pc, int(255 * pa)))
        for li, line in enumerate(desc.split("\n")):
            d.text((px + 26, py + 88 + li * 48), line, font=get_font(21), fill=(236, 240, 248, int(245 * pa)))

    # Central Pulsing ATM Star Emblem
    a_st = ease((u - 0.25) / 0.14)
    if a_st > 0.04:
        pulse = 0.65 + 0.35 * math.sin(t * 5.0)
        d.ellipse((cx - 148, cy - 148, cx + 148, cy + 148),
                  fill=(28, 20, 42, int(245 * a_st)), outline=col_a(accent, int((180 + 75 * pulse) * a_st)), width=4)
        # 8-point star polygon
        pts = []
        for k in range(16):
            ang = k * math.pi / 8 + t * 0.5
            r = 88 if k % 2 == 0 else 40
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        d.polygon(pts, fill=col_a(accent, int(240 * a_st)), outline=(255, 250, 224, int(255 * a_st)))
        d.text((cx - 72, cy + 165), "ATM 之星终局", font=get_font(26), fill=(255, 224, 118, int(255 * a_st)))


BOARD_RENDERERS = {
    "mp_rlcraft_2d": render_mp_rlcraft_2d,
    "mp_gtnh_2d": render_mp_gtnh_2d,
    "mp_sky_2d": render_mp_sky_2d,
    "mp_atm_2d": render_mp_atm_2d,
}


def render_board_video(board_id, duration, out_mp4, preview_png=None):
    fn = BOARD_RENDERERS[board_id]
    if preview_png:
        img = Image.new("RGBA", (W, H), (8, 10, 18, 255))
        d = ImageDraw.Draw(img, "RGBA")
        fn(img, d, duration * 0.82, duration)
        img.convert("RGB").save(preview_png)
        print(f"[2D PREVIEW] {board_id} -> {preview_png}")
        return
    n_frames = max(1, int(round(duration * FPS)))
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
        "-video_track_timescale", "15360", out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in range(n_frames):
        t = f / FPS
        img = Image.new("RGBA", (W, H), (8, 10, 18, 255))
        d = ImageDraw.Draw(img, "RGBA")
        fn(img, d, t, duration)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg failed for {board_id}")
    print(f"[2D BOARD] {board_id}: {n_frames} frames ({duration:.2f}s @ {FPS}fps) -> {out_mp4}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--board", required=True, choices=list(BOARD_RENDERERS.keys()))
    p.add_argument("--duration", type=float, default=22.0)
    p.add_argument("--out", required=True)
    p.add_argument("--preview", action="store_true")
    args = p.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if args.preview:
        render_board_video(args.board, args.duration, None, preview_png=args.out)
    else:
        render_board_video(args.board, args.duration, args.out)


if __name__ == "__main__":
    main()
