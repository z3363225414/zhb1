#!/usr/bin/env python3
"""Generic documentary sound & cine-score cues builder from real timeline.json."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(ep):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    cues = []
    moods = ["bloom", "beyond", "chain", "question", "beyond", "chain", "peak", "chain", "outro"]

    def add(t, sfx, scene, name=None):
        item = {"t": round(float(t), 3), "sfx": sfx, "scene": scene}
        if name:
            item["name"] = name
        cues.append(item)

    n = len(tl["scenes"])
    for idx, sc in enumerate(tl["scenes"]):
        sid = sc["id"]
        t0 = sc["start"]
        mood = "outro" if idx == n - 1 else moods[min(idx, len(moods) - 2)]
        add(max(0.2, t0 + 0.1), "score", sid, mood)
        if idx > 0:
            add(max(0.0, t0 - 0.12), "whoosh", sid)
        if idx == 0:
            add(t0 + 1.2, "swell", sid)
        elif idx == n - 1:
            add(t0 + 0.3, "swell", sid)
        elif idx % 2 == 1:
            add(t0 + 0.4, "ding", sid)
        else:
            add(t0 + 0.4, "braam" if idx >= n - 3 else "equip", sid)

    cues.sort(key=lambda c: c["t"])
    out_p = os.path.join(epdir, "data", "cues.json")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    with open(out_p, "w", encoding="utf-8") as f:
        json.dump(cues, f, ensure_ascii=False, indent=1)
    print(f"[CUES] Generated {len(cues)} cues -> {out_p}")


if __name__ == "__main__":
    main(sys.argv[1])
