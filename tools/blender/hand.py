"""The hand of the app: app/src/solid/hand.glb, out of the hands of SparrowHawk (https://blendswap.com/blend/22269, CC0).

blender -b -Y --factory-startup SOURCE.blend -P tools/blender/hand.py -- OUT.glb [TRIANGLES]

It is a right hand, laid flat, and the left one is its reflection. Its axes: the fingers go along -y, the thumb is at +x and the palm looks at -z.
A thousand of its units are a metre and a half, as in the instruments (`grip.py` says how big it is on each of them). Each joint is a node that lies
on its bone: y goes along it to the tip, turning about x closes the finger, and about z opens it to the side. In the `extras` of a last joint, `pad`
is the middle of the fingertip, in its own axes, and `out` where the fingertip looks.
"""

import json
import struct
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT, *REST = sys.argv[sys.argv.index("--") + 1 :]
MOST = int(REST[0]) if REST else 14000
LONG = 1000  # units for each one of the source: afterwards, its size is up to grip.py
FINGERS = {
    "index": ["Bone", "Bone.001", "Bone.002"],
    "middle": ["Bone.003", "Bone.004", "Bone.005"],
    "ring": ["Bone.006", "Bone.007", "Bone.008"],
    "little": ["Bone.009", "Bone.010", "Bone.011"],
    "thumb": ["Bone.021", "Bone.017", "Bone.018", "Bone.019"],
}
S = bpy.context.scene
o, arm = bpy.data.objects["Hand.R"], bpy.data.objects["Hand_Right"]
arm.data.pose_position = "REST"
for m in o.modifiers:
    if m.type == "MULTIRES":
        m.levels = 2
names = [g.name for g in o.vertex_groups]
mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
mesh.transform(arm.matrix_world.inverted() @ o.matrix_world)
WRIST = arm.data.bones["Bone.016"].head_local.copy()
BONES = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
mesh.transform(Matrix.Scale(LONG, 4) @ Matrix.Translation(-WRIST))
for x in list(S.objects):
    bpy.data.objects.remove(x)
mesh.materials.clear()
hand = bpy.data.objects.new("hand", mesh)
for n in names:
    hand.vertex_groups.new(name=n)
S.collection.objects.link(hand)
bpy.context.view_layer.objects.active = hand
hand.select_set(True)
# Not much of the arm, which would only be in the way: it ends in the cuff of a shirt
ARM = 150
b = bmesh.new()
b.from_mesh(mesh)
bmesh.ops.bisect_plane(
    b, geom=[*b.verts, *b.edges, *b.faces], plane_co=(0, ARM, 0), plane_no=(0, 1, 0), clear_outer=True
)
b.to_mesh(mesh)
b.free()
mesh.calc_loop_triangles()
skin = BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices for p in mesh.polygons])
m = hand.modifiers.new("fewer", "DECIMATE")
m.ratio = min(1, MOST / len(mesh.loop_triangles))
bpy.ops.object.modifier_apply(modifier="fewer")
bpy.ops.object.shade_smooth()


def at(p):
    return (p - WRIST) * LONG


# Each joint, its place and its axes in the hand
JOINTS = [("palm", None, Vector(), Matrix.Identity(3))]
OF = {"Bone.020": 0, "Bone.016": 0, "Bone.012": 0, "Bone.013": 0, "Bone.014": 0, "Bone.015": 0}
EXTRAS = {}
for f, bones in FINGERS.items():
    up = "palm"
    for i, bone in enumerate(bones):
        head, tail = (at(p) for p in BONES[bone])
        y = (tail - head).normalized()
        out = Vector((-1, 0, -0.25) if f == "thumb" else (0, 0, -1))  # where the fingertip looks
        out = (out - y * out.dot(y)).normalized()
        x = y.cross(out)
        z = x.cross(y)
        name = f"{f}{i}"
        OF[bone] = len(JOINTS)
        JOINTS.append((name, up, head, Matrix((x, y, z)).transposed()))
        up = name
        if bone == bones[-1]:
            mid = head + (tail - head) * 0.62
            hit = skin.ray_cast(mid, out)[0]
            tip = skin.ray_cast(mid, y)[0]
            EXTRAS[name] = {
                "pad": [round(c, 2) for c in ((hit - head).dot(x), (hit - head).dot(y), (hit - head).dot(z))],
                "long": round((tip - head).dot(y), 2),
            }
            print(name, EXTRAS[name])
        else:
            EXTRAS[name] = {"long": round((tail - head).length, 2)}
        # How thick it is there
        side = [skin.ray_cast(head + (tail - head) * 0.5, s)[3] or 0 for s in (x, -x, z, -z)]
        EXTRAS[name]["thick"] = round(sum(side) / 4, 2)

