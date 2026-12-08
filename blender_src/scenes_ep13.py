"""All 5 Blender 4.2 Cycles 3D Cinema Scenes for EP13 (zhb1 - Four Legendary Modpacks):
  1. mp_open_3d   - Four Modpack Totems Panoramic Terrace (RLCraft / GTNH / SkyFactory / ATM)
  2. mp_gtnh_3d   - GTNH High-Voltage Industrial Plant & Stargate Portal Activation
  3. mp_sky_3d    - SkyFactory 4 Sunlit Cloud-Sea Resource Tree Orchards (Iron / Gold / Diamond Trees)
  4. mp_atm_3d    - All the Mods Sanctuary & Rotating Multi-Faceted ATM Star
  5. mp_ending_3d - Sunset Horizon Pullback over all 4 Legendary Modpack Monuments
"""
import math
import random
import bpy
from mathutils import Vector

from textures_ep11 import build_ep11_materials, make_pbr_mat
from voxel_kit import (
    add_box, add_cylinder, add_light, add_empty,
    set_world_sky, keyframe_steadicam, build_voxel_greatsword,
)


def build_mp_materials():
    mats = build_ep11_materials()
    mats.update({
        "steel": make_pbr_mat("M_MP_Steel", None, base_color=(0.38, 0.42, 0.48, 1.0), roughness=0.26, metallic=0.88),
        "copper": make_pbr_mat("M_MP_Copper", None, base_color=(0.82, 0.44, 0.24, 1.0), roughness=0.24, metallic=0.90),
        "iron_leaf": make_pbr_mat("M_MP_IronLeaf", None, base_color=(0.76, 0.80, 0.86, 1.0), roughness=0.35, metallic=0.65,
                                  emission_color=(0.70, 0.80, 0.95), emission_strength=0.9),
        "gold_leaf": make_pbr_mat("M_MP_GoldLeaf", None, base_color=(0.98, 0.78, 0.22, 1.0), roughness=0.28, metallic=0.80,
                                  emission_color=(1.0, 0.72, 0.14), emission_strength=1.4),
        "dia_leaf": make_pbr_mat("M_MP_DiaLeaf", None, base_color=(0.24, 0.88, 1.0, 1.0), roughness=0.18, metallic=0.45,
                                 emission_color=(0.18, 0.84, 1.0), emission_strength=2.6),
        "atm_star": make_pbr_mat("M_MP_ATMStar", None, base_color=(1.0, 0.84, 0.30, 1.0), roughness=0.08, metallic=0.85,
                                 emission_color=(1.0, 0.76, 0.20), emission_strength=4.8),
        "stargate_vortex": make_pbr_mat("M_MP_SGVortex", None, base_color=(0.12, 0.68, 1.0, 1.0), roughness=0.08,
                                        emission_color=(0.10, 0.72, 1.0), emission_strength=4.5),
        "cloud": make_pbr_mat("M_MP_Cloud", None, base_color=(0.94, 0.92, 0.96, 1.0), roughness=0.92,
                              emission_color=(0.95, 0.80, 0.65), emission_strength=0.25),
        "crimson_glow": make_pbr_mat("M_MP_CrimsonGlow", None, base_color=(0.95, 0.16, 0.14, 1.0), roughness=0.2,
                                     emission_color=(0.95, 0.14, 0.12), emission_strength=4.6),
        "pipe_glow": make_pbr_mat("M_MP_PipeGlow", None, base_color=(0.22, 0.92, 0.56, 1.0), roughness=0.18,
                                  emission_color=(0.16, 0.88, 0.48), emission_strength=3.6),
    })
    return mats


def _fresh_mp():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col_w = bpy.data.collections.new("World")
    col_h = bpy.data.collections.new("Hero")
    col_l = bpy.data.collections.new("LightsCam")
    for c in (col_w, col_h, col_l):
        scene.collection.children.link(c)
    return scene, col_w, col_h, col_l, build_mp_materials()


