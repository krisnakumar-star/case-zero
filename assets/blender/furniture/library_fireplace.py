import bpy
import math
from mathutils import Vector
from pathlib import Path

# ============================================================
# CASE ZERO | RAVENSHOLLOW ESTATE
# Asset: Victorian Library Fireplace
# Blender 5.x | Standalone generation
#
# Outputs:
#   assets/blender/furniture/library_fireplace.blend
#   assets/models/furniture/library_fireplace.glb
#
# Approx dimensions: 1.75m wide x 0.62m deep x 1.62m high
# Front faces -Y. Origin: centre of fireplace footprint, floor.
# ============================================================

ROOT = Path(__file__).resolve().parents[3]
BLEND_DIR = ROOT / "assets" / "blender" / "furniture"
MODEL_DIR = ROOT / "assets" / "models" / "furniture"
BLEND_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
BLEND_PATH = BLEND_DIR / "library_fireplace.blend"
GLB_PATH = MODEL_DIR / "library_fireplace.glb"

# Fresh standalone scene. The existing mansion file is never opened.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
asset_col = bpy.data.collections.new("CASE ZERO | Victorian Library Fireplace")
scene.collection.children.link(asset_col)

def make_mat(name, color, metallic=0.0, roughness=0.5, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*emission, 1.0)
    return m

stone = make_mat("Fireplace | warm aged limestone", (0.34, 0.29, 0.22), 0, 0.82)
stone_light = make_mat("Fireplace | worn stone highlights", (0.48, 0.41, 0.31), 0, 0.78)
stone_dark = make_mat("Fireplace | joints and recesses", (0.12, 0.095, 0.07), 0, 0.9)
wood = make_mat("Fireplace | dark carved walnut", (0.075, 0.027, 0.012), 0, 0.34)
wood_high = make_mat("Fireplace | walnut raised details", (0.16, 0.055, 0.021), 0, 0.36)
iron = make_mat("Fireplace | blackened iron", (0.025, 0.028, 0.03), 0.78, 0.34)
brass = make_mat("Fireplace | aged brass", (0.42, 0.24, 0.07), 0.72, 0.28)
coal = make_mat("Fireplace | charcoal", (0.018, 0.012, 0.009), 0, 0.95)
ember = make_mat("Fireplace | glowing embers", (0.25, 0.035, 0.006), 0, 0.55,
                 emission=(1.0, 0.075, 0.008), emission_strength=2.5)
flame_outer = make_mat("Fire | amber flame", (0.9, 0.16, 0.015), 0, 0.4,
                       emission=(1.0, 0.12, 0.008), emission_strength=3.5)
flame_inner = make_mat("Fire | golden flame core", (1.0, 0.55, 0.08), 0, 0.35,
                       emission=(1.0, 0.38, 0.035), emission_strength=5.0)

