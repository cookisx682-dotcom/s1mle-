"""Render settings, camera and finishing (bloom, haze, vignette) – identical for all shots."""
from lib import *

def camera(lens=35, fstop=None):
    c = bpy.data.cameras.new("cam"); o = link(bpy.data.objects.new("cam", c)); c.lens = lens; c.clip_start = .01; bpy.context.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    return o

def cam(o, f, loc, target, lens=None, focus=None, roll=0.):
    o.location = loc; look(o, target)
    if roll: o.rotation_quaternion = o.rotation_quaternion @ Quaternion((0, 0, 1), roll)
    if hasattr(cam, "q") and cam.q[0] == o.name and cam.q[1].dot(o.rotation_quaternion) < 0: o.rotation_quaternion.negate()
    cam.q = (o.name, o.rotation_quaternion.copy())
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    if lens: o.data.lens = lens; o.data.keyframe_insert("lens", frame=f)
    d = focus if focus is not None else (Vector(target)-Vector(loc)).length
    if not isinstance(d, (int, float)): d = (Vector(d)-Vector(loc)).length
    o.data.dof.focus_distance = d; o.data.dof.keyframe_insert("focus_distance", frame=f)

def setup(frames, samples=6, res=(1920, 1080), haze=(.10, .20, .52), haze_amt=.11, haze_far=16., bloom=.55, blur=.4, ambient=.35):
    s = bpy.context.scene; r = s.render; s.frame_start = 1; s.frame_end = frames; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100
    c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 2; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.use_light_tree = True; c.seed = 3; c.use_animated_seed = False
    r.use_persistent_data = True; r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    w = s.world
    if not w.node_tree: w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.05, .11, .30, 1); bg.inputs[1].default_value = ambient
    w.mist_settings.start = 3; w.mist_settings.depth = haze_far; w.mist_settings.falloff = 'LINEAR'; s.view_layers[0].use_pass_mist = True
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; r.image_settings.color_mode = 'RGB'
    # finishing
    g = bpy.data.node_groups.new("finish", 'CompositorNodeTree'); s.compositing_node_group = g; N = g.nodes.new; L = g.links.new
    g.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor'); o = N("NodeGroupOutput"); rl = N("CompositorNodeRLayers")
    m = N("ShaderNodeMix"); m.data_type = 'RGBA'; mul = N("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = haze_amt; L(rl.outputs["Mist"], mul.inputs[0]); L(mul.outputs[0], m.inputs[0]); L(rl.outputs["Image"], m.inputs[6]); m.inputs[7].default_value = (*haze, 1)
    gl = N("CompositorNodeGlare"); L(m.outputs[2], gl.inputs["Image"]); gl.inputs["Type"].default_value = 'Bloom'; gl.inputs["Quality"].default_value = 'Medium'; gl.inputs["Threshold"].default_value = 1.0; gl.inputs["Strength"].default_value = bloom; gl.inputs["Size"].default_value = .5; gl.inputs["Maximum"].default_value = 6; gl.inputs["Clamp"].default_value = True
    L(gl.outputs["Image"], o.inputs[0]); r.use_compositing = True
    return s

def track(frames, pts, path, res=(1920, 1080)):
    """Write screen positions of 3D points per frame (for labels)."""
    import json; from bpy_extras.object_utils import world_to_camera_view as w2c
    s = bpy.context.scene; data = {k: [] for k in pts}
    for f in range(1, frames+1):
        s.frame_set(f); bpy.context.view_layer.update()
        for k, p in pts.items():
            P = p.matrix_world.translation if hasattr(p, "matrix_world") else Vector(p); u = w2c(s, s.camera, P); data[k].append([round(u.x*res[0], 1), round((1-u.y)*res[1], 1)])
    json.dump(data, open(path, "w"))