def _add_stepped_peak(name, px, py, base_z, w, h, mats, col):
    add_box(f"{name}_t1", (px, py, base_z + h * 0.22), (w, w * 0.85, h * 0.44), mats["alpine"], col)
    add_box(f"{name}_t2", (px, py, base_z + h * 0.56), (w * 0.66, w * 0.58, h * 0.34), mats["alpine"], col)
    add_box(f"{name}_t3", (px, py, base_z + h * 0.84), (w * 0.36, w * 0.32, h * 0.24), mats["snow"], col)


def _add_stargate(name, loc, radius, mats, col):
    root = add_empty(name, loc, col)
    n_seg = 12
    for i in range(n_seg):
        a = i * (2 * math.pi / n_seg)
        sx = math.cos(a) * radius
        sz = math.sin(a) * radius
        add_box(f"{name}_seg{i}", (sx, 0, sz), (1.15, 0.95, 1.55), mats["steel"], col, rot=(0, -a, 0), bevel=0.03).parent = root
        if i % 2 == 0:
            add_box(f"{name}_chev{i}", (math.cos(a) * (radius + 0.55), -0.35, math.sin(a) * (radius + 0.55)),
                    (0.55, 0.45, 0.55), mats["gold"], col, rot=(0, -a, 0)).parent = root
            add_box(f"{name}_glow{i}", (math.cos(a) * (radius + 0.55), -0.58, math.sin(a) * (radius + 0.55)),
                    (0.32, 0.14, 0.32), mats["lava_glow"], col, rot=(0, -a, 0)).parent = root
    vortex = add_cylinder(f"{name}_vortex", (0, 0, 0), radius - 0.55, 0.16, mats["stargate_vortex"], col, verts=24, rot=(math.pi / 2, 0, 0))
    vortex.parent = root
    return root, vortex


def _add_resource_tree(name, loc, leaf_mat, mats, col):
    root = add_empty(name, loc, col)
    add_box(f"{name}_pot", (0, 0, 0.45), (2.2, 2.2, 0.9), mats["blackstone"], col, bevel=0.03).parent = root
    add_box(f"{name}_soil", (0, 0, 0.95), (1.8, 1.8, 0.2), mats["tw_grass"], col).parent = root
    add_box(f"{name}_trunk", (0, 0, 2.5), (0.75, 0.75, 3.0), mats["tw_bark"], col).parent = root
    add_box(f"{name}_c1", (0, 0, 4.3), (3.4, 3.4, 1.4), leaf_mat, col, bevel=0.03).parent = root
    add_box(f"{name}_c2", (0, 0, 5.4), (2.2, 2.2, 1.1), leaf_mat, col, bevel=0.03).parent = root
    add_box(f"{name}_c3", (0, 0, 6.2), (1.1, 1.1, 0.8), leaf_mat, col, bevel=0.02).parent = root
    return root


def _add_atm_star(name, loc, scale, mats, col):
    root = add_empty(name, loc, col)
    root.scale = (scale, scale, scale)
    # Multi-axis interlocking crystalline golden star!
    add_box(f"{name}_c1", (0, 0, 0), (1.5, 1.5, 1.5), mats["atm_star"], col, rot=(0.78, 0.78, 0), bevel=0.04).parent = root
    add_box(f"{name}_c2", (0, 0, 0), (0.55, 0.55, 3.1), mats["atm_star"], col, bevel=0.03).parent = root
    add_box(f"{name}_c3", (0, 0, 0), (3.1, 0.55, 0.55), mats["atm_star"], col, bevel=0.03).parent = root
    add_box(f"{name}_c4", (0, 0, 0), (0.55, 3.1, 0.55), mats["atm_star"], col, bevel=0.03).parent = root
    add_box(f"{name}_core", (0, 0, 0), (1.05, 1.05, 1.05), mats["soul_fire"], col, rot=(0.4, 0.5, 0.6)).parent = root
    return root