def link_asset(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    asset_col.objects.link(obj)
    return obj

def bevel(obj, width=0.012, segments=3):
    mod = obj.modifiers.new("Softened crafted edges", "BEVEL")
    mod.width = width
    mod.segments = segments
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def cube(name, loc, dims, material, edge=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = link_asset(bpy.context.object)
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if edge:
        bevel(o, edge, 3)
    return o

def cylinder(name, loc, radius, depth, material, rot=(0,0,0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = link_asset(bpy.context.object)
    o.name = name
    if material:
        o.data.materials.append(material)
    bevel(o, 0.004, 2)
    return o

def uv_sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=loc)
    o = link_asset(bpy.context.object)
    o.name = name
    o.scale = scale
    if material:
        o.data.materials.append(material)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def cone_between(name, start, end, radius1, radius2, material, vertices=20):
    a, b = Vector(start), Vector(end)
    direction = b - a
    mid = (a + b) / 2
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2,
                                    depth=direction.length, location=mid)
    o = link_asset(bpy.context.object)
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = direction.to_track_quat("Z", "Y")
    if material:
        o.data.materials.append(material)
    bevel(o, 0.003, 2)
    return o

# Fireplace is centred at X=0. Front faces -Y.
W = 1.75
D = 0.62
H = 1.62
front = -D/2

# Hearth slab and raised front lip.
cube("Hearth | broad stone slab", (0, -0.03, 0.075), (1.88, 0.78, 0.15), stone, 0.035)
cube("Hearth | front bevelled lip", (0, -0.43, 0.12), (1.82, 0.08, 0.12), stone_light, 0.018)
cube("Hearth | dark inset top", (0, -0.02, 0.158), (1.55, 0.50, 0.018), stone_dark, 0.008)

# Rear backing panel.
cube("Fireplace | rear masonry body", (0, 0.17, 0.79), (1.55, 0.24, 1.42), stone, 0.025)

# Firebox cavity: dark back, side returns and top lintel.
cube("Firebox | dark back", (0, 0.015, 0.62), (0.88, 0.025, 0.86), coal, 0.008)
cube("Firebox | left inner return", (-0.47, -0.11, 0.62), (0.055, 0.25, 0.90), stone_dark, 0.008)
cube("Firebox | right inner return", (0.47, -0.11, 0.62), (0.055, 0.25, 0.90), stone_dark, 0.008)
cube("Firebox | upper lintel", (0, -0.11, 1.075), (1.00, 0.25, 0.075), stone_light, 0.012)

# Stone jambs and block-like masonry details.
for x in (-0.64, 0.64):
    cube("Stone | vertical jamb", (x, -0.13, 0.70), (0.25, 0.30, 1.12), stone_light, 0.025)
    cube("Stone | jamb inset", (x, -0.292, 0.70), (0.12, 0.018, 0.80), stone, 0.008)
    for z in (0.28, 0.53, 0.78, 1.03):
        cube("Stone | jamb block joint", (x, -0.305, z), (0.22, 0.008, 0.012), stone_dark, 0.002)

# Carved walnut mantel shelf and frieze.
cube("Mantel | lower support rail", (0, -0.20, 1.27), (1.66, 0.42, 0.12), wood, 0.025)
cube("Mantel | carved frieze", (0, -0.225, 1.39), (1.72, 0.40, 0.16), wood_high, 0.025)
cube("Mantel | top shelf", (0, -0.19, 1.51), (1.82, 0.48, 0.12), wood, 0.035)
cube("Mantel | upper moulding", (0, -0.19, 1.585), (1.78, 0.45, 0.035), wood_high, 0.012)

# Frieze inset and brass rosettes.
cube("Mantel | central recessed panel", (0, -0.432, 1.39), (0.70, 0.012, 0.085), wood, 0.008)
for x in (-0.48, 0.48):
    cylinder("Mantel | brass rosette", (x, -0.445, 1.39), 0.035, 0.012, brass,
             rot=(math.radians(90),0,0), verts=32)
    uv_sphere("Mantel | carved end ornament", (x, -0.44, 1.39), (0.018,0.012,0.055), wood_high)

# Pilaster capitals and base blocks.
for x in (-0.64, 0.64):
    cube("Mantel | pilaster capital", (x, -0.34, 1.18), (0.31, 0.12, 0.09), wood_high, 0.014)
    cube("Mantel | pilaster base", (x, -0.34, 0.20), (0.31, 0.12, 0.09), wood_high, 0.014)

# Iron grate: horizontal bars and uprights in front of the fire.
for z in (0.28, 0.38):
    cylinder("Grate | horizontal iron bar", (0, -0.245, z), 0.014, 0.82, iron,
             rot=(0, math.radians(90), 0), verts=16)
for x in (-0.34, -0.17, 0, 0.17, 0.34):
    cylinder("Grate | vertical iron bar", (x, -0.245, 0.52), 0.012, 0.48, iron, verts=16)

# Logs angled across the firebox.
cone_between("Firewood | left log", (-0.34, -0.12, 0.28), (0.25, -0.12, 0.40),
             0.045, 0.04, wood_high, 16)
cone_between("Firewood | right log", (-0.22, -0.04, 0.38), (0.34, -0.04, 0.30),
             0.04, 0.035, wood, 16)
for loc in ((-0.22,-0.14,0.30),(0.25,-0.14,0.40),(0.30,-0.06,0.31)):
    uv_sphere("Firewood | glowing ember", loc, (0.075,0.035,0.018), ember)

# Ember bed.
for x in (-0.28, -0.12, 0.05, 0.21, 0.31):
    uv_sphere("Fire | ember bed", (x, -0.19, 0.25), (0.07,0.035,0.025), ember)

# Stylised tapered flame tongues, with warm emissive materials.
flame_specs = [
    (-0.25, 0.42, 0.19, 0.075),
    (-0.08, 0.50, 0.25, 0.095),
    (0.12, 0.45, 0.21, 0.085),
    (0.27, 0.40, 0.16, 0.065),
]
for i, (x, z0, height, radius) in enumerate(flame_specs):
    cone_between(f"Fire | outer flame {i+1}",
                 (x, -0.16, z0), (x + (0.025 if i%2 else -0.02), -0.16, z0+height),
                 radius, 0.008, flame_outer, 20)
    cone_between(f"Fire | inner flame {i+1}",
                 (x, -0.185, z0+0.015), (x-0.012, -0.185, z0+height*0.68),
                 radius*0.48, 0.004, flame_inner, 16)

# Brass tool hooks and small decorative medallion.
for x in (-0.76, 0.76):
    cylinder("Mantel | brass tool hook", (x, -0.40, 0.55), 0.018, 0.035, brass,
             rot=(math.radians(90),0,0), verts=16)
cylinder("Mantel | central brass medallion", (0, -0.445, 1.39), 0.027, 0.012, brass,
         rot=(math.radians(90),0,0), verts=32)

# Root metadata for Three.js integration.
root = bpy.data.objects.new("ASSET_ROOT | CZ_LIBRARY_FIREPLACE", None)
asset_col.objects.link(root)
root.empty_display_type = "PLAIN_AXES"
root.empty_display_size = 0.18
root.location = (0,0,0)
root["asset_id"] = "cz.ravenshollow.library_fireplace"
root["asset_type"] = "environment_furniture"
root["interactable"] = False
root["evidence_anchor"] = "E07"
root["dimensions_m"] = "1.75 x 0.62 x 1.62"
root["front_direction"] = "-Y"
root["description"] = "Victorian limestone and walnut library fireplace with iron grate and emissive fire"

for obj in list(asset_col.objects):
    if obj != root:
        obj.parent = root

bpy.ops.object.select_all(action="DESELECT")
for obj in asset_col.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
bpy.ops.export_scene.gltf(
    filepath=str(GLB_PATH),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False
)

print("\n" + "="*62)
print("CASE ZERO LIBRARY FIREPLACE CREATED")
print(f"BLEND: {BLEND_PATH}")
print(f"GLB:   {GLB_PATH}")
print("Dimensions: approx 1.75m x 0.62m x 1.62m")
print("Evidence anchor: E07 (burnt document)")
print("="*62)