# The shadows of the hand on itself
S.render.engine = "CYCLES"
S.cycles.samples = 64
if not S.world:
    S.world = bpy.data.worlds.new("w")
S.world.light_settings.distance = 40
mesh = hand.data
mesh.materials.append(bpy.data.materials.new("skin"))
mesh.color_attributes.active_color = mesh.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
S.render.bake.target = "VERTEX_COLORS"
bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")

blob, views, access = bytearray(), [], []


def put(a, target, **more):
    while len(blob) % 4:
        blob.append(0)
    views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes})
    if target:
        views[-1]["target"] = target
    if target == 34962:
        views[-1]["byteStride"] = a.strides[0]
    blob.extend(a.tobytes())
    access.append({"bufferView": len(views) - 1, "count": len(a), **more})
    return len(access) - 1


mesh.calc_loop_triangles()
pos = np.array([v.co for v in mesh.vertices])
normal = np.array([v.normal for v in mesh.vertices])
ao = np.array([c.color[0] for c in mesh.color_attributes["ao"].data])
index = np.array([t.vertices for t in mesh.loop_triangles]).ravel()
joint, weight = np.zeros((len(pos), 4), np.uint8), np.zeros((len(pos), 4))
for i, v in enumerate(mesh.vertices):
    w = {}
    for g in v.groups:
        k = OF[names[g.group]]
        w[k] = w.get(k, 0) + g.weight
    best = sorted(w.items(), key=lambda x: -x[1])[:4] or [(0, 1)]
    all_ = sum(x[1] for x in best) or 1
    for n, (k, x) in enumerate(best):
        joint[i, n], weight[i, n] = k, x / all_
W = np.round(weight * 255).astype(int)
W[:, 0] += 255 - W.sum(1)
size = float(np.abs(pos).max())
P = np.zeros((len(pos), 4), np.int16)
P[:, :3] = np.round(pos / size * 32767)
N = np.zeros((len(pos), 4), np.int8)
N[:, :3] = np.round(normal * 127)
C = np.full((len(pos), 4), 255, np.uint8)
C[:, :3] = np.round(np.clip(0.35 + 0.65 * ao, 0, 1) * 255)[:, None]
attributes = {
    "POSITION": put(
        P,
        34962,
        componentType=5122,
        normalized=True,
        type="VEC3",
        min=P[:, :3].min(0).tolist(),
        max=P[:, :3].max(0).tolist(),
    ),
    "NORMAL": put(N, 34962, componentType=5120, normalized=True, type="VEC3"),
    "COLOR_0": put(C, 34962, componentType=5121, normalized=True, type="VEC4"),
    "JOINTS_0": put(joint, 34962, componentType=5121, type="VEC4"),
    "WEIGHTS_0": put(W.astype(np.uint8), 34962, componentType=5121, normalized=True, type="VEC4"),
}
indices = put(index.astype(np.uint16), 34963, componentType=5123, type="SCALAR")
# The points are kept between -1 and 1: the first thing the skeleton does is to give them their size
rest = [Matrix.Translation(p) @ r.to_4x4() for _, _, p, r in JOINTS]
bind = np.array([np.array((m.inverted() @ Matrix.Scale(size, 4)).transposed()) for m in rest], np.float32)
inverse = put(bind.reshape(-1, 16), None, componentType=5126, type="MAT4")
order = [j[0] for j in JOINTS]


def round_arm(y):
    """The ellipse that goes round the arm there: its middle and its two radii"""
    p = pos[np.abs(pos[:, 1] - y) < 9][:, [0, 2]]
    low, high = p.min(0), p.max(0)
    return (low + high) / 2, (high - low) / 2


