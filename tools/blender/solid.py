"""The instrument to be turned with a finger: model.glb for the `teacher` folder of a library, out of the model of somebody else.

blender -b -Y --factory-startup -P tools/blender/solid.py -- SOURCE.blend PLAN.json OUT.glb [TRIANGLES]

PLAN.json says which objects of the source make each part, where its hinge is and how far it turns: see `flute.json`. Nothing of the shape is
changed, except what the plan asks for: `frame`, when the source is not laid along the axes; `holes`, which of them are made wider or narrower
(`recorder.json`: from the baroque fingering to the German one); `shorter`, from where on the body loses how much, when it has more keys than wanted
(`melodica.json`); `bevel`, in a part, a corner that catches the light. `apart` is the object of a source that has everything in one, and `without`, the
materials of it that are no thing at all, but its drawn outline. `view` goes to the app: how much of it is shown, and what it turns to be seen from
behind. A part with `cover` is what closes a hole: it is only seen when it is pressed.
Each part is a node with its name. What lies in the shadow of something else is baked into the colours of the points: without it, the keys float.

The shape in the file: x goes along the instrument (the mouth at the left), y up on the board and z towards whoever looks at it. Its length is 1000.
"""

import json
import math
import re
import struct
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SOURCE, PLAN, OUT, *REST = sys.argv[sys.argv.index("--") + 1 :]
HANDS = Path(PLAN).with_suffix(".hands.json")  # what grip.py found: who holds it, and how
PLAN = json.loads(Path(PLAN).read_text("utf-8"))
MOST = int(REST[0]) if REST else 60000
if SOURCE.endswith(".fbx"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=SOURCE)
else:
    bpy.ops.wm.open_mainfile(filepath=SOURCE, use_scripts=False, load_ui=False)
S = bpy.context.scene
FRAME = Matrix()
if "frame" in PLAN:
    x, z = (Vector(PLAN["frame"][k]).normalized() for k in "xz")
    FRAME = Matrix((x, z.cross(x), z)).to_4x4()


def pieces(b):
    """The parts of a mesh that do not touch each other"""
    seen = set()
    for v in b.verts:
        if v in seen:
            continue
        seen.add(v)
        one, wait = [], [v]
        while wait:
            one.append(x := wait.pop())
            for e in x.link_edges:
                if (y := e.other_vert(x)) not in seen:
                    seen.add(y)
                    wait.append(y)
        yield one


def taken_apart(o):
    """An object that is everything at once, as one for each piece: its name is how many points it has, and its place along the instrument"""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.transform(FRAME @ o.matrix_world)
    skins = [m.name for m in o.data.materials]
    out = [f for f in b.faces if skins[f.material_index] in PLAN.get("without", [])]
    bmesh.ops.delete(b, geom=out, context="FACES")
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    many = {}
    for one in sorted(pieces(b), key=lambda one: min(v.co.x for v in one) + max(v.co.x for v in one)):
        no = many[len(one)] = many.get(len(one), -1) + 1
        at, m = {v: i for i, v in enumerate(one)}, bpy.data.meshes.new("piece")
        faces = dict.fromkeys(f for v in one for f in v.link_faces)
        m.from_pydata([v.co for v in one], [], [[at[v] for v in f.verts] for f in faces])
        x = bpy.data.objects.new(f"{len(one)}-{no}", m)
        x.matrix_world = FRAME.inverted()
        S.collection.objects.link(x)
    b.free()
    bpy.data.objects.remove(o)


if "apart" in PLAN:
    taken_apart(S.objects[PLAN["apart"]])
    bpy.context.view_layer.update()
DEPS = bpy.context.evaluated_depsgraph_get()
USED = set()  # what several parts share
LEFT = {o.name for o in S.objects if o.type in ("MESH", "SURFACE")} - set(PLAN.get("leave", []))


