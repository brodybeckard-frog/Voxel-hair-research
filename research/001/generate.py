"""Run with Blender in background mode. Outputs live beside this script."""
from pathlib import Path
import sys
from math import sin, cos, pi
import bpy
from mathutils import Vector

out = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
print("Runtime", bpy.app.version_string, sys.version)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.resolution_x = scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.use_file_extension = True
scene.world = bpy.data.worlds.new("Slate")
scene.world.color = (.055, .073, .105)
scene.view_settings.look = 'AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version = 0


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = .46
    return mat


clay = material("Kaolin", (.45, .45, .45))
brown = material("Chestnut", (.19, .06, .023))
brown.use_fake_user = clay.use_fake_user = True
tree = brown.node_tree
shader = tree.nodes.get("Principled BSDF")
uv = tree.nodes.new("ShaderNodeTexCoord")
scale = tree.nodes.new("ShaderNodeVectorMath")
scale.operation = 'MULTIPLY'
scale.inputs[1].default_value = (48, 2, 1)
noise = tree.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 1
ramp = tree.nodes.new("ShaderNodeValToRGB")
for stop, pos, rgb in zip(ramp.color_ramp.elements, (.26, .74),
                          ((.029, .006, .003), (.32, .103, .036))):
    stop.position, stop.color = pos, (*rgb, 1)
bump = tree.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = .19
bump.inputs["Distance"].default_value = .016
for i, node in enumerate((uv, scale, noise, ramp)):
    node.location = (-1120 + i * 220, 320)
bump.location = (-450, -70)
for a, b in [(uv.outputs['UV'], scale.inputs[0]), (scale.outputs[0], noise.inputs[0]),
             (noise.outputs[0], ramp.inputs[0]), (ramp.outputs[0], shader.inputs[0]),
             (noise.outputs[0], bump.inputs['Height']), (bump.outputs[0], shader.inputs['Normal'])]:
    tree.links.new(a, b)

locks = []
steps, sides = 64, 20


def lock(index, count, layer):
    phase = 2*pi*(index + .47*layer)/count
    front = max(0, cos(phase))**4
    length = (1.55 - .48*layer)*(1-front) + .35 + .13*sin(index*4.2)
    radius = 1.03 + .135*layer + .025*cos(index*7)

    def guide(t):
        distance = t*(radius*pi/2 + length)
        u = min(1, distance/(radius*pi/2))
        v = max(0, (distance-radius*pi/2)/length)
        theta = pi/2*u
        angle = phase + .59*(1-t)**2 + .13*sin(6*t + .45*sin(index))
        r = radius*sin(theta) + (1-.8*front)*(.10*sin(5*v)*sin(pi*v/2) + .12*v**4)
        z = radius*cos(theta) - length*v + .07*sin(index*3)*v**2
        return Vector((r*sin(angle)-.17*(1-u)**2, -r*cos(angle), z)), angle

    verts, faces, coords = [], [], []
    for j in range(steps+1):
        t = j/steps
        p, a = guide(t)
        tangent = (guide(t+.0001)[0]-guide(t-.0001)[0]).normalized()
        across = Vector((cos(a), sin(a), 0))
        normal = tangent.cross(across).normalized()
        across = normal.cross(tangent)
        size = (.22+.78*sin(min(1, t/.48)*pi/2))*(1-.985*t**6)
        for k in range(sides):
            b = 2*pi*k/sides
            width = 4.45/count*cos(b)
            depth = (.125-.025*layer)*sin(b)*(1+.055*cos(8*b))
            verts.append(p + size*(width*across + depth*normal))
            if j:
                m = (j-1)*sides
                l, h = m+k, m+(k+1)%sides
                faces.append((l, h, h+sides, l+sides))
                coords.extend(((k/sides,t-1/steps), ((k+1)/sides,t-1/steps),
                               ((k+1)/sides,t), (k/sides,t)))
    faces.extend([tuple(reversed(range(sides))), tuple(range(steps*sides, len(verts)))])
    for end in (0, 1):
        coords.extend([(k/sides, end) for k in range(sides)])
    mesh = bpy.data.meshes.new(f"Tier {layer+1} | Lock {index+1:02}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    assert not mesh.validate()
    mapping = mesh.uv_layers.new()
    for loop, pair in zip(mapping.data, coords):
        loop.uv = pair
    mesh.polygons.foreach_set("use_smooth", [True]*len(faces))
    obj = bpy.data.objects.new(mesh.name, mesh)
    scene.collection.objects.link(obj)
    mesh.materials.append(clay)
    locks.append(obj)


for tier, count in enumerate((20, 16)):
    for i in range(count):
        lock(i, count, tier)


def aim(obj):
    obj.rotation_euler = (Vector((0, 0, -.26))-obj.location).to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=(4, -7, 2.55))
scene.camera = bpy.context.object
aim(scene.camera)
scene.camera.data.type = 'ORTHO'
scene.camera.data.ortho_scale = 3.95
for loc, power, size in [((-4,-4,5), 740, 4), ((4,-3,1), 340, 3), ((1,3,4), 950, 3)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size = power, size
    aim(lamp)

for name, mat in [('clay', clay), ('brown', brown)]:
    for obj in locks:
        obj.data.materials[0] = mat
    scene.render.filepath = str(out / (name+'.png'))
    bpy.ops.render.render(write_still=True)
scene.render.filepath = '//brown.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'hair.blend'), compress=True)