# (along the arm, how much wider than it): it begins inside of it, turns over and is closed at the end
CUFF = [
    (78, 0.96),
    (70, 1.03),
    (66, 1.1),
    (69, 1.17),
    (76, 1.2),
    (110, 1.23),
    (150, 1.27),
    (176, 1.29),
    (184, 1.24),
    (186, 1.1),
    (186, 0.0),
]
(m0, r0), (m1, r1) = round_arm(75), round_arm(ARM - 6)
ring = []
for y, wide in CUFF:
    k = min(1, max(0, (y - 75) / (ARM - 81)))
    m, r = m0 + (m1 - m0) * k, (r0 + (r1 - r0) * k) * wide
    ring.append(
        [(m[0] + r[0] * np.cos(a), y, m[1] + r[1] * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 41)]
    )
ring = np.array(ring)
cuff = []
for i in range(len(CUFF) - 1):
    for j in range(40):
        a, b_, c_, d = (i * 41 + j, i * 41 + j + 1, (i + 1) * 41 + j + 1, (i + 1) * 41 + j)
        cuff += [(a, b_, c_), (a, c_, d)]
cuff, flat = np.array(cuff), ring.reshape(-1, 3)
face = np.cross(flat[cuff[:, 1]] - flat[cuff[:, 0]], flat[cuff[:, 2]] - flat[cuff[:, 0]])
if (face[len(face) // 2] @ (flat[cuff[len(face) // 2]].mean(0) - [m1[0], ring[5, 0, 1], m1[1]])) < 0:
    cuff, face = cuff[:, ::-1], -face
soft = np.zeros_like(flat)
for k in range(3):
    np.add.at(soft, cuff[:, k], face)
soft = soft.reshape(ring.shape)
soft[:, 0] = soft[:, 40] = soft[:, 0] + soft[:, 40]
soft = soft.reshape(-1, 3)
soft /= np.maximum(1e-9, np.linalg.norm(soft, axis=1))[:, None]
span = float(np.abs(flat).max())
P2 = np.zeros((len(flat), 4), np.int16)
P2[:, :3] = np.round(flat / span * 32767)
N2 = np.zeros((len(flat), 4), np.int8)
N2[:, :3] = np.round(soft * 127)
sleeve = {
    "attributes": {
        "POSITION": put(
            P2,
            34962,
            componentType=5122,
            normalized=True,
            type="VEC3",
            min=P2[:, :3].min(0).tolist(),
            max=P2[:, :3].max(0).tolist(),
        ),
        "NORMAL": put(N2, 34962, componentType=5120, normalized=True, type="VEC3"),
    },
    "indices": put(cuff.astype(np.uint16).ravel(), 34963, componentType=5123, type="SCALAR"),
    "material": 1,
}
nodes = []
for i, (name, up, _, _) in enumerate(JOINTS):
    m = rest[order.index(up)].inverted() @ rest[i] if up else rest[i]
    q = m.to_quaternion()
    node = {
        "name": name,
        "translation": [round(x, 3) for x in m.translation],
        "rotation": [round(x, 6) for x in (q.x, q.y, q.z, q.w)],
    }
    if kids := [k for k, j in enumerate(JOINTS) if j[1] == name]:
        node["children"] = kids
    if name in EXTRAS:
        node["extras"] = EXTRAS[name]
    nodes.append(node)
nodes.append({"name": "cuff", "mesh": 1, "scale": [span] * 3})
nodes[0]["children"].append(len(nodes) - 1)
nodes.append({"name": "skin", "mesh": 0, "skin": 0})
g = {
    "asset": {
        "version": "2.0",
        "generator": "tutti-academy hand.py",
        "copyright": "Hand by SparrowHawk (blendswap.com/blend/22269), CC0",
    },
    "extensionsUsed": ["KHR_mesh_quantization"],
    "extensionsRequired": ["KHR_mesh_quantization"],
    "scene": 0,
    "scenes": [{"nodes": [0, len(nodes) - 1]}],
    "nodes": nodes,
    "skins": [{"joints": list(range(len(JOINTS))), "inverseBindMatrices": inverse, "skeleton": 0}],
    "meshes": [
        {"primitives": [{"attributes": attributes, "indices": indices, "material": 0}]},
        {"primitives": [sleeve]},
    ],
    "materials": [
        {
            "name": "skin",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.62, 0.34, 0.215, 1],
                "metallicFactor": 0,
                "roughnessFactor": 0.62,
            },
        },
        {
            "name": "cuff",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.36, 0.42, 0.55, 1],
                "metallicFactor": 0,
                "roughnessFactor": 0.85,
            },
        },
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
print("written", len(out), "points", len(pos), "triangles", len(index) // 3)