def joined(name, wanted, ends=None):
    """One mesh out of several objects, in the place where they are; with `ends`, only the pieces of it whose right end is between those two"""
    b = bmesh.new()
    for w in wanted:
        found = [n for n in LEFT if re.fullmatch(w, n)]
        assert found, f"{name}: there is no {w}"
        for n in found:
            USED.add(n) if ends else LEFT.remove(n)
            o = S.objects[n].evaluated_get(DEPS)
            m = bpy.data.meshes.new_from_object(o)
            m.transform(FRAME @ o.matrix_world)
            if o.matrix_world.determinant() < 0:
                m.flip_normals()
            b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    if ends:
        out = [x for one in pieces(b) if not ends[0] < max(v.co.x for v in one) <= ends[1] for x in one]
        bmesh.ops.delete(b, geom=out, context="VERTS")
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    # A rod without its ends has no inside for Blender, and it may have turned it inside out
    for one in pieces(b):
        faces = {f for v in one for f in v.link_faces}
        mid = sum((v.co for v in one), Vector()) / len(one)
        if sum(f.normal.dot(f.calc_center_median() - mid) * f.calc_area() for f in faces) < 0:
            bmesh.ops.reverse_faces(b, faces=list(faces))
    m = bpy.data.meshes.new(name)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new(f"part {name}", m)
    S.collection.objects.link(o)
    return o


PARTS = {k: joined(k, v["of"], v.get("ends")) for k, v in PLAN["parts"].items() if "of" in v}
LEFT -= USED
PARTS["body"] = joined("body", sorted(re.escape(n) for n in LEFT))
for o in list(S.objects):
    if o not in PARTS.values():
        bpy.data.objects.remove(o)
if "shorter" in PLAN:
    x, much = PLAN["shorter"]
    for v in PARTS["body"].data.vertices:
        v.co.x -= much * (v.co.x > x)
for k, o in PARTS.items():
    if "bevel" in (p := PLAN["parts"].get(k, {})):
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.bevel(b, geom=b.edges, offset=p["bevel"], segments=2, profile=0.5, affect="EDGES")
        b.to_mesh(o.data)
        b.free()

pts = np.array([v.co for o in PARTS.values() for v in o.data.vertices])
low, high = pts.min(0), pts.max(0)
SCALE = 1000 / (high[0] - low[0])
AXIS = Vector(PLAN["axis"])  # a point of the middle of the tube
MOVE = Matrix.Scale(SCALE, 4) @ Matrix.Translation(-Vector(((low[0] + high[0]) / 2, AXIS.y, AXIS.z)))


