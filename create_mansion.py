
import bpy
import math
from mathutils import Vector

# ==========================================
# CASE ZERO - BLACKWOOD MANSION
# Original procedural 3D architecture
# ==========================================

# Clear the default scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Collections
def make_collection(name):
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection

architecture = make_collection("01 - Architecture")
details = make_collection("02 - Architectural Details")
windows = make_collection("03 - Windows and Lighting")
grounds = make_collection("04 - Estate Grounds")

def move_to_collection(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)

def material(name, color, metallic=0.0, roughness=0.8, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat

stone = material("Weathered Dark Limestone", (0.19, 0.20, 0.22))
roof_mat = material("Aged Slate Roof", (0.045, 0.055, 0.075))
wood = material("Dark Oak", (0.105, 0.055, 0.027))
glass = material("Warm Illuminated Glass", (0.65, 0.36, 0.12), emission=1.8)
metal = material("Aged Iron", (0.10, 0.11, 0.12), metallic=0.7)
ground_mat = material("Estate Ground", (0.055, 0.075, 0.065))

def cube(name, location, scale, mat, collection, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(mat)
    move_to_collection(obj, collection)

    if bevel:
        modifier = obj.modifiers.new("Soft Stone Edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3

        obj.modifiers.new("Weighted Corner Normals", "WEIGHTED_NORMAL")

    return obj

def gable_roof(name, x, y, width, depth, base, height):
    # Custom triangular-prism roof geometry
    verts = [
        (-width/2, -depth/2, 0),
        ( width/2, -depth/2, 0),
        (0, -depth/2, height),
        (-width/2, depth/2, 0),
        ( width/2, depth/2, 0),
        (0, depth/2, height),
    ]

    faces = [
        (0, 1, 2),
        (3, 5, 4),
        (0, 3, 4, 1),
        (0, 2, 5, 3),
        (1, 4, 5, 2),
    ]

    mesh = bpy.data.meshes.new(name + " Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(roof_mat)

    obj = bpy.data.objects.new(name, mesh)
    architecture.objects.link(obj)
    obj.location = (x, y, base)
    return obj

def window(x, z, width=1.0, height=1.7):
    # Front facade faces toward negative Y
    cube("Window Frame", (x, -6.07, z),
         (width + 0.22, 0.16, height + 0.22),
         wood, windows, 0.04)

    cube("Glowing Window Glass", (x, -6.17, z),
         (width, 0.05, height), glass, windows)

    cube("Window Vertical Divider", (x, -6.21, z),
         (0.06, 0.06, height), metal, windows)

    cube("Window Horizontal Divider", (x, -6.22, z),
         (width, 0.06, 0.06), metal, windows)

# ==========================================
# ESTATE GROUNDS
# ==========================================

cube("Estate Ground", (0, 0, -0.6),
     (80, 80, 1), ground_mat, grounds)

# ==========================================
# MAIN MANSION
# ==========================================

cube("Main Mansion Structure", (0, 0, 4),
     (18, 12, 8), stone, architecture, 0.12)

gable_roof("Main Gothic Roof", 0, 0, 19, 13, 8, 5)

# Main entrance
cube("Grand Entrance Door", (0, -6.12, 2),
     (2.4, 0.3, 4), wood, details, 0.08)

cube("Door Left Panel", (-0.55, -6.30, 2),
     (0.8, 0.05, 2.9), wood, details, 0.03)

cube("Door Right Panel", (0.55, -6.30, 2),
     (0.8, 0.05, 2.9), wood, details, 0.03)

# Entrance pillars
for x in [-2, 2]:
    cube("Entrance Pillar", (x, -6.4, 2.2),
         (0.45, 0.5, 4.4), stone, details, 0.08)

# Front staircase
for i in range(5):
    cube(
        "Entrance Stair " + str(i + 1),
        (0, -7.2 - i * 0.65, 0.15 - i * 0.12),
        (5.5, 0.75, 0.3),
        stone, details, 0.06
    )

# ==========================================
# SIDE TOWERS
# ==========================================

for x in [-8.5, 8.5]:
    cube("Tower Structure", (x, -3, 5),
         (5, 6, 10), stone, architecture, 0.1)

    bpy.ops.mesh.primitive_cone_add(
        vertices=8,
        radius1=3.8,
        radius2=0,
        depth=5,
        location=(x, -3, 12.5)
    )

    tower_roof = bpy.context.object
    tower_roof.name = "Gothic Tower Roof"
    tower_roof.data.materials.append(roof_mat)
    move_to_collection(tower_roof, architecture)

    for z in [3.5, 6.5, 9]:
        cube("Tower Window", (x, -6.08, z),
             (1.1, 0.12, 1.5), glass, windows)

# ==========================================
# MAIN FACADE WINDOWS
# ==========================================

for x in [-6, -3.5, 3.5, 6]:
    window(x, 3.0)

    cube("Upper Window Frame", (x, -6.08, 6.2),
         (1.1, 0.12, 1.5), glass, windows)

# ==========================================
# CHIMNEYS
# ==========================================

for x in [-5, 5]:
    cube("Stone Chimney", (x, 1, 11),
         (1.3, 1.3, 5), stone, details, 0.08)

    cube("Chimney Cap", (x, 1, 13.5),
         (1.7, 1.7, 0.3), roof_mat, details)

# ==========================================
# LIGHTING
# ==========================================

world = bpy.context.scene.world
world.color = (0.035, 0.045, 0.07)

def area_light(name, location, power, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size

    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector((0, 0, 4)) - obj.location).to_track_quat("-Z", "Y").to_euler()

area_light("Moonlight", (2, -15, 22), 1800, (0.48, 0.60, 0.85), 12)
area_light("Entrance Warm Light", (0, -10, 5), 350, (1.0, 0.62, 0.3), 5)

# ==========================================
# CAMERA
# ==========================================

bpy.ops.object.camera_add(location=(23, -34, 17))
camera = bpy.context.object
camera.name = "Blackwood Mansion Camera"
camera.rotation_euler = (
    Vector((0, 0, 5)) - camera.location
).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 42
bpy.context.scene.camera = camera

# ==========================================
# RENDER SETTINGS
# ==========================================

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

# Camera view and selection
bpy.ops.object.select_all(action="DESELECT")
camera.select_set(True)
bpy.context.view_layer.objects.active = camera

print("CASE ZERO: BLACKWOOD MANSION CREATED SUCCESSFULLY")
print("Original geometry and materials generated.")
