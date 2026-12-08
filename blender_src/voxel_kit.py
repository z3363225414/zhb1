"""Clean Blender 4.2 voxel geometry, beveled block builder, Steadicam quaternion
rig, and Cycles/EEVEE cinema renderer helper for EP11.
"""
import math
import bpy
from mathutils import Vector, Quaternion


def add_box(name, loc, scale, mat, col, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if obj.users_collection:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
    col.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
    return obj


def add_cylinder(name, loc, radius, depth, mat, col, verts=16, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def add_light(name, kind, loc, energy, color, col, size=1.0, rot=(0, 0, 0)):
    ldata = bpy.data.lights.new(name, type=kind)
    ldata.energy = energy
    ldata.color = color
    if kind == "POINT":
        ldata.shadow_soft_size = size
    elif kind == "AREA":
        ldata.size = size
    elif kind == "SUN":
        ldata.angle = math.radians(size)
    obj = bpy.data.objects.new(name, ldata)
    obj.location = loc
    obj.rotation_euler = rot
    col.objects.link(obj)
    return obj


def add_empty(name, loc, col):
    obj = bpy.data.objects.new(name, None)
    obj.location = loc
    col.objects.link(obj)
    return obj


def set_world_sky(scene, horizon_col, zenith_col, strength=0.65, mist_start=12.0, mist_depth=75.0, mist_col=(0.06, 0.09, 0.12), mist_fac=0.22):
    world = bpy.data.worlds.new("EP11World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.05
    mr.inputs["From Max"].default_value = 0.55
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*horizon_col, 1.0)
    mix.inputs["B"].default_value = (*zenith_col, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")

    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Mist Pass for lush atmospheric depth without expensive 3D Volume Scatter
    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.start = mist_start
    world.mist_settings.depth = mist_depth
    world.mist_settings.falloff = "QUADRATIC"

    scene.use_nodes = True
    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    mm = cnt.nodes.new("CompositorNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = mist_fac
    cnt.links.new(rl.outputs["Mist"], mm.inputs[0])
    fog = cnt.nodes.new("CompositorNodeMixRGB")
    fog.blend_type = "MIX"
    fog.inputs[2].default_value = (*mist_col, 1.0)
    cnt.links.new(mm.outputs["Value"], fog.inputs["Fac"])
    cnt.links.new(rl.outputs["Image"], fog.inputs[1])

    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 1.35
    glare.size = 7
    glare.mix = -0.28

    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(fog.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])


def configure_render(scene, fps=60, total_frames=600, device_pref="CPU",
                     samples=8, engine="CYCLES", adaptive_threshold=0.06,
                     max_bounces=2, exposure=0.22):
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = exposure

    if engine == "BLENDER_EEVEE_NEXT":
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = max(12, samples * 2)
        scene.eevee.use_raytracing = True
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.40
    else:
        scene.render.engine = "CYCLES"
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.42
        c = scene.cycles
        c.samples = samples
        c.use_adaptive_sampling = True
        c.adaptive_threshold = adaptive_threshold
        c.use_denoising = True
        try:
            c.denoiser = "OPENIMAGEDENOISE"
            c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except Exception:
            pass
        c.max_bounces = max_bounces
        c.diffuse_bounces = 1
        c.glossy_bounces = 1
        c.transmission_bounces = 1
        c.volume_bounces = 0
        c.transparent_max_bounces = 2
        c.caustics_reflective = False
        c.caustics_refractive = False
        c.sample_clamp_indirect = 5.5
        c.device = "CPU"
        if device_pref in ("CUDA", "OPTIX"):
            try:
                prefs = bpy.context.preferences.addons["cycles"].preferences
                prefs.compute_device_type = device_pref
                prefs.get_devices()
                if any(d.type == device_pref for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = (d.type == device_pref)
                    c.device = "GPU"
            except Exception:
                pass


def keyframe_steadicam(scene, col, total_frames, pos_fn, tgt_fn, lens_fn=None):
    """Quaternion-safe continuous Steadicam (zero 180-deg gimbal flip under motion blur)."""
    cdata = bpy.data.cameras.new("Steadicam")
    cdata.lens = 35.0
    cdata.clip_start = 0.1
    cdata.clip_end = 400.0
    cam = bpy.data.objects.new("Steadicam", cdata)
    col.objects.link(cam)
    cam.rotation_mode = "QUATERNION"
    scene.camera = cam

    prev_q = None
    for fr in range(1, total_frames + 1):
        u = (fr - 1) / max(1, total_frames - 1)
        p = Vector(pos_fn(u))
        t = Vector(tgt_fn(u))
        direction = t - p
        if direction.length < 1e-4:
            direction = Vector((0, 1, 0))
        q = direction.to_track_quat("-Z", "Y")
        if prev_q is not None and prev_q.dot(q) < 0.0:
            q = -q
        prev_q = q.copy()
        cam.location = p
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=fr)
        cam.keyframe_insert("rotation_quaternion", frame=fr)
        if lens_fn is not None:
            cdata.lens = float(lens_fn(u))
            cdata.keyframe_insert("lens", frame=fr)

    return cam


def build_voxel_greatsword(name, col, blade_mat, hilt_mat, accent_mat, length=3.4):
    """Detailed sculpted voxel greatsword for museum-grade 360° Cycles showcase."""
    root = add_empty(name, (0, 0, 0), col)
    # Pommel & Grip
    parts = [
        ("Pommel", (0, 0, -0.75), (0.28, 0.28, 0.28), accent_mat),
        ("Grip", (0, 0, -0.35), (0.14, 0.14, 0.62), hilt_mat),
        ("GuardCenter", (0, 0, 0.05), (0.95, 0.24, 0.20), accent_mat),
        ("GuardL", (-0.52, 0, 0.16), (0.22, 0.20, 0.24), accent_mat),
        ("GuardR", (0.52, 0, 0.16), (0.22, 0.20, 0.24), accent_mat),
        ("BladeCore", (0, 0, 0.15 + length * 0.45), (0.24, 0.09, length * 0.88), blade_mat),
        ("BladeEdgeL", (-0.17, 0, 0.15 + length * 0.42), (0.12, 0.05, length * 0.80), blade_mat),
        ("BladeEdgeR", (0.17, 0, 0.15 + length * 0.42), (0.12, 0.05, length * 0.80), blade_mat),
        ("BladeTip1", (0, 0, 0.15 + length * 0.93), (0.22, 0.07, 0.24), blade_mat),
        ("BladeTip2", (0, 0, 0.15 + length * 1.01), (0.12, 0.05, 0.20), blade_mat),
        ("Fuller", (0, 0, 0.15 + length * 0.40), (0.09, 0.13, length * 0.62), accent_mat),
    ]
    for pname, loc, sc, mat in parts:
        o = add_box(f"{name}_{pname}", loc, sc, mat, col, bevel=0.015)
        o.parent = root
    return root