def count(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


# Fewer triangles where there are too many, in each part according to what it has
ALL = sum(map(count, PARTS.values()))
print("triangles", ALL)
for k, o in PARTS.items():
    o.data.transform(MOVE)
    if k == "body":
        for x, turn, r, much in PLAN.get("holes", []):
            around = np.array([v.co for v in o.data.vertices])
            wide = np.hypot(around[:, 1], around[:, 2])
            side = (np.arctan2(around[:, 1], around[:, 2]) - turn + math.pi) % (2 * math.pi) - math.pi
            # Laid flat: along the tube, and round it. The hole grows whole, and what is next to it gives way
            far = np.hypot(around[:, 0] - x, side * wide)
            soft = np.clip((2.4 * r - far) / (1.25 * r), 0, 1)
            grow = 1 + (much - 1) * soft * soft * (3 - 2 * soft)
            side = turn + side * grow
            for v, a, w, q, g in zip(o.data.vertices, around, wide, side, grow, strict=True):
                v.co = (x + (a[0] - x) * g, w * math.sin(q), w * math.cos(q))
    m = o.modifiers.new("fewer", "DECIMATE")
    m.ratio = min(1, MOST / ALL * PLAN["parts"].get(k, {}).get("fine", 1))
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    # The ends of a long rod are inside of something else, and dark: it needs points on the way for its light
    b = bmesh.new()
    b.from_mesh(o.data)
    for _ in range(5):
        if long := [e for e in b.edges if e.calc_length() > 22]:
            bmesh.ops.subdivide_edges(b, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(PLAN.get("edge", 38)))
    o.select_set(False)

# What closes a hole: a cushion that follows the tube, like the tip of a finger
if any("cover" in p for p in PLAN["parts"].values()):
    o = PARTS["body"]
    skin = BVHTree.FromPolygons([v.co for v in o.data.vertices], [f.vertices for f in o.data.polygons])
    for k, p in PLAN["parts"].items():
        if "cover" not in p:
            continue
        x, turn, r = p["cover"]

        def out(a, x=x):
            way = Vector((0, math.sin(a), math.cos(a)))
            return 200 - skin.ray_cast(Vector((x, 0, 0)) + way * 200, -way)[3]

        tube = np.median([out(turn + s * (r + 4) / 30) for s in (-1.3, -1.15, -1, 1, 1.15, 1.3)])
        b = bmesh.new()
        rings = [[b.verts.new((x, (tube + 1.6) * math.sin(turn), (tube + 1.6) * math.cos(turn)))]]
        for i in range(1, 7):
            q, ring = i / 6, []
            for j in range(28):
                c = 2 * math.pi * j / 28
                a, h = turn + q * r * math.sin(c) / tube, tube + 1.6 - 3 * q**4
                ring.append(b.verts.new((x + q * r * math.cos(c), h * math.sin(a), h * math.cos(a))))
            rings.append(ring)
        for one, two in zip(rings, rings[1:], strict=False):
            for j in range(28):
                n = (j + 1) % 28
                b.faces.new([one[0], two[j], two[n]] if len(one) == 1 else [one[j], two[j], two[n], one[n]])
        bmesh.ops.triangulate(b, faces=b.faces)
        b.normal_update()
        if sum(f.normal.dot(f.calc_center_median() - Vector((x, 0, 0))) for f in b.faces) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces)
        m = bpy.data.meshes.new(k)
        b.to_mesh(m)
        b.free()
        PARTS[k] = bpy.data.objects.new(f"part {k}", m)
        S.collection.objects.link(PARTS[k])
        PARTS[k].hide_render = False

# The keys as they stay when nobody touches them
for k, p in PLAN["parts"].items():
    if "hinge" in p:
        # Along the instrument, or, with three numbers, towards whoever looks. The part turns about the x of its own.
        h = p["hinge"]
        along = Matrix() if len(h) == 2 else Matrix.Rotation(math.radians(-90), 4, "Y")
        p["at"] = MOVE @ Vector((0, *h) if len(h) == 2 else h)
        if len(h) == 2:
            p["at"].x = 0
        o = PARTS[k]
        o.data.transform((Matrix.Translation(p["at"]) @ along).inverted())
        o.matrix_world = (
            Matrix.Translation(p["at"]) @ along @ Matrix.Rotation(math.radians(p.get("rest", 0)), 4, "X")
        )

# The shadows
S.render.engine = "CYCLES"
S.cycles.samples = 64
S.cycles.use_denoising = False
if not S.world:
    S.world = bpy.data.worlds.new("w")
S.world.light_settings.distance = 60
COVERS = [PARTS[k] for k, p in PLAN["parts"].items() if "cover" in p]
for o in PARTS.values():
    a = o.data.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
    o.data.color_attributes.active_color = a
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get("plain") or bpy.data.materials.new("plain"))
    o.select_set(o not in COVERS)
    if o in COVERS:  # they are not there most of the time: they give no shadow
        o.hide_render = True
bpy.context.view_layer.objects.active = PARTS["body"]
S.render.bake.target = "VERTEX_COLORS"
bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")

# ── The file: positions of 16 bits, normals and shadows of 8 (KHR_mesh_quantization) ──
blob, views, access, meshes, nodes = bytearray(), [], [], [], []


def put(a, target, **more):
    while len(blob) % 4:
        blob.append(0)
    views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes, "target": target})
    if target == 34962:
        views[-1]["byteStride"] = a.strides[0]
    blob.extend(a.tobytes())
    access.append({"bufferView": len(views) - 1, "count": len(a), **more})
    return len(access) - 1


