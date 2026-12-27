"""The instruments on which the fingers are shown, modelled and drawn: board.webp for the `teacher` folder of a library.

blender -b --factory-startup -P tools/blender/boards.py -- INSTRUMENT teacher.json OUT.png [SAMPLES]

INSTRUMENT is flute, recorder or melodica. The places of the keys and the holes are read from `instrument.board` of the teacher, so what is drawn and
what is touched can never disagree. One unit of the board is one unit here; the camera looks straight down, without perspective. The y of the board
goes down, and the one of Blender goes up.
"""

import json
import math
import sys
from pathlib import Path

import bpy

KIND, SCRIPT, OUT, *REST = sys.argv[sys.argv.index("--") + 1 :]
BOARD = json.loads(Path(SCRIPT).read_text("utf-8"))["instrument"]["board"]
WIDE, TALL = BOARD["size"]
AT = {p["id"]: p["at"] for p in BOARD["parts"]}
S = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


def middle(i):
    x, y, w, h = AT[i]
    return x + w / 2, -(y + h / 2)


# ── What things are made of ──
def stuff(name, colour, metal=0.0, rough=0.3, coat=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    if bump:
        n = m.node_tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 0.02
        u = m.node_tree.nodes.new("ShaderNodeBump")
        u.inputs["Strength"].default_value = bump
        m.node_tree.links.new(n.outputs["Fac"], u.inputs["Height"])
        m.node_tree.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m


SILVER = stuff("silver", (0.86, 0.88, 0.9), 1, 0.2)
POLISHED = stuff("polished", (0.93, 0.94, 0.95), 1, 0.11)
STEEL = stuff("steel", (0.72, 0.75, 0.79), 1, 0.26)
PAD = stuff("pad", (0.02, 0.025, 0.03), 0, 0.6)


# ── Shapes ──
def done(o, m, soft=True):
    o.data.materials.clear()
    o.data.materials.append(m)
    if soft:
        for f in o.data.polygons:
            f.use_smooth = True
    return o


def bevel(o, w, n=4):
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = w, n, "ANGLE"
    return o


def lathe(rings, m, along="x", at=(0, 0, 0), n=96):
    """A turned body: [(place along the axis, radius)]"""
    v, f = [], []
    for a, r in rings:
        for k in range(n):
            c, s = r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)
            v.append({"x": (a, c, s), "y": (c, a, s), "z": (c, s, a)}[along])
    for i in range(len(rings) - 1):
        for k in range(n):
            q = (i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
            f.append(q)
    f += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    d = bpy.data.meshes.new("lathe")
    d.from_pydata(v, [], f)
    o = bpy.data.objects.new("lathe", d)
    o.location = at
    S.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent()
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    done(o, m)
    e = o.modifiers.new("e", "EDGE_SPLIT")
    e.split_angle = math.radians(38 if along == "x" else 70)
    return o


def rod(a, b, r, m, n=32):
    """A bar from one point to another"""
    d = [q - p for p, q in zip(a, b)]
    long = math.dist(a, b)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=r, depth=long, vertices=n, location=[(p + q) / 2 for p, q in zip(a, b)]
    )
    o = bpy.context.object
    o.rotation_euler = (0, math.acos(d[2] / long), math.atan2(d[1], d[0]))
    return done(bevel(o, r * 0.25, 2), m)


def ball(at, r, m, flat=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=48, ring_count=24)
    o = bpy.context.object
    o.scale.z = flat
    return done(o, m)


def curve(points, r, m):
    """A bent bar through these points"""
    c = bpy.data.curves.new("c", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 6, True
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points) - 1)
    for p, at in zip(s.bezier_points, points):
        p.co = at
        p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("c", c)
    c.materials.append(m)
    S.collection.objects.link(o)
    return o