# ==============================================================================
# SCENE 1: mp_open_3d — Four Legendary Modpack Totems Panoramic Terrace
# ==============================================================================
def build_mp_open_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_mp()
    set_world_sky(
        scene,
        horizon_col=(0.30, 0.16, 0.28),
        zenith_col=(0.03, 0.04, 0.12),
        strength=0.90,
        mist_start=18.0, mist_depth=105.0,
        mist_col=(0.14, 0.09, 0.18), mist_fac=0.25,
    )
    add_box("Terrace", (0, 2, -0.5), (38, 22, 1.0), mats["obsidian_mirror"], col_w)
    add_box("Valley", (0, 48, -11.0), (180, 120, 2.0), mats["alpine"], col_w)
    for i, (px, py, pw, ph) in enumerate([(-42, 54, 26, 26), (-14, 64, 30, 34), (16, 60, 28, 30), (40, 50, 24, 24)]):
        _add_stepped_peak(f"MPPeak_{i}", px, py, -11.0, pw, ph, mats, col_w)

    # 4 Modpack Monuments side-by-side:
    # 1. RLCraft (-9): Crimson Survival Greatsword
    add_box("P1", (-9.0, 2.5, 0.5), (3.8, 3.8, 1.0), mats["blackstone"], col_w, bevel=0.03)
    sw1 = build_voxel_greatsword("RLBlade", col_h, mats["crimson_glow"], mats["netherite"], mats["gold"], length=3.2)
    sw1.location = (-9.0, 2.5, 2.5)
    add_light("L1", "POINT", (-9.0, 1.0, 3.4), 380.0, (1.0, 0.22, 0.18), col_l, size=1.4)

    # 2. GTNH (-3): Miniature Glowing Stargate
    add_box("P2", (-3.0, 3.2, 0.5), (4.2, 4.2, 1.0), mats["steel"], col_w, bevel=0.03)
    sg, _ = _add_stargate("MiniSG", (-3.0, 3.2, 3.4), 2.1, mats, col_h)
    add_light("L2", "POINT", (-3.0, 1.4, 3.6), 420.0, (0.14, 0.78, 1.0), col_l, size=1.6)

    # 3. SkyFactory (+3): Glowing Diamond Resource Tree
    t3 = _add_resource_tree("MiniSkyTree", (3.0, 3.2, 0.0), mats["dia_leaf"], mats, col_h)
    add_light("L3", "POINT", (3.0, 1.4, 4.0), 380.0, (0.20, 0.90, 1.0), col_l, size=1.6)

    # 4. ATM (+9): Rotating ATM Star
    add_box("P4", (9.0, 2.5, 0.5), (3.8, 3.8, 1.0), mats["blackstone"], col_w, bevel=0.03)
    star4 = _add_atm_star("MiniATMStar", (9.0, 2.5, 3.6), 0.75, mats, col_h)
    add_light("L4", "POINT", (9.0, 1.0, 3.8), 440.0, (1.0, 0.78, 0.22), col_l, size=1.5)

    add_light("OpenSun", "SUN", (-20, 24, 16), 3.0, (1.0, 0.68, 0.45), col_l, size=4.5, rot=(1.2, -0.15, 2.4))

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        sw1.rotation_euler = (0, 0, u * math.pi * 2.0)
        star4.rotation_euler = (u * math.pi * 2.0, u * math.pi * 3.0, 0)
        sw1.keyframe_insert("rotation_euler", frame=fr)
        star4.keyframe_insert("rotation_euler", frame=fr)

    def cam_pos(u):
        return (-10.0 + 20.0 * u, -13.5 - 3.0 * math.sin(u * math.pi), 4.2 + 1.8 * u)

    def cam_tgt(u):
        return (-3.5 + 7.0 * u, 2.8, 3.1)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0)
    return scene