MATERIALS = PLAN["materials"]
for k, o in PARTS.items():
    m = o.data
    m.calc_loop_triangles()
    p = PLAN["parts"].get(k, {})
    at = np.array([v.co for v in m.vertices])
    ao = np.array([1 if o in COVERS else c.color[0] for c in m.color_attributes["ao"].data])
    normal = np.array([n.vector for n in m.corner_normals])
    corner = np.array([t.loops for t in m.loop_triangles]).ravel()
    vert = np.array([lo.vertex_index for lo in m.loops])
    # A point is shared by the triangles that see it with the same normal
    size = np.abs(at).max()
    N = np.clip(np.round(normal * 127), -127, 127).astype(np.int8)
    key = np.column_stack([vert, N])[corner]
    one, index = np.unique(key, axis=0, return_inverse=True)
    index = index.ravel()
    v, n = one[:, 0], one[:, 1:]
    P = np.zeros((len(v), 4), np.int16)
    P[:, :3] = np.round(at[v] / size * 32767)
    Q = np.zeros((len(v), 4), np.int8)
    Q[:, :3] = n
    dark = PLAN.get("dark", 0.2)
    shade = np.clip(dark + (1 - dark) * ao[v] ** PLAN.get("shadow", 1), 0, 1)
    C = np.full((len(v), 4), 255, np.uint8)
    C[:, :3] = np.round(shade * 255)[:, None]
    wide = len(v) > 65535
    prim = {
        "attributes": {
            "POSITION": put(
                P,
                34962,
                componentType=5122,
                normalized=True,
                type="VEC3",
                min=P[:, :3].min(0).tolist(),
                max=P[:, :3].max(0).tolist(),
            ),
            "NORMAL": put(Q, 34962, componentType=5120, normalized=True, type="VEC3"),
            "COLOR_0": put(C, 34962, componentType=5121, normalized=True, type="VEC4"),
        },
        "indices": put(
            index.astype(np.uint32 if wide else np.uint16),
            34963,
            componentType=5125 if wide else 5123,
            type="SCALAR",
        ),
        "material": list(MATERIALS).index(p.get("material", "body")),
    }
    meshes.append({"primitives": [prim]})
    inner = {"mesh": len(meshes) - 1, "scale": [float(size)] * 3}
    nodes.append(inner)
    if k == "body":
        nodes.append({"name": k, "children": [len(nodes) - 1]})
        continue
    turned = o.matrix_world.to_quaternion()
    node = {
        "name": k,
        "children": [len(nodes) - 1],
        "translation": [round(float(x), 3) for x in p.get("at", (0, 0, 0))],
        "rotation": [round(x, 6) for x in (turned.x, turned.y, turned.z, turned.w)],
    }
    more = {x: p[x] for x in ("turn", "with") if x in p} | ({"cover": True} if "cover" in p else {})
    if more:
        node["extras"] = more
    nodes.append(node)
    print(k, len(index) // 3)

EXTRAS = {"view": PLAN["view"]} if "view" in PLAN else {}
if HANDS.exists():
    EXTRAS["hands"] = json.loads(HANDS.read_text("utf-8"))
tops = [i for i, n in enumerate(nodes) if "name" in n]
g = {
    "asset": {"version": "2.0", "generator": "tutti-academy solid.py", "copyright": PLAN["credit"]},
    "extensionsUsed": ["KHR_mesh_quantization"],
    "extensionsRequired": ["KHR_mesh_quantization"],
    "scene": 0,
    "scenes": [{"nodes": tops} | ({"extras": EXTRAS} if EXTRAS else {})],
    "nodes": nodes,
    "meshes": meshes,
    "materials": [
        {
            "name": k,
            "pbrMetallicRoughness": {
                "baseColorFactor": [*m["color"], 1],
                "metallicFactor": m["metal"],
                "roughnessFactor": m["rough"],
            },
        }
        for k, m in MATERIALS.items()
    ],
    "accessors": access,
    "bufferViews": views,
}
while len(blob) % 4:
    blob.append(0)
g["buffers"] = [{"byteLength": len(blob)}]
text = json.dumps(g, separators=(",", ":")).encode()
text += b" " * (-len(text) % 4)
out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(text) + 8 + len(blob))
out += struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob
Path(OUT).write_bytes(out)
print("written", len(out))
