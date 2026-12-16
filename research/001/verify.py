"""Check the reopened model and decode both render files in Blender."""
import bpy
import bmesh
from pathlib import Path

objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
assert len(objects) == 36
vertices = triangles = 0
for obj in objects:
    mesh = obj.data
    assert mesh.uv_layers.active and mesh.materials[0].name == "Chestnut"
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges), obj.name
    assert bm.calc_volume(signed=True) > 0, obj.name
    bm.free()
    vertices += len(mesh.vertices)
    triangles += len(mesh.loop_triangles)
assert bpy.data.materials["Kaolin"]
print("Closed locks, vertices, triangles:", len(objects), vertices, triangles)
for name in ("clay", "brown"):
    img = bpy.data.images.load(str(Path(__file__).with_name(name+".png")))
    assert tuple(img.size) == (960, 960)
    print(name, tuple(img.size))