# ==============================================================================
# SCENE 2: mp_gtnh_3d — GTNH Mega Industrial Complex & Stargate Activation
# ==============================================================================
def build_mp_gtnh_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_mp()
    set_world_sky(
        scene,
        horizon_col=(0.06, 0.14, 0.24),
        zenith_col=(0.01, 0.02, 0.06),
        strength=0.65,
        mist_start=14.0, mist_depth=72.0,
        mist_col=(0.04, 0.09, 0.16), mist_fac=0.25,
    )

    add_box("FactoryFloor", (0, 0, -0.5), (120, 120, 1.0), mats["obsidian_mirror"], col_w)
    # High-voltage Steel Reactor Towers & Glowing Power Conduits flanking the Stargate
    for sx in (-9.5, 9.5):
        add_box(f"Reactor_{sx}", (sx, 5.0, 5.5), (4.2, 4.2, 11.0), mats["steel"], col_w, bevel=0.04)
        for zc in (2.2, 5.4, 8.6):
            add_box(f"Coil_{sx}_{zc}", (sx, 5.0, zc), (4.7, 4.7, 0.65), mats["copper"], col_w)
        add_box(f"Conduit_{sx}", (sx * 0.55, 2.5, 0.25), (8.2, 0.65, 0.5), mats["soul_fire"], col_h)

    # Grand Stepped Stargate Platform + Monumental Stargate!
    add_box("SGDeck1", (0, 2.5, 0.4), (11.0, 6.0, 0.8), mats["steel"], col_w, bevel=0.03)
    add_box("SGDeck2", (0, 2.5, 1.0), (8.6, 4.4, 0.4), mats["gold"], col_w, bevel=0.02)
    sg_root, sg_vortex = _add_stargate("GTNH_Stargate", (0, 2.5, 6.0), 4.6, mats, col_h)

    # Orbiting HV Energy Rings around the Stargate
    ring_orbit = add_empty("HVOrbit", (0, 2.5, 6.0), col_h)
    for k in range(6):
        a = k * (math.pi / 3)
        add_box(f"HVNode_{k}", (math.cos(a) * 6.4, 0, math.sin(a) * 6.4), (0.55, 0.55, 0.55), mats["gold"], col_h).parent = ring_orbit

    sg_light = add_light("SGGlow", "POINT", (0, -0.5, 6.0), 1200.0, (0.12, 0.78, 1.0), col_l, size=2.6)
    add_light("WarmInd", "POINT", (-8, -2, 6), 450.0, (1.0, 0.52, 0.14), col_l, size=2.0)
    add_light("TopInd", "AREA", (0, -4, 14), 520.0, (0.75, 0.88, 1.0), col_l, size=10.0)

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        # Stargate vortex expands open smoothly between u=0.25..0.48!
        vu = max(0.0, min(1.0, (u - 0.22) / 0.24))
        ev = vu * vu * (3.0 - 2.0 * vu)
        s = 0.001 + 0.999 * ev
        sg_vortex.scale = (s, 1.0, s)
        sg_vortex.keyframe_insert("scale", frame=fr)
        sg_light.data.energy = 260.0 + 1300.0 * ev + 180.0 * math.sin(u * 16.0) * ev
        sg_light.data.keyframe_insert("energy", frame=fr)
        ring_orbit.rotation_euler = (0, u * math.pi * 2.0, 0)
        ring_orbit.keyframe_insert("rotation_euler", frame=fr)

    def cam_pos(u):
        ang = -2.05 + u * 1.0
        r = 16.5 - 3.5 * u
        return (math.cos(ang) * r, math.sin(ang) * r + 2.0, 3.6 + 2.6 * u)

    def cam_tgt(u):
        return (0.0, 2.5, 5.4)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 30.0 + 4.0 * u)
    return scene


