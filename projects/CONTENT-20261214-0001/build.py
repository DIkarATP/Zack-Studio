"""CONTENT-20261214-0001 "The Bubble You Can't Pop" - type B explainer (REFERENCE_12 / CLAUDE.md 15).

One macro lab bench, one bubble, no characters. Nine flowing camera moves:
hook (dome swelling) -> grow (10x volume) -> plate (72 h) -> switch (vibration off) ->
cutaway (film drains, top thins) -> snap (red) -> climb (plate pumps liquid back up) ->
dye (specks frozen, then sliding) -> needle (skin seals itself shut).

The cutaway is a diagram set piece: a 2D cross-section band plus droplets that slide down
and climb back up; the real bubble is hidden while the diagram is on screen.
All materials are procedural; no Poly Haven assets are used (nothing to download at render time).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import povkit as K  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
G_S = {}


def S(n):
    return G_S[n]


def film_mat():
    """Thin glycerol film: transmissive glass with a Fresnel-driven iridescent rim."""
    m = bpy.data.materials.new("film")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.70, 0.94, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.34
    b.inputs["Transmission Weight"].default_value = 1.0
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.30
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.35, (0.15, 0.70, 0.75, 1)
    e[1].position, e[1].color = 1.0, (0.95, 0.45, 0.72, 1)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.5
    return m


def mats():
    M = {
        "bench": K.mat("bench", (0.86, 0.87, 0.85), 0.22, coat=0.3),
        "back": K.mat("back", (0.008, 0.020, 0.026), 0.6),
        "tray": K.mat("tray", (0.28, 0.30, 0.32), 0.28, metal=1.0),
        "dark": K.mat("dark", (0.020, 0.024, 0.028), 0.45),
        "copper": K.mat("copper", (0.92, 0.50, 0.28), 0.22, metal=1.0),
        "steel": K.mat("steel", (0.80, 0.82, 0.86), 0.18, metal=1.0),
        "plastic": K.mat("plastic", (0.05, 0.35, 0.40), 0.35, coat=0.4),
        "glass": K.mat("glass", (0.85, 0.95, 0.95), 0.05, trans=0.95),
        "teal": K.mat("teal", (0.02, 0.34, 0.38), 0.15, trans=0.35),
        "pool": K.mat("pool", (0.55, 0.80, 0.80), 0.05, trans=0.75),
        "amber": K.mat("amber", (0.95, 0.62, 0.28), 0.10, trans=0.25),
        "cut": K.mat("cut", (0.42, 0.78, 0.86), 0.12, trans=0.55),
        "tag": K.mat("tag", (0.92, 0.97, 1.0), 0.35),
        "cyan": K.emis("cyan", (0.20, 0.90, 1.0), 6.0),
        "ringmat": K.emis("ringmat", (0.16, 0.85, 1.0), 12.0),
        "green": K.emis("green", (0.25, 1.0, 0.45), 6.0),
        "red": K.emis("red", (1.0, 0.10, 0.06), 9.0),
        "yellow": K.emis("yellow", (1.0, 0.82, 0.15), 5.0),
        "speck": K.mat("speck", (0.30, 0.18, 0.10), 0.3),
    }
    M["film"] = film_mat()
    return M


def lab(M):
    """Bench, dark backdrop and three out-of-focus beakers: foreground, midground, background."""
    K.box(-0.55, 0.55, -0.40, 0.55, -0.05, 0.0, M["bench"], bevel=0.004, name="bench")
    K.box(-0.60, 0.60, 0.40, 0.44, -0.05, 0.60, M["back"], bevel=0.0, name="backdrop")
    K.box(-0.085, 0.085, -0.070, 0.070, 0.0, 0.003, M["tray"], bevel=0.002, name="tray")
    for i, (x, r, h) in enumerate(((-0.175, 0.021, 0.075), (-0.120, 0.017, 0.055), (-0.065, 0.024, 0.090))):
        K.prim("C", (r, r, h / 2), (x, 0.285, h / 2), m=M["glass"], name=f"beaker{i}", verts=48)
        K.prim("C", (r * 0.9, r * 0.9, h * 0.26), (x, 0.285, h * 0.12), m=M["teal"], name=f"liquid{i}", verts=48)
    # foreground pipette, deliberately at the frame edge for depth
    p = K.prim("C", (0.0022, 0.0022, 0.055), (-0.075, -0.075, 0.010), m=M["glass"], name="pipette", verts=24)
    p.rotation_euler = (rad(74), 0, rad(-28))


def rig(M):
    K.prim("C", (0.030, 0.030, 0.004), (0, 0, 0.004), m=M["dark"], name="piezo", verts=64)
    plate = K.prim("C", (0.022, 0.022, 0.0015), (0, 0, 0.0095), m=M["copper"], name="plate", verts=96)
    ring = K.prim("T", (0.0245, 0.0008), (0, 0, 0.0104), m=M["ringmat"], name="emitter")
    pool = K.prim("C", (0.0105, 0.0105, 0.0004), (0, 0, 0.0112), m=M["pool"], name="pool", verts=64)
    bub = K.prim("S", (0.012, 0.012, 0.0108), (0, 0, 0.0210), m=M["film"], name="bubble", sub=3, verts=96)
    return {"plate": plate, "ring": ring, "pool": pool, "bubble": bub}


def vibration(M):
    rings = []
    for i, r in enumerate((0.0265, 0.0305, 0.0345)):
        rings.append(K.prim("T", (r, 0.00045), (0, 0, 0.0014), m=M["ringmat"], name=f"vib{i}"))
    return rings


def cutaway(M):
    """2D dome cross-section (a band: outer wall + inner wall) and the liquid droplets on the inner wall."""
    g = K.empty("ASSET_cut")
    r, h, t = 0.024, 0.0225, 0.0018
    outer = [(r * math.cos(rad(a)), h * math.sin(rad(a))) for a in range(180, -1, -5)]
    inner = [((r - t) * math.cos(rad(a)), (h - t) * math.sin(rad(a))) for a in range(0, 181, 5)]
    band = K.poly("cutband", outer + inner, 0.0012, M["cut"], loc=(0, -0.004, 0.0104), rot=(rad(90), 0, 0))
    band.parent = g
    drops = []
    for i in range(9):
        th = 22 + i * 6.5
        d = K.prim("S", (0.0011, 0.0011, 0.0013), (0, 0, 0), m=M["amber"], name=f"drop{i}", sub=2, verts=20)
        drops.append([d, th])
    return g, band, drops


def dpos(th):
    return Vector((0.0216 * math.cos(rad(th)), -0.0056, 0.0104 + 0.0216 * math.sin(rad(th))))


def tags(M, t_grow, t_plate, t_switch):
    a = K.text3d("10x", 0.0045, M["cyan"], loc=(0.022, -0.012, 0.052), rot=(rad(90), 0, 0))
    K.pop(a, t_grow + 1.2, t_plate)
    b = K.text3d("72 HOURS", 0.0032, M["tag"], loc=(0.020, -0.030, 0.030), rot=(rad(90), 0, 0))
    K.pop(b, t_plate + 0.4, t_switch)
    return a, b


def arrows(M, t_climb, t_dye):
    out = []
    pts = [(-0.0016, -0.007), (0.0016, -0.007), (0.0016, 0.001), (0.0042, 0.001),
           (0.0, 0.0072), (-0.0042, 0.001), (-0.0016, 0.001)]
    for i in range(3):
        x = -0.019 + i * 0.0038
        o = K.poly(f"arrow{i}", pts, 0.0008, M["green"], loc=(x, -0.009, 0.008), rot=(rad(90), 0, 0))
        f0 = F(t_climb + 0.4 + i * 0.25)
        o.location.z = 0.008
        o.keyframe_insert("location", frame=f0)
        o.location.z = 0.019
        o.keyframe_insert("location", frame=f0 + 26)
        K.kscale(o, [(1, 0.0), (f0 - 1, 0.0), (f0, 1.0), (f0 + 26, 1.0), (f0 + 30, 0.0)])
        K.show(o, [(t_climb, t_dye)])
        out.append(o)
    return out


def needle(M, entry, t_needle, D):
    g = K.empty("ASSET_needle")
    d = Vector((0.52, 0.30, 0.80)).normalized()
    g.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
    K.prim("C", (0.00055, 0.00055, 0.030), (0, 0, -0.030), m=M["steel"], parent=g, name="needle", verts=16)
    K.prim("C", (0.0018, 0.0018, 0.005), (0, 0, -0.063), m=M["plastic"], parent=g, name="hub", verts=24)
    t0 = t_needle - 0.5
    g.location = entry + d * 0.035
    g.keyframe_insert("location", frame=max(1, F(t0)))
    g.location = entry + d * 0.0005
    g.keyframe_insert("location", frame=F(t_needle + 0.9))
    g.location = entry - d * 0.0022
    g.keyframe_insert("location", frame=F(t_needle + 1.2))
    g.location = entry - d * 0.0022
    g.keyframe_insert("location", frame=F(t_needle + 1.9))
    g.location = entry + d * 0.050
    g.keyframe_insert("location", frame=F(D - 0.2))
    K.show(g, [(t0, D)])
    seal = K.prim("T", (0.0014, 0.0004), entry, m=M["green"], name="seal")
    seal.rotation_euler = g.rotation_euler
    K.kscale(seal, [(1, 0.0), (F(t_needle + 0.95), 0.0), (F(t_needle + 1.1), 1.5),
                    (F(t_needle + 1.4), 1.0), (F(D - 0.1), 1.0)])
    K.show(seal, [(t_needle + 0.9, D)])
    return g


def specks(M):
    s = 2.15
    rx, rz, cz = 0.012 * s, 0.0108 * s, 0.0334
    out = []
    for i in range(11):
        th = rad(38 + (i % 4) * 9)
        ph = rad(20 + i * 27)
        x, y, z = rx * math.cos(th) * math.cos(ph), rx * math.cos(th) * math.sin(ph), cz + rz * math.sin(th)
        o = K.prim("S", (0.00065, 0.00065, 0.00065), (x, y, z), m=M["speck"], name=f"speck{i}", verts=16)
        out.append(o)
    return out


def build(profile, fps):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K._MC.clear()
    K._PHM.clear()
    K.G.update({"shots": {}, "props": []})
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
    sc = bpy.context.scene
    proj = json.load(open(os.path.join(HERE, "project.json"), encoding="utf-8"))
    W = tl.load(HERE)
    D = float(proj["duration_s"])
    G_S.clear()
    G_S.update(tl.shot_times(proj, W))
    K.scene_setup(sc, fps, D)
    sc.view_settings.exposure = -0.1
    K.G["font"] = K.font()
    sc.render.film_transparent = False
    sc.cycles.transparent_max_bounces = 32

    M = mats()
    lab(M)
    R = rig(M)
    vib = vibration(M)
    cut_g, band, drops = cutaway(M)
    needle(M, Vector((0.010, 0.004, 0.052)), S("needle")[0], D)
    spk = specks(M)

    t_hook, t_grow = S("hook")[0], S("grow")[0]
    t_plate, t_switch = S("plate")[0], S("switch")[0]
    t_cut, t_snap = S("cutaway")[0], S("snap")[0]
    t_climb, t_dye = S("climb")[0], S("dye")[0]
    t_needle = S("needle")[0]

    # ---- bubble growth: 2.15x radius = ~10x volume, bottom stays on the plate
    bub = R["bubble"]
    r0z = 0.0108
    bub.scale = (1, 1, 1)
    bub.location = (0, 0, 0.0102 + r0z)
    bub.keyframe_insert("scale", frame=1)
    bub.keyframe_insert("location", frame=1)
    bub.scale = (2.15, 2.15, 2.15)
    bub.location = (0, 0, 0.0102 + r0z * 2.15)
    bub.keyframe_insert("scale", frame=F(t_grow) + 85)
    bub.keyframe_insert("location", frame=F(t_grow) + 85)

    # ---- plate buzz: sub-millimetre z noise + pulsing rings that freeze at the switch
    R["plate"].keyframe_insert("location", frame=1)
    for fc in K.fcurves(R["plate"]):
        if fc.data_path == "location" and fc.array_index == 2:
            m = fc.modifiers.new("NOISE")
            m.strength, m.scale = 0.00012, 2.0
    for i, o in enumerate(vib):
        keys, f = [], F(0.4)
        while f < F(t_switch):
            keys += [(f, 1.0), (f + 3, 1.06)]
            f += 6
        keys.append((F(t_switch), 1.0))
        f = F(t_climb)
        while f < F(t_dye):
            keys += [(f, 1.0), (f + 3, 1.06)]
            f += 6
        keys.append((F(t_dye), 1.0))
        K.kscale(o, keys)
        K.show(o, [(0.4, t_switch + 0.15), (t_climb, t_dye)])
    K.glow(M["ringmat"], [(1, 12), (F(t_switch), 12), (F(t_switch) + 5, 2.0),
                          (F(t_climb), 2.0), (F(t_climb) + 6, 12), (F(t_dye), 12)])

    # ---- driver box + knob (the switch shot)
    K.box(0.070, 0.088, -0.013, 0.013, 0.005, 0.030, M["dark"], bevel=0.003, name="driver")
    knob = K.prim("C", (0.006, 0.006, 0.004), (0.078, -0.014, 0.020), m=M["plastic"], name="knob", verts=40)
    knob.rotation_euler = (rad(90), 0, 0)
    knob.keyframe_insert("rotation_euler", frame=1)
    knob.rotation_euler = (rad(90), rad(70), 0)
    knob.keyframe_insert("rotation_euler", frame=F(t_switch + 0.7))
    K.hull(knob, K.fx("knobglow", (0.25, 1.0, 0.45), 4.0), th=0.0009)

    # ---- cutaway diagram: droplets drain down, then climb back up
    dg = K.empty("ASSET_cut_group")
    band.parent = dg
    for o in (band,):
        K.show(o, [(t_cut - 0.05, t_snap - 0.02), (t_climb - 0.05, t_dye - 0.02)])
    for o, th in drops:
        o.location = dpos(th)
        o.keyframe_insert("location", frame=1)
        o.location = dpos(th - 13)
        o.keyframe_insert("location", frame=F(t_cut) + 70)
        o.location = dpos(th - 13)
        o.keyframe_insert("location", frame=F(t_climb) + 6)
        o.location = dpos(th + 6)
        o.keyframe_insert("location", frame=F(t_dye) - 10)
        K.show(o, [(t_cut - 0.05, t_snap - 0.02), (t_climb - 0.05, t_dye - 0.02)])

    # the real bubble is swapped for the diagram in the two mechanism shots
    K.hide_during(bub, [(t_cut - 0.04, t_snap - 0.01), (t_climb - 0.04, t_dye - 0.01)])
    K.hide_during(R["pool"], [(t_cut - 0.04, t_snap - 0.01), (t_climb - 0.04, t_dye - 0.01)])

    # ---- specks: frozen while buzzing, then sliding down after the plate stops
    for o in spk:
        o.keyframe_insert("location", frame=1)
        o.location = (o.location.x + 0.0016, o.location.y, o.location.z - 0.0032)
        o.keyframe_insert("location", frame=F(t_dye) + 130)
        K.show(o, [(t_plate, D)])

    # ---- annotations
    tags(M, t_grow, t_plate, t_switch)
    arrows(M, t_climb, t_dye)
    burst = K.poly("burst", K.star_pts(9, 0.007, 0.0028), 0.0008, M["red"],
                   loc=(0.0, -0.010, 0.0560), rot=(rad(90), 0, 0))
    K.pop(burst, t_snap + 0.15, t_snap + 1.3)
    dash = K.poly("thinarc", [(-0.006, 0.0), (0.006, 0.0), (0.006, 0.0007), (-0.006, 0.0007)], 0.0006,
                  M["red"], loc=(0.0, -0.011, 0.0548), rot=(rad(90), 0, 0))
    K.pop(dash, t_snap + 0.1, t_snap + 1.3)

    # ---- lights: amber key, cyan rim, cool fill, bench practical
    K.light("AREA", (0.10, -0.10, 0.17), 9.0, (1.0, 0.80, 0.58), size=0.10, name="key", target=(0, 0, 0.030))
    K.light("SPOT", (-0.02, 0.14, 0.12), 22.0, (0.35, 0.90, 1.0), size=0.03, name="rim",
            target=(0, 0, 0.030), spot=40)
    K.light("AREA", (-0.15, -0.02, 0.10), 2.5, (0.55, 0.75, 1.0), size=0.12, name="fill", target=(0, 0, 0.030))
    K.light("POINT", (0.02, 0.02, 0.006), 0.25, (0.25, 0.90, 1.0), size=0.004, name="prac")

    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.006, 0.013, 0.017, 1)
    bg.inputs[1].default_value = 1.0

    # ---- cameras: one flowing move per shot, hard cuts on word boundaries
    K.cam_shot("hook", t_hook, t_grow,
               [(0.0, (0.010, -0.098, 0.031), (0, 0, 0.024)),
                (1.0, (0.006, -0.118, 0.027), (0, 0, 0.024))],
               lens=(50, 50), crash=(85, 50, 8), fstop=8.0, focus=(0, 0, 0.024), whip_out=-55)
    K.cam_shot("grow", t_grow, t_plate,
               [(0.0, (-0.055, -0.088, 0.019), (0.0, 0, 0.028)),
                (1.0, (0.050, -0.104, 0.040), (0.0, 0, 0.040))],
               lens=(30, 34), fstop=5.6, focus=[(0.0, (0, 0, 0.028)), (0.8, (0, 0, 0.042))])
    K.cam_shot("plate", t_plate, t_switch,
               [(0.0, (-0.125, -0.120, 0.070), (0, 0, 0.030)),
                (1.0, (0.020, -0.150, 0.058), (0, 0, 0.030))],
               lens=(48, 54), fstop=6.3, focus=(0, 0, 0.030), whip_in=35)
    K.cam_shot("switch", t_switch, t_cut,
               [(0.0, (0.050, -0.062, 0.030), (0.078, 0.0, 0.020)),
                (1.0, (0.064, -0.044, 0.026), (0.078, 0.0, 0.020))],
               lens=(90, 90), fstop=9.0, focus=[(0.0, (0.078, -0.014, 0.020)), (1.0, (0.078, 0.0, 0.020))],
               whip_in=-40)
    K.cam_shot("cutaway", t_cut, t_snap,
               [(0.0, (0.0, -0.108, 0.022), (0, 0, 0.021)),
                (1.0, (0.004, -0.086, 0.020), (0, 0, 0.022))],
               lens=(70, 74), fstop=11.0, focus=(0, -0.004, 0.021), whip_in=30)
    K.cam_shot("snap", t_snap, t_climb,
               [(0.0, (0.006, -0.078, 0.059), (0, 0, 0.0555)),
                (1.0, (0.004, -0.070, 0.058), (0, 0, 0.0558))],
               lens=(100, 100), fstop=10.0, focus=(0, 0, 0.0558), shake=(t_snap + 0.2,))
    K.cam_shot("climb", t_climb, t_dye,
               [(0.0, (-0.014, -0.104, 0.021), (0, 0, 0.021)),
                (1.0, (0.008, -0.084, 0.019), (0, 0, 0.022))],
               lens=(70, 78), fstop=11.0, focus=(0, -0.004, 0.021), whip_in=-30)
    K.cam_shot("dye", t_dye, t_needle,
               [(0.0, (-0.006, -0.010, 0.190), (0, 0, 0.056)),
                (1.0, (0.012, -0.006, 0.176), (0, 0, 0.056))],
               lens=(100, 100), fstop=9.0, focus=[(0.0, (0, 0, 0.056)), (0.7, (0, 0, 0.050))])
    K.cam_shot("needle", t_needle, D,
               [(0.0, (0.055, -0.130, 0.070), (0.010, 0.004, 0.052)),
                (1.0, (0.018, -0.120, 0.056), (0.006, 0.002, 0.050))],
               lens=(85, 72), fstop=9.0, focus=(0.006, 0, 0.052))

    cap = K.captions_ref(sc, W, D, hook=proj["hook_text"], hook_yellow=("CAN'T",), hook_t1=3.0)
    K.compositor(sc, cap)
    print(f"BUILD {proj['id']} shots={len(K.G['shots'])} frames={int(round(D * fps))}")