def plate(at, w, h, z, thick, m, turn=0.0, point=0.0):
    """Where a finger rests: an oval, a little hollow. `point`: one end narrower than the other"""
    n, v, f = 72, [], []
    rings = [(0.0, 0.0), (0.3, -0.06), (0.55, -0.2), (0.75, -0.42), (0.9, -0.72), (1.0, -1.15), (0.99, -1.8)]
    for r, dz in rings:
        for k in range(n):
            a = 2 * math.pi * k / n
            c, s = math.cos(a), math.sin(a)
            # a rounded box more than an ellipse, as they are
            q = (abs(c) ** 2.6 + abs(s) ** 2.6) ** (-1 / 2.6)
            x, y = c * q * w / 2 * r, s * q * h / 2 * r * (1 - point * (c * q) * 0.5)
            v.append((x, y, dz * thick))
    for i in range(len(rings) - 1):
        for k in range(n):
            f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    f.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    d = bpy.data.meshes.new("plate")
    d.from_pydata(v, [], f)
    o = bpy.data.objects.new("plate", d)
    S.collection.objects.link(o)
    o.location, o.rotation_euler.z = (*at, z), turn
    done(o, m)
    o.modifiers.new("s", "SUBSURF").render_levels = 1
    return o


def cup(x, y, r, z, hole=False, m=POLISHED):
    """The cover of a hole: a low dish with its rim; with a hole of its own, for the finger"""
    rim = [(0, r * 0.97), (r * 0.16, r), (r * 0.2, r * 0.97), (r * 0.21, r * 0.9)]
    inside = (
        [
            (r * 0.13, r * 0.82),
            (r * 0.08, r * 0.62),
            (r * 0.09, r * 0.46),
            (r * 0.17, r * 0.36),
            (r * 0.15, r * 0.31),
            (0, r * 0.3),
        ]
        if hole
        else [
            (r * 0.17, r * 0.86),
            (r * 0.25, r * 0.78),
            (r * 0.33, r * 0.6),
            (r * 0.38, r * 0.4),
            (r * 0.405, r * 0.2),
        ]
        + [(r * 0.41, 0.01)]
    )
    lathe(rim + inside, m, "z", (x, y, z), 128)
    if hole:
        bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.33, depth=1, location=(x, y, z + 1.2), vertices=64)
        done(bpy.context.object, PAD)


# ── The light: a big soft window and some edges, which is what metal shows ──
def light(at, size, power, colour=(1, 1, 1), to=(0, 0, 0)):
    d = bpy.data.lights.new("l", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", *size, power, colour
    o = bpy.data.objects.new("l", d)
    o.location = at
    v = [b - a for a, b in zip(at, to)]
    from mathutils import Vector

    o.rotation_euler = Vector(v).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)


def studio():
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    t = w.node_tree
    g, c, m = (t.nodes.new(f"ShaderNode{n}") for n in ("TexGradient", "TexCoord", "Mapping"))
    r = t.nodes.new("ShaderNodeValToRGB")
    # What is above is clear and what is at the sides is dark, with a bright band: a tube reads as a tube
    m.inputs["Rotation"].default_value = (
        0,
        math.radians(90 if KIND != "flute" else 62),
        math.radians(-20 if KIND == "flute" else 0),
    )
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.05, 0.07, 0.085, 1)
    e[1].position, e[1].color = 1.0, (0.9, 0.95, 1.0, 1)
    for p, k in ((0.4, 0.07), (0.55, 0.55), (0.66, 0.2), (0.78, 0.3), (0.86, 1.0)):
        x = e.new(p)
        x.color = (k * 0.96, k, k * 1.03, 1)
    t.links.new(c.outputs["Generated"], m.inputs["Vector"])
    t.links.new(m.outputs["Vector"], g.inputs["Vector"])
    t.links.new(g.outputs["Color"], r.inputs["Fac"])
    t.links.new(r.outputs["Color"], t.nodes["Background"].inputs["Color"])
    t.nodes["Background"].inputs["Strength"].default_value = 0.75
    cx, cy, k = WIDE / 2, -TALL / 2, max(WIDE, TALL)
    light(
        (cx - k * 0.35, cy + k * 0.55, k * 0.7), (k * 1.1, k * 0.25), k * k * 14, (1, 0.97, 0.92), (cx, cy, 0)
    )
    light((cx + k * 0.6, cy - k * 0.5, k * 0.45), (k * 0.6, k * 0.12), k * k * 5, (0.8, 0.9, 1), (cx, cy, 0))