# ==============================================================================
# SCENE 3: mp_sky_3d — SkyFactory 4 Sunlit Cloud-Sea Resource Tree Factory
# ==============================================================================
def build_mp_sky_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_mp()
    set_world_sky(
        scene,
        horizon_col=(0.94, 0.62, 0.34),
        zenith_col=(0.12, 0.28, 0.56),
        strength=1.08,
        mist_start=20.0, mist_depth=115.0,
        mist_col=(0.68, 0.48, 0.34), mist_fac=0.24,
    )
    # Sunlit cloud sea extending to horizon
    add_box("CloudFloor", (0, 20, -11.0), (240, 240, 2.0), mats["cloud"], col_w)
    rng = random.Random(44)
    for i in range(32):
        add_box(f"SkyCloud_{i}", (rng.uniform(-70, 70), rng.uniform(-30, 80), -7.5 + rng.uniform(-1.5, 2.0)),
                (rng.uniform(10, 22), rng.uniform(8, 16), 2.0), mats["cloud"], col_w)

    # Automated SkyFactory Platform + Conveyor Pipes + 3 Iconic Resource Trees!
    add_box("SkyDeck", (0, 1.5, -0.5), (18, 12, 1.0), mats["steel"], col_w, bevel=0.04)
    add_box("SkyRim", (0, 1.5, -1.2), (18.6, 12.6, 0.5), mats["copper"], col_w)
    # Glowing item pipes linking all 3 trees to central automated storage core
    add_box("PipeMain", (0, -2.2, 0.35), (12.5, 0.45, 0.45), mats["pipe_glow"], col_h)
    add_box("StorageCore", (0, -2.5, 1.4), (2.4, 2.4, 2.4), mats["steel"], col_w, bevel=0.03)
    add_box("StorageScreen", (0, -3.72, 1.5), (1.6, 0.10, 1.2), mats["soul_fire"], col_h)

    t_iron = _add_resource_tree("IronTree", (-5.5, 2.2, 0.0), mats["iron_leaf"], mats, col_h)
    t_gold = _add_resource_tree("GoldTree", (0.0,  2.8, 0.0), mats["gold_leaf"], mats, col_h)
    t_dia  = _add_resource_tree("DiaTree",  (5.5,  2.2, 0.0), mats["dia_leaf"],  mats, col_h)

    # Floating glowing resource orbs streaming along the pipe!
    orbs = []
    for k in range(9):
        om = [mats["iron_leaf"], mats["gold"], mats["diamond"]][k % 3]
        o = add_box(f"ResOrb_{k}", (-5.5 + k * 1.3, -2.2, 0.85), (0.38, 0.38, 0.38), om, col_h, rot=(0.5, 0.6, 0.4))
        orbs.append((o, k))

    add_light("SkySun", "SUN", (-24, 22, 16), 4.2, (1.0, 0.76, 0.46), col_l, size=3.5, rot=(1.1, -0.2, 2.3))
    add_light("DiaGlow", "POINT", (5.5, 0.8, 4.8), 420.0, (0.20, 0.88, 1.0), col_l, size=1.8)
    add_light("GoldGlow", "POINT", (0.0, 1.0, 5.0), 420.0, (1.0, 0.74, 0.18), col_l, size=1.8)

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        for o, k in orbs:
            f = (u * 3.0 + k / 9.0) % 1.0
            ox = -5.8 + f * 11.6
            o.location = (ox, -2.2, 0.85 + 0.14 * math.sin(u * 14.0 + k))
            o.rotation_euler = (0.5, u * 10.0 + k, 0.4)
            o.keyframe_insert("location", frame=fr)
            o.keyframe_insert("rotation_euler", frame=fr)

    def cam_pos(u):
        ang = -2.10 + u * 1.15
        r = 16.5 - 2.0 * math.sin(u * math.pi)
        return (math.cos(ang) * r, math.sin(ang) * r + 1.0, 4.8 + 1.8 * u)

    def cam_tgt(u):
        return (0.0, 1.8, 3.2)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0)
    return scene


