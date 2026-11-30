import bpy
import math
from mathutils import Vector
from pathlib import Path

# ============================================================
# CASE ZERO - RAVENSHOLLOW ESTATE
# Asset: Library Executive Desk
# Blender: 5.x
# Output:
#   assets/blender/furniture/library_desk.blend
#   assets/models/furniture/library_desk.glb
#
# Standalone asset. Does NOT modify the existing mansion file.
# Units: metres. Origin: centre of desk footprint at floor level.
# ============================================================

ROOT = Path(__file__).resolve().parents[3]
BLEND_DIR = ROOT / "assets" / "blender" / "furniture"
MODEL_DIR = ROOT / "assets" / "models" / "furniture"
BLEND_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BLEND_PATH = BLEND_DIR / "library_desk.blend"
GLB_PATH = MODEL_DIR / "library_desk.glb"

# ---------- Reset this standalone scene ----------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
    # Remove unused data from this generated asset scene only.
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset_collection = bpy.data.collections.new("CASE ZERO | Library Executive Desk")
scene.collection.children.link(asset_collection)

# ---------- Materials ----------
def make_mat(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

walnut = make_mat("Walnut | Deep aged brown", (0.105, 0.043, 0.020), 0.0, 0.32)
walnut_light = make_mat("Walnut | Raised panel", (0.17, 0.071, 0.029), 0.0, 0.34)
walnut_dark = make_mat("Walnut | Shadow detail", (0.045, 0.018, 0.009), 0.0, 0.4)
brass = make_mat("Antique brass", (0.48, 0.29, 0.085), 0.72, 0.26)
leather = make_mat("Writing leather | Oxblood", (0.105, 0.018, 0.022), 0.0, 0.68)
leather_edge = make_mat("Leather stitched border", (0.29, 0.11, 0.075), 0.0, 0.58)
black = make_mat("Dark recess", (0.012, 0.009, 0.007), 0.0, 0.5)

# Put every created object into the asset collection.
def move_to_asset(obj):
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    asset_collection.objects.link(obj)
    return obj

def bevel(obj, width=0.025, segments=3):
    mod = obj.modifiers.new("Soft crafted edges", "BEVEL")
    mod.width = width
    mod.segments = segments
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def cube(name, location, scale, material, bevel_width=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = move_to_asset(bpy.context.object)
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    if bevel_width:
        bevel(obj, bevel_width, 3)
    return obj

def cylinder(name, location, radius, depth, material, rotation=(0, 0, 0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth,
        location=location, rotation=rotation
    )
    obj = move_to_asset(bpy.context.object)
    obj.name = name
    if material:
        obj.data.materials.append(material)
    bevel(obj, 0.006, 2)
    return obj

def uv_sphere(name, location, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=location)
    obj = move_to_asset(bpy.context.object)
    obj.name = name
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj

# ---------- Main proportions ----------
# Overall: 2.20m wide x 1.05m deep x 1.34m high.
# Desk front faces -Y; back faces +Y.
# Top surface height: 1.08m.
W = 2.20
D = 1.05
TOP_Z = 1.08

# Two side pedestal cabinets.
for side, x in (("Left", -0.78), ("Right", 0.78)):
    cube(f"{side} pedestal | cabinet body", (x, 0.015, 0.51),
         (0.57, 0.88, 0.88), walnut, 0.035)

    # Lower plinth and upper moulding.
    cube(f"{side} pedestal | plinth", (x, 0.015, 0.095),
         (0.63, 0.94, 0.16), walnut_dark, 0.025)
    cube(f"{side} pedestal | plinth cap", (x, 0.015, 0.18),
         (0.61, 0.92, 0.055), walnut_light, 0.012)

    # Three drawer fronts on the front (-Y) face.
    for idx, z in enumerate((0.34, 0.59, 0.84), start=1):
        cube(f"{side} pedestal | drawer {idx}", (x, -0.438, z),
             (0.49, 0.055, 0.205), walnut_light, 0.018)

        # Raised inset panel.
        cube(f"{side} pedestal | drawer {idx} inset", (x, -0.470, z),
             (0.405, 0.012, 0.135), walnut, 0.012)

        # Brass escutcheon and pull.
        cylinder(f"{side} drawer {idx} brass backplate",
                 (x, -0.484, z), 0.052, 0.012, brass,
                 rotation=(math.radians(90), 0, 0), vertices=32)
        cylinder(f"{side} drawer {idx} pull stem",
                 (x, -0.505, z), 0.018, 0.045, brass,
                 rotation=(math.radians(90), 0, 0), vertices=16)
        uv_sphere(f"{side} drawer {idx} pull knob",
                  (x, -0.535, z), (0.045, 0.028, 0.045), brass)

    # Decorative corner pilasters.
    for dx in (-0.245, 0.245):
        cube(f"{side} pedestal | front corner stile",
             (x + dx, -0.455, 0.56), (0.035, 0.035, 0.72),
             walnut_dark, 0.008)

# Central kneehole modesty panel, set toward rear.
cube("Central modesty panel", (0, 0.365, 0.69),
     (0.98, 0.075, 0.47), walnut, 0.025)
cube("Modesty panel raised centre", (0, 0.320, 0.69),
     (0.72, 0.018, 0.30), walnut_light, 0.018)
cube("Modesty panel inset", (0, 0.307, 0.69),
     (0.60, 0.012, 0.20), walnut, 0.012)

# Main desktop and layered moulded edge.
cube("Desktop main slab", (0, 0, TOP_Z - 0.055),
     (W, D, 0.11), walnut, 0.045)
cube("Desktop upper moulding", (0, 0, TOP_Z + 0.005),
     (W + 0.035, D + 0.035, 0.035), walnut_light, 0.018)
cube("Desktop front apron", (0, -0.455, 0.965),
     (1.10, 0.10, 0.17), walnut_light, 0.025)
cube("Desktop apron shadow line", (0, -0.512, 0.96),
     (0.92, 0.012, 0.035), walnut_dark, 0.006)

# Oxblood leather writing insert, bordered with narrow trim.
cube("Leather writing inset", (0, -0.015, TOP_Z + 0.026),
     (1.08, 0.66, 0.018), leather, 0.012)
# Four thin border strips around the leather.
cube("Leather border front", (0, -0.355, TOP_Z + 0.039),
     (1.12, 0.018, 0.012), leather_edge, 0.004)
cube("Leather border back", (0, 0.325, TOP_Z + 0.039),
     (1.12, 0.018, 0.012), leather_edge, 0.004)
for x in (-0.555, 0.555):
    cube("Leather border side", (x, -0.015, TOP_Z + 0.039),
         (0.018, 0.68, 0.012), leather_edge, 0.004)

# Small brass corner studs on the writing surface.
for x in (-0.51, 0.51):
    for y in (-0.31, 0.28):
        cylinder("Leather corner brass stud",
                 (x, y, TOP_Z + 0.049), 0.012, 0.008, brass, vertices=16)

# Carved-looking apron ornaments: restrained brass rosettes.
for x in (-0.42, 0.42):
    cylinder("Apron brass rosette", (x, -0.522, 0.965),
             0.022, 0.008, brass,
             rotation=(math.radians(90), 0, 0), vertices=24)

# Four subtle brass feet caps.
for x in (-0.98, 0.98):
    for y in (-0.34, 0.34):
        cylinder("Pedestal foot brass ferrule",
                 (x, y, 0.035), 0.055, 0.045, brass, vertices=24)

# Asset metadata on root empty for Three.js-side identification.
root = bpy.data.objects.new("ASSET_ROOT | CZ_LIBRARY_DESK", None)
asset_collection.objects.link(root)
root.empty_display_type = "PLAIN_AXES"
root.empty_display_size = 0.18
root.location = (0, 0, 0)
root["asset_id"] = "cz.library.executive_desk"
root["asset_type"] = "furniture"
root["interactable"] = False
root["collision"] = "use simplified box collider in Three.js"
root["dimensions_m"] = "2.20 x 1.05 x 1.34"
root["description"] = "Antique walnut executive desk with oxblood leather writing insert"

# Parent all desk mesh objects to the root without changing world transforms.
for obj in list(asset_collection.objects):
    if obj != root:
        obj.parent = root

# ---------- Export settings ----------
# Select all asset objects; export GLB with applied modifiers and materials.
bpy.ops.object.select_all(action="DESELECT")
for obj in asset_collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root

# Save editable Blender source.
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

# Export only this asset collection.
bpy.ops.export_scene.gltf(
    filepath=str(GLB_PATH),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False
)

print("\n" + "=" * 60)
print("CASE ZERO LIBRARY DESK CREATED")
print(f"BLEND: {BLEND_PATH}")
print(f"GLB:   {GLB_PATH}")
print("Dimensions: 2.20m wide x 1.05m deep x 1.34m high")
print("=" * 60)
