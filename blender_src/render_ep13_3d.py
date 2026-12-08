"""CLI Entrypoint for rendering any of the 5 EP13 (zhb1) Blender 4.2 3D scenes."""
import argparse
import os
import sys
import bpy

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from scenes_ep13 import SCENE_BUILDERS
from voxel_kit import configure_render


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--scene", required=True, choices=list(SCENE_BUILDERS.keys()))
    p.add_argument("--mode", choices=["preview", "range"], default="preview")
    p.add_argument("--engine", choices=["CYCLES", "BLENDER_EEVEE_NEXT"], default="CYCLES")
    p.add_argument("--device", choices=["CPU", "CUDA", "OPTIX"], default="CPU")
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--total-frames", type=int, default=900)
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=900)
    p.add_argument("--samples", type=int, default=6)
    p.add_argument("--adaptive", type=float, default=0.07)
    p.add_argument("--bounces", type=int, default=2)
    p.add_argument("--frames", type=str, default="360")
    p.add_argument("--outdir", type=str, required=True)
    return p.parse_args(argv)


def main():
    args = parse_args()
    scene = SCENE_BUILDERS[args.scene](args.total_frames)
    configure_render(
        scene, fps=args.fps, total_frames=args.total_frames,
        device_pref=args.device, samples=args.samples, engine=args.engine,
        adaptive_threshold=args.adaptive, max_bounces=args.bounces,
    )
    os.makedirs(args.outdir, exist_ok=True)
    if args.mode == "preview":
        for fr in [int(x.strip()) for x in args.frames.split(",") if x.strip()]:
            fr = max(1, min(args.total_frames, fr))
            scene.frame_set(fr)
            out_p = os.path.join(args.outdir, f"{args.scene}_f{fr:04d}.png")
            scene.render.filepath = out_p
            bpy.ops.render.render(write_still=True)
            print(f"[PREVIEW] {args.scene} f{fr:04d} -> {out_p}", flush=True)
    else:
        s_fr, e_fr = max(1, args.start), min(args.total_frames, args.end)
        idx = 0
        for fr in range(s_fr, e_fr + 1):
            scene.frame_set(fr)
            scene.render.filepath = os.path.join(args.outdir, f"frame_{idx:04d}.png")
            bpy.ops.render.render(write_still=True)
            idx += 1
        print(f"[RANGE] {args.scene} rendered {idx} frames ({s_fr}..{e_fr}) -> {args.outdir}", flush=True)


if __name__ == "__main__":
    main()