def shoot():
    c = bpy.data.cameras.new("c")
    c.type, c.ortho_scale, c.clip_end = "ORTHO", max(WIDE, TALL), 5000
    o = bpy.data.objects.new("c", c)
    o.location = (WIDE / 2, -TALL / 2, 1500)
    S.collection.objects.link(o)
    S.camera = o
    k = 1600 / max(WIDE, TALL)
    r = S.render
    r.engine, r.film_transparent = "CYCLES", True
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(WIDE * k), round(TALL * k), 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S.cycles.samples, S.cycles.use_denoising = int(REST[0]) if REST else 96, True
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = kind
            p.get_devices()
            for d in p.devices:
                d.use = d.type == kind
            S.cycles.device = "GPU"
            break
        except TypeError:
            continue
    r.filepath = OUT
    bpy.ops.render.render(write_still=True)


# ── The transverse flute, from the barrel to the foot ──
def flute():
    y = -120
    joint = AT["b3"][0]
    R = 27
    lathe([(-40, R), (joint - 2, R)], SILVER, at=(0, y, 0))
    lathe(
        [(joint + 2, R), (WIDE - 9, R), (WIDE - 7, R + 3), (WIDE - 2, R + 3), (WIDE, R + 1)],
        SILVER,
        at=(0, y, 0),
    )

    def ring(a, b, r):
        return lathe(
            [(a, R), (a + 1, r), (a + 3, r + 1.5), (b - 3, r + 1.5), (b - 1, r), (b, R)],
            POLISHED,
            at=(0, y, 0),
        )

    ring(4, 13, R + 3)
    ring(15, 24, R + 3)
    ring(joint, joint + 9, R + 4)
    ring(joint + 12, joint + 21, R + 3)
    top = R + 4
    # The two axes: their bars, their posts, and the balls of the posts
    axis, zr = y - 38, 16
    for a, b in ((34, joint - 4), (joint + 24, WIDE - 12)):
        rod((a, axis, zr), (b, axis, zr), 4.4, STEEL)
        rod((a + 6, axis - 1, zr - 7), (b - 6, axis - 1, zr - 7), 3.2, STEEL)
    for x in (34, 180, 258, 390, 460, 608, joint - 6, joint + 26, 768, WIDE - 14):
        lathe(
            [(-26, 3), (-6, 3.4), (0, 6.8), (3, 7), (6, 5), (9, 2), (10, 0.1)],
            POLISHED,
            "z",
            (x, axis, zr + 2),
        )
    covers = {
        "l1": 0,
        "b4": 0,
        "l2": 1,
        "l3": 1,
        "b5": 0,
        "b6": 0,
        "r1": 1,
        "r2": 1,
        "r3": 1,
        "b7": 0,
        "b8": 0,
        "b9": 0,
    }
    for i, hole in covers.items():
        cx, cy = middle(i)
        r = AT[i][2] / 2 * (0.94 if hole else 0.92)
        cup(cx, cy, r, top, hole)
        # its arm, from the axis to the middle of what does not take a finger, or to the rim
        reach = cy - (r * 0.9 if hole else 0)
        curve(
            [
                (cx, axis, zr + 3),
                (cx, (axis + reach) / 2 - 2, top + 5),
                (cx, reach, top + r * (0.17 if hole else 0.42)),
            ],
            3.2,
            POLISHED,
        )
        lathe([(-9, 5.6), (-8, 6.4), (8, 6.4), (9, 5.6)], POLISHED, "x", (cx, axis, zr))
    # What the thumb and the little fingers press: plates out of the tube, with their arms
    for i, turn, point in (("tb", 0.12, 0.35), ("t", 0, 0), ("gs", -0.06, -0.5), ("lv", 0.05, 0.5)):
        cx, cy = middle(i)
        curve([(cx, axis, zr - 4), (cx, (axis + cy) / 2, zr + 2), (cx, cy + 4, zr + 4)], 3.4, POLISHED)
        plate((cx, cy), AT[i][2] * 0.96, AT[i][3] * 0.94, zr + 12, 7, POLISHED, turn, point)
    for i, point in (("eb", -0.4), ("cs", 0.0), ("c", 0.0)):
        cx, cy = middle(i)
        curve([(cx, axis, zr - 4), (cx, (axis + cy) / 2, zr + 2), (cx, cy + 4, zr + 4)], 3.4, POLISHED)
        plate((cx, cy), AT[i][2] * 0.97, AT[i][3] * 0.95, zr + 12, 7, POLISHED, 0, point)
    for i in ("t1", "t2"):  # the trills: a small plate beyond the tube, whose arm goes over it
        cx, cy = middle(i)
        curve([(cx, axis, zr), (cx, y + 4, top + 12), (cx, cy - 6, top + 6)], 2.8, STEEL)
        plate((cx, cy), AT[i][2] * 0.92, AT[i][3] * 0.92, top + 12, 6, POLISHED)


