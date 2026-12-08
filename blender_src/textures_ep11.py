"""Procedural 16x16 / 32x32 crisp Minecraft-style PBR texture pack for EP11:
Twilight Forest, Ice and Fire: Dragons, and L_Ender's Cataclysm.
Uses only numpy + Pillow/PNG (works identically on Windows & headless Linux).
"""
import math
import os
import random
import bpy


def _make_img(name, size, pixel_fn):
    img = bpy.data.images.get(name)
    if img is not None:
        return img
    img = bpy.data.images.new(name, width=size, height=size, alpha=True)
    buf = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            r, g, b, a = pixel_fn(x, y, size)
            i = (y * size + x) * 4
            buf[i] = max(0.0, min(1.0, r))
            buf[i + 1] = max(0.0, min(1.0, g))
            buf[i + 2] = max(0.0, min(1.0, b))
            buf[i + 3] = max(0.0, min(1.0, a))
    img.pixels.foreach_set(buf)
    img.pack()
    return img


def _h(x, y, seed=0):
    v = math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453
    return v - math.floor(v)


def make_pbr_mat(name, tex_img=None, base_color=(0.5, 0.5, 0.5, 1.0),
                 roughness=0.55, metallic=0.0, emission_color=None,
                 emission_strength=0.0, bump_strength=0.12, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_color is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if tex_img is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = tex_img
        ti.interpolation = "Closest"  # razor-sharp crisp voxel pixels!
        ti.projection = "BOX"
        ti.projection_blend = 0.0
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if bump_strength > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_strength
            bmp.inputs["Distance"].default_value = 0.04
            nt.links.new(ti.outputs["Color"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_ep11_materials():
    """Create and return a rich dictionary of crisp PBR voxel materials for all 6 EP11 scenes."""
    # 1. Twilight Grass (lush deep emerald-teal moss)
    img_tw_grass = _make_img("Tex_TW_Grass", 16, lambda x, y, s: (
        0.09 + 0.07 * _h(x, y, 1),
        0.34 + 0.14 * _h(x, y, 2),
        0.22 + 0.09 * _h(x, y, 3),
        1.0
    ))
    # 2. Twilight Canopy Oak Bark
    img_tw_bark = _make_img("Tex_TW_Bark", 16, lambda x, y, s: (
        (0.14 if x % 4 == 0 else 0.21) + 0.05 * _h(x, y, 4),
        (0.11 if x % 4 == 0 else 0.16) + 0.04 * _h(x, y, 5),
        (0.09 if x % 4 == 0 else 0.13) + 0.04 * _h(x, y, 6),
        1.0
    ))
    # 3. Twilight Canopy Leaves (deep jade & teal)
    img_tw_leaf = _make_img("Tex_TW_Leaf", 16, lambda x, y, s: (
        0.05 + 0.05 * _h(x, y, 7),
        0.27 + 0.16 * _h(x, y, 8),
        0.20 + 0.14 * _h(x, y, 9),
        1.0
    ))
    # 4. Mossy Stone Bricks (Lich Tower & Ancient Ruins)
    def px_moss_brick(x, y, s):
        mortar = (y % 8 == 0) or (x % 8 == (0 if (y // 8) % 2 == 0 else 4))
        if mortar:
            return (0.11, 0.13, 0.14, 1.0)
        moss = _h(x, y, 11) > 0.72
        if moss:
            return (0.12, 0.30 + 0.10 * _h(x, y, 12), 0.17, 1.0)
        v = 0.24 + 0.10 * _h(x, y, 13)
        return (v * 0.92, v * 0.95, v * 1.05, 1.0)
    img_moss_brick = _make_img("Tex_Moss_Brick", 16, px_moss_brick)

    # 5. Fiery Swamp Mud / Obsidian Wet Rock
    def px_swamp_obsidian(x, y, s):
        vein = ((x + y) % 7 == 0 and _h(x, y, 21) > 0.45)
        if vein:
            return (0.38, 0.12, 0.05, 1.0)
        v = 0.06 + 0.05 * _h(x, y, 22)
        return (v, v * 0.85, v * 1.15, 1.0)
    img_swamp = _make_img("Tex_Swamp_Obs", 16, px_swamp_obsidian)

    # 6. Polished Blackstone / Nether Arena Bricks (Cataclysm Burning Arena)
    def px_blackstone(x, y, s):
        mortar = (y % 8 == 0) or (x % 8 == (0 if (y // 8) % 2 == 0 else 4))
        if mortar:
            return (0.04, 0.03, 0.05, 1.0)
        speck = _h(x, y, 31) > 0.86
        if speck:
            return (0.28, 0.18, 0.09, 1.0)  # gilded blackstone gold fleck
        v = 0.09 + 0.06 * _h(x, y, 32)
        return (v * 1.05, v * 0.90, v * 1.12, 1.0)
    img_blackstone = _make_img("Tex_Blackstone", 16, px_blackstone)

    # 7. Alpine Basalt & Snow Rock (Ice and Fire Mountain Peak)
    def px_alpine(x, y, s):
        v = 0.19 + 0.11 * _h(x, y, 41)
        return (v * 0.92, v * 0.96, v * 1.08, 1.0)
    img_alpine = _make_img("Tex_Alpine", 16, px_alpine)

    # 8. Dragon Scale (Fine Deep Crimson Scales)
    def px_dscale(x, y, s):
        n = _h(x, y, 51)
        scale_edge = ((x + (y // 2) * 2) % 4 == 0) and (y % 2 == 0)
        if scale_edge:
            return (0.20, 0.04, 0.03, 1.0)
        return (0.46 + 0.16 * n, 0.07 + 0.04 * n, 0.04 + 0.03 * n, 1.0)
    img_dscale = _make_img("Tex_DragonScale", 16, px_dscale)

    # 9. Gold Treasure Hoard Block (Brushed Rich Gilded Metal, no harsh cross)
    def px_gold(x, y, s):
        n = _h(x, y, 61)
        return (0.94, 0.72 + 0.14 * n, 0.16 + 0.08 * n, 1.0)
    img_gold = _make_img("Tex_Gold", 16, px_gold)

    mats = {
        "tw_grass": make_pbr_mat("M_TW_Grass", img_tw_grass, roughness=0.72, bump_strength=0.14),
        "tw_bark": make_pbr_mat("M_TW_Bark", img_tw_bark, roughness=0.82, bump_strength=0.18),
        "tw_leaf": make_pbr_mat("M_TW_Leaf", img_tw_leaf, roughness=0.68, bump_strength=0.10),
        "moss_brick": make_pbr_mat("M_Moss_Brick", img_moss_brick, roughness=0.58, bump_strength=0.16),
        "swamp_floor": make_pbr_mat("M_Swamp_Floor", img_swamp, roughness=0.18, metallic=0.12, coat=0.4, bump_strength=0.10),
        "blackstone": make_pbr_mat("M_Blackstone", img_blackstone, roughness=0.22, metallic=0.15, coat=0.35, bump_strength=0.12),
        "blackstone_matte": make_pbr_mat("M_Blackstone_Matte", img_blackstone, roughness=0.55, metallic=0.1, bump_strength=0.16),
        "alpine": make_pbr_mat("M_Alpine", img_alpine, roughness=0.68, bump_strength=0.18),
        "snow": make_pbr_mat("M_Snow", None, base_color=(0.86, 0.91, 0.98, 1.0), roughness=0.45, coat=0.15),
        "dragon_red": make_pbr_mat("M_Dragon_Red", img_dscale, roughness=0.38, metallic=0.22, coat=0.35, bump_strength=0.18),
        "dragon_wing": make_pbr_mat("M_Dragon_Wing", None, base_color=(0.32, 0.09, 0.05, 1.0), roughness=0.52, emission_color=(0.45, 0.10, 0.02), emission_strength=0.35),
        "dragon_belly": make_pbr_mat("M_Dragon_Belly", None, base_color=(0.76, 0.56, 0.30, 1.0), roughness=0.48),
        "hydra_scale": make_pbr_mat("M_Hydra_Scale", None, base_color=(0.08, 0.24, 0.28, 1.0), roughness=0.32, metallic=0.28, coat=0.4),
        "hydra_belly": make_pbr_mat("M_Hydra_Belly", None, base_color=(0.24, 0.50, 0.44, 1.0), roughness=0.40),
        "lich_robe": make_pbr_mat("M_Lich_Robe", None, base_color=(0.22, 0.08, 0.36, 1.0), roughness=0.55, metallic=0.1),
        "bone": make_pbr_mat("M_Bone", None, base_color=(0.85, 0.83, 0.76, 1.0), roughness=0.52),
        "gold": make_pbr_mat("M_Gold", img_gold, roughness=0.20, metallic=0.92, bump_strength=0.08),
        "obsidian_mirror": make_pbr_mat("M_Obsidian_Mirror", None, base_color=(0.04, 0.035, 0.07, 1.0), roughness=0.12, metallic=0.25, coat=0.65),
        "netherite": make_pbr_mat("M_Netherite", None, base_color=(0.14, 0.12, 0.15, 1.0), roughness=0.26, metallic=0.88),
        "ignis_armor": make_pbr_mat("M_Ignis_Armor", None, base_color=(0.18, 0.14, 0.16, 1.0), roughness=0.22, metallic=0.92, coat=0.3),

        # Rich saturated emissive magical materials (calibrated for AgX — vivid color, zero white blowout!)
        "portal_tw": make_pbr_mat("M_Portal_TW", None, base_color=(0.06, 0.68, 0.85, 1.0), roughness=0.10,
                                  emission_color=(0.05, 0.72, 0.92), emission_strength=4.2),
        "diamond": make_pbr_mat("M_Diamond", None, base_color=(0.15, 0.85, 1.0, 1.0), roughness=0.06, metallic=0.25,
                                emission_color=(0.12, 0.86, 1.0), emission_strength=3.6),
        "firefly": make_pbr_mat("M_Firefly", None, base_color=(0.75, 1.0, 0.25, 1.0), roughness=0.1,
                                emission_color=(0.72, 1.0, 0.20), emission_strength=8.0),
        "lich_shield": make_pbr_mat("M_Lich_Shield", None, base_color=(0.18, 0.55, 1.0, 1.0), roughness=0.12,
                                    emission_color=(0.16, 0.52, 1.0), emission_strength=3.8),
        "lich_orb": make_pbr_mat("M_Lich_Orb", None, base_color=(0.76, 0.16, 1.0, 1.0), roughness=0.1,
                                 emission_color=(0.76, 0.14, 1.0), emission_strength=6.5),
        "lava_glow": make_pbr_mat("M_Lava_Glow", None, base_color=(1.0, 0.22, 0.02, 1.0), roughness=0.25,
                                  emission_color=(1.0, 0.22, 0.02), emission_strength=4.8),
        "lava_sea": make_pbr_mat("M_Lava_Sea", None, base_color=(0.75, 0.14, 0.02, 1.0), roughness=0.35,
                                 emission_color=(0.90, 0.18, 0.02), emission_strength=2.2),
        "fire_blade": make_pbr_mat("M_Fire_Blade", None, base_color=(1.0, 0.28, 0.03, 1.0), roughness=0.18, metallic=0.72,
                                   emission_color=(1.0, 0.26, 0.02), emission_strength=4.6),
        "ice_blade": make_pbr_mat("M_Ice_Blade", None, base_color=(0.14, 0.72, 1.0, 1.0), roughness=0.10, metallic=0.58,
                                  emission_color=(0.10, 0.70, 1.0), emission_strength=4.4),
        "bolt_blade": make_pbr_mat("M_Bolt_Blade", None, base_color=(0.56, 0.16, 1.0, 1.0), roughness=0.14, metallic=0.72,
                                   emission_color=(0.58, 0.16, 1.0), emission_strength=4.8),
        "soul_fire": make_pbr_mat("M_Soul_Fire", None, base_color=(0.04, 0.76, 1.0, 1.0), roughness=0.12,
                                  emission_color=(0.04, 0.78, 1.0), emission_strength=5.2),
        "flower_gold": make_pbr_mat("M_Flower_Gold", None, base_color=(1.0, 0.82, 0.18, 1.0), roughness=0.4,
                                    emission_color=(1.0, 0.78, 0.15), emission_strength=1.2),
        "flower_rose": make_pbr_mat("M_Flower_Rose", None, base_color=(0.95, 0.22, 0.32, 1.0), roughness=0.4,
                                    emission_color=(0.95, 0.18, 0.28), emission_strength=1.0),
        "flower_cyan": make_pbr_mat("M_Flower_Cyan", None, base_color=(0.35, 0.88, 1.0, 1.0), roughness=0.4,
                                    emission_color=(0.30, 0.85, 1.0), emission_strength=1.4),
    }
    return mats