# ==============================================================================
# SCENE 4: mp_atm_3d — All the Mods Sanctuary & Rotating Multi-Faceted ATM Star
# ==============================================================================
def build_mp_atm_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_mp()
    set_world_sky(
        scene,
        horizon_col=(0.14, 0.08, 0.24),
        zenith_col=(0.02, 0.02, 0.06),
        strength=0.55,
        mist_start=12.0, mist_depth=58.0,
        mist_col=(0.09, 0.05, 0.16), mist_fac=0.22,
    )

    add_box("ATMHall", (0, 0, -0.25), (60, 60, 0.5), mats["obsidian_mirror"], col_w)
    add_cylinder("ATMRing1", (0, 0, 0.04), 4.8, 0.06, mats["atm_star"], col_w, verts=32)
    add_cylinder("ATMRing2", (0, 0, 0.06), 3.1, 0.06, mats["soul_fire"], col_w, verts=32)

    # 4 Converging Tech & Magic Pylons feeding energy beams into the ATM Star!
    pylon_mats = [mats["fire_blade"], mats["soul_fire"], mats["bolt_blade"], mats["pipe_glow"]]
    for k in range(4):
        a = k * (math.pi / 2) + math.pi / 4
        px, py = math.cos(a) * 6.4, math.sin(a) * 6.4
        add_box(f"Pylon_{k}", (px, py, 3.2), (1.4, 1.4, 6.4), mats["blackstone"], col_w, bevel=0.04)
        add_box(f"PylonCap_{k}", (px, py, 6.6), (1.0, 1.0, 1.0), pylon_mats[k], col_h)
        # Converging energy beam toward central star at (0, 0, 4.4)
        add_box(f"Beam_{k}", (px * 0.5, py * 0.5, 5.5), (0.16, 6.6, 0.16), pylon_mats[k], col_h,
                rot=(0.34, 0, a - math.pi / 2))

    star = _add_atm_star("HeroATMStar", (0, 0, 4.4), 1.35, mats, col_h)
    add_light("StarCoreLight", "POINT", (0, -1.8, 4.6), 950.0, (1.0, 0.78, 0.28), col_l, size=2.2)
    add_light("MagicBack", "POINT", (0, 4.0, 6.0), 550.0, (0.58, 0.26, 1.0), col_l, size=2.4)

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        star.rotation_euler = (u * math.pi * 2.0, u * math.pi * 3.0, u * math.pi * 1.5)
        star.location = (0, 0, 4.4 + 0.35 * math.sin(u * math.pi * 4.0))
        star.keyframe_insert("rotation_euler", frame=fr)
        star.keyframe_insert("location", frame=fr)

    def cam_pos(u):
        ang = -2.2 + u * 1.4
        r = 12.2 - 1.8 * math.sin(u * math.pi)
        return (math.cos(ang) * r, math.sin(ang) * r, 3.4 + 1.8 * math.sin(u * math.pi))

    def cam_tgt(u):
        return (0.0, 0.0, 4.3)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0)
    return scene


# ==============================================================================
# SCENE 5: mp_ending_3d — Grand Sunset Pullback Over All 4 Modpack Monuments
# ==============================================================================
def build_mp_ending_3d(total_frames):
    scene = build_mp_open_3d(total_frames)
    # Replace camera with grand symmetric pullback & rise over all 4 glowing totems
    col_l = bpy.data.collections["LightsCam"]
    if scene.camera:
        bpy.data.objects.remove(scene.camera, do_unlink=True)

    def cam_pos(u):
        return (-1.5 + 3.0 * u, -13.0 - 9.5 * u, 3.8 + 4.4 * u)

    def cam_tgt(u):
        return (0.0, 2.8, 3.2 + 0.8 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0 - 4.0 * u)
    return scene


SCENE_BUILDERS = {
    "mp_open_3d": build_mp_open_3d,
    "mp_gtnh_3d": build_mp_gtnh_3d,
    "mp_sky_3d": build_mp_sky_3d,
    "mp_atm_3d": build_mp_atm_3d,
    "mp_ending_3d": build_mp_ending_3d,
}