# ── The recorder of school ──
def recorder():
    ivory = stuff("ivory", (0.8, 0.6, 0.33), 0, 0.36, 0.3)
    dark = stuff("dark", (0.012, 0.01, 0.008), 0, 0.8)
    x = 100

    def v(l):
        """Its corners, rounded: each one is cut twice"""
        for _ in range(3):
            q = [l[0]]
            for (a, r), (b, s) in zip(l, l[1:]):
                q += [(a * 0.75 + b * 0.25, r * 0.75 + s * 0.25), (a * 0.25 + b * 0.75, r * 0.25 + s * 0.75)]
            l = [*q, l[-1]]
        return [(-a, r) for a, r in l]

    head = [
        (0, 8),
        (2, 14),
        (10, 17),
        (40, 24),
        (62, 31),
        (74, 33),
        (78, 36),
        (84, 36),
        (88, 33),
        (92, 35.5),
        (98, 35.5),
        (102, 32),
    ]
    head += [
        (150, 30),
        (154, 33),
        (160, 33),
        (164, 38),
        (176, 40),
        (186, 38),
        (190, 33),
        (194, 30),
        (196, 27),
    ]
    body = [(193, 28.6), (196, 29), (300, 29.6), (440, 30.5), (497, 31)]
    foot = [
        (496, 33),
        (499, 37),
        (508, 37.5),
        (511, 34),
        (516, 33),
        (566, 34.5),
        (572, 38),
        (578, 38),
        (581, 35),
    ]
    foot += [(588, 38), (594, 41), (599, 40), (600, 34)]
    o = [lathe(v(l), ivory, "y", (x, 0, 0)) for l in (head, body, foot)]

    def thing_top(at):
        """How high the tube is there: less at its sides"""
        r, dx = (24.4, at[0] - middle("t")[0]) if at[0] < 60 else (30.5 if at[1] > -500 else 33.6, at[0] - x)
        return math.sqrt(r * r - dx * dx) - (4 if at[0] < 60 else 0)

    def cut(thing, at, r, deep=26, z=34):
        """A hole, with its soft edge and its dark inside"""
        for radius, depth, m, tall in ((r, deep, dark, z), (r * 1.17, 3.2, ivory, None)):
            # the edge follows the tube: a second, wider and shallow cut, with a ball
            if tall is None:
                big = r * 2.2
                up = thing_top(at) + math.sqrt(big**2 - radius**2) - 0.2
                bpy.ops.mesh.primitive_uv_sphere_add(
                    radius=big, location=(*at, up), segments=96, ring_count=64
                )
            else:
                bpy.ops.mesh.primitive_cylinder_add(
                    radius=radius, depth=depth, location=(*at, tall), vertices=96
                )
            c = bpy.context.object
            done(c, m, tall is None)
            c.hide_render = c.hide_viewport = True
            b = thing.modifiers.new("h", "BOOLEAN")
            b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"
            thing.modifiers.move(len(thing.modifiers) - 1, 0)

    if "dark" not in o[1].data.materials:
        for z in o:
            z.data.materials.append(dark)
    for i in "12345":
        cx, cy = middle(i)
        cut(o[1], (cx, cy), {"4": 11.5, "5": 9.5}.get(i, 11), z=36)
    for i, z in (("6", o[1]), ("7", o[2])):
        cx, cy = middle(i)
        cut(z, (cx - 9, cy), 8.2, z=37)
        cut(z, (cx + 10, cy), 5.6, z=37)
    # The window: a slope down to the edge that cuts the air
    wx, wy, ww, wh = AT["window"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -(wy + wh / 2 + 4), 33))
    c = bpy.context.object
    c.scale, c.rotation_euler.x = (ww, wh + 22, 14), math.radians(-19)
    done(c, ivory, False)
    c.hide_render = c.hide_viewport = True
    b = o[0].modifiers.new("h", "BOOLEAN")
    b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"
    o[0].modifiers.move(len(o[0].modifiers) - 1, 0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -(wy + 3), 27))
    c = bpy.context.object
    c.scale = (ww - 1, 9, 9)
    done(c, dark, False)
    # What the thumb covers is behind: a slice of the same tube, turned over, beside the hole it answers to
    cx, cy = middle("t")
    back = lathe(
        [(cy + 31, 21), (cy + 29, 24), (cy + 27, 24.4), (cy - 27, 24.4), (cy - 29, 24), (cy - 31, 21)],
        ivory,
        "y",
        (cx, 0, -4),
    )
    back.data.materials.append(dark)
    cut(back, (cx, cy), 10.5, z=24)


