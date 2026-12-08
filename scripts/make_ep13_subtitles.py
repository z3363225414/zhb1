#!/usr/bin/env python3
"""Generate ASS + SRT subtitles & 3D chapter badges for EP13 (zhb1)."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ass_time(t):
    t = max(0.0, float(t))
    h, m, s = int(t // 3600), int((t % 3600) // 60), int(t % 60)
    cs = int(round((t - math.floor(t)) * 100))
    if cs >= 100:
        cs = 0; s += 1
        if s >= 60: s = 0; m += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t):
    t = max(0.0, float(t))
    h, m, s = int(t // 3600), int((t % 3600) // 60), int(t % 60)
    ms = int(round((t - math.floor(t)) * 1000))
    if ms >= 1000:
        ms = 0; s += 1
        if s >= 60: s = 0; m += 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


BADGES_3D = {
    "mp_open_3d": ("EP13 · 四大传奇整合包拆解", "RLCraft · GTNH · SkyFactory · All the Mods"),
    "mp_gtnh_3d": ("02 · 格雷科技新视野（GTNH）", "十余级电压工业树  &  终极奇观「星门」"),
    "mp_sky_3d": ("03 · 空岛工厂（SkyFactory 4）", "一棵树一块泥土  →  云端资源树自动化帝国"),
    "mp_atm_3d": ("04 · 全模组系列（All the Mods）", "400+ 模组全能殿堂  &  终极「ATM 之星」"),
    "mp_ending_3d": ("EP13 · 四个宇宙，同一份创造力", "方块的边界，永远由玩家定义"),
}


def main(ep="ep13-modpacks"):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    out_dir = os.path.join(epdir, "out")
    os.makedirs(out_dir, exist_ok=True)
    ass_lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Narrator,Noto Sans CJK SC Bold,46,&H00F8FAFF,&H000000FF,&H000A0C12,&H90080A10,-1,0,0,0,100,100,1.2,0,1,3.2,1.6,2,90,90,46,1",
        "Style: BadgeTitle,Noto Sans CJK SC Bold,30,&H0074F4FF,&H000000FF,&H00080A12,&HA8080A14,-1,0,0,0,100,100,1.0,0,1,2.4,1.0,7,68,68,48,1",
        "Style: BadgeSub,Noto Sans CJK SC Bold,24,&H00E8EEF8,&H000000FF,&H00080A12,&HA8080A14,-1,0,0,0,100,100,0.8,0,1,2.0,1.0,7,68,68,86,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    srt_items = []
    for sc in tl["scenes"]:
        sid = sc["id"]
        if sid in BADGES_3D:
            bt, bs = BADGES_3D[sid]
            s0, s1 = sc["start"] + 0.35, max(sc["start"] + 1.35, sc["end"] - 0.35)
            ass_lines.append(f"Dialogue: 1,{ass_time(s0)},{ass_time(s1)},BadgeTitle,,0,0,0,,{{\\fad(350,350)}}{bt}")
            ass_lines.append(f"Dialogue: 1,{ass_time(s0)},{ass_time(s1)},BadgeSub,,0,0,0,,{{\\fad(350,350)}}{bs}")
    idx = 1
    for ln in tl.get("lines", []):
        st, et, txt = ln["start"], ln["end"], ln["sub"].strip()
        ass_lines.append(f"Dialogue: 2,{ass_time(st)},{ass_time(et)},Narrator,,0,0,0,,{{\\fad(80,80)}}{txt}")
        srt_items.append(f"{idx}\n{srt_time(st)} --> {srt_time(et)}\n{txt}\n")
        idx += 1
    ass_p = os.path.join(out_dir, "ep13-modpacks.ass")
    srt_p = os.path.join(out_dir, "ep13-modpacks-1080p60-完整.srt")
    open(ass_p, "w", encoding="utf-8").write("\n".join(ass_lines) + "\n")
    open(srt_p, "w", encoding="utf-8").write("\n".join(srt_items))
    print(f"[SUBS] Wrote {idx - 1} lines -> {ass_p} & {srt_p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ep13-modpacks")
