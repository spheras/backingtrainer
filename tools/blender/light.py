"""The theatre with few triangles, for its reflection and for devices that cannot do with all of it: blender -b -P light.py -- theatre.glb out.glb [share]

It is made from the one that theatre.py leaves, whose light is already in the corners of the mesh, and keeps it.
"""

import math
import sys

import bmesh
import bpy

IN, OUT, *more = sys.argv[sys.argv.index("--") + 1 :]
SHARE = float(more[0]) if more else 0.22

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    me = o.data
    before = sum(len(p.vertices) - 2 for p in me.polygons)
    bm = bmesh.new()
    bm.from_mesh(me)
    # The file has each corner once for each of its faces: without joining them it would come apart
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bm.to_mesh(me)
    bm.free()
    m = o.modifiers.new("light", "DECIMATE")
    m.ratio = SHARE
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    o.select_set(False)
    me = o.data
    me.validate()
    me.color_attributes.active_color_index = me.color_attributes.render_color_index = 0
    print(
        o.name,
        before,
        "->",
        sum(len(p.vertices) - 2 for p in me.polygons),
        "triangles",
        [a.name for a in me.color_attributes],
    )
bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format="GLB",
    export_texcoords=False,
    export_normals=True,
    export_vertex_color="ACTIVE",
    export_all_vertex_colors=False,
    export_materials="EXPORT",
    export_yup=True,
    export_animations=False,
)