# ── The melodica ──
def melodica():
    blue = stuff("blue", (0.035, 0.17, 0.42), 0, 0.28, 0.6)
    white = stuff("white", (0.88, 0.86, 0.8), 0, 0.22, 0.6)
    black = stuff("black", (0.012, 0.013, 0.016), 0, 0.2, 0.7)
    gold = stuff("gold", (0.9, 0.62, 0.25), 1, 0.25)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(WIDE / 2, -TALL / 2, -30))
    o = bpy.context.object
    o.scale = (WIDE - 4, TALL - 4, 60)
    bpy.ops.object.transform_apply(location=False, rotation=False)
    done(bevel(o, 22, 10), blue)
    # the cavity of the keys, and a line of trim over them
    x0 = min(a[0] for i, a in AT.items() if i != "box")
    x1 = max(a[0] + a[2] for i, a in AT.items() if i != "box")
    y0 = min(a[1] for i, a in AT.items() if i != "box")
    y1 = max(a[1] + a[3] for i, a in AT.items() if i != "box")
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, -(y0 + y1) / 2, 0))
    c = bpy.context.object
    c.scale = (x1 - x0 + 5, y1 - y0 + 5, 40)
    done(c, black, False)
    c.hide_render = c.hide_viewport = True
    b = o.modifiers.new("h", "BOOLEAN")
    b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"
    rod((40, -y0 + 11, 0.5), (WIDE - 40, -y0 + 11, 0.5), 1.8, gold)
    for k in range(26):  # where the sound comes out
        ball((250 + k * 14.4, -16, 0), 3.6, black, 0.12)
    for p in BOARD["parts"]:
        if p["look"] not in ("white", "black"):
            continue
        l, t, w, h = p["at"]
        up = p["look"] == "black"
        bpy.ops.mesh.primitive_cube_add(size=1, location=(l + w / 2, -(t + h / 2), 14 if up else -8))
        k = bpy.context.object
        k.scale = (w - (4 if up else 1.6), h - (3 if up else 1), 26 if up else 22)
        bpy.ops.object.transform_apply(location=False, rotation=False)
        if up:  # the top is narrower than the foot, and slopes at the end
            for q in k.data.vertices:
                if q.co.z > 0:
                    q.co.x *= 0.78
                    q.co.y += 9 if q.co.y < 0 else 0
        done(bevel(k, 3.4 if up else 2.6, 5), black if up else white)


{"flute": flute, "recorder": recorder, "melodica": melodica}[KIND]()
studio()
shoot()
