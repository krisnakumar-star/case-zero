import bpy
import math
from pathlib import Path
from mathutils import Vector

# ================================================================
# CASE ZERO | RAVENSHOLLOW ESTATE
# Remaining furniture generator - SINGLE SCRIPT
# Blender 5.x
#
# Run from project root:
#   blender.exe --background --python assets/blender/furniture/remaining_furniture.py
#
# Creates one editable .blend containing all generated assets and
# exports each asset as its own .glb for Three.js.
#
# Existing mansion, desk, bookshelf and fireplace files are untouched.
# ================================================================

ROOT = Path(__file__).resolve().parents[3]
BLEND_DIR = ROOT / "assets" / "blender" / "furniture"
MODEL_DIR = ROOT / "assets" / "models" / "furniture"
BLEND_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MASTER_BLEND = BLEND_DIR / "remaining_furniture.blend"

# ---------- Shared materials ----------
def material(name, color, metallic=0.0, roughness=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

WALNUT = material("CZ | Dark aged walnut", (0.075, 0.029, 0.014), 0, 0.34)
WALNUT_HI = material("CZ | Walnut raised detail", (0.15, 0.055, 0.022), 0, 0.36)
WALNUT_DARK = material("CZ | Walnut recess", (0.025, 0.012, 0.008), 0, 0.5)
BRASS = material("CZ | Antique brass", (0.43, 0.25, 0.075), 0.72, 0.28)
IRON = material("CZ | Blackened iron", (0.025, 0.028, 0.03), 0.75, 0.35)
LEATHER = material("CZ | Oxblood leather", (0.105, 0.018, 0.022), 0, 0.62)
FABRIC = material("CZ | Deep forest upholstery", (0.025, 0.075, 0.052), 0, 0.86)
PAPER = material("CZ | Aged paper", (0.62, 0.49, 0.30), 0, 0.9)
BOOK_RED = material("CZ | Burgundy book leather", (0.19, 0.018, 0.027), 0, 0.52)
BOOK_GREEN = material("CZ | Green book leather", (0.025, 0.095, 0.058), 0, 0.52)
BOOK_BLUE = material("CZ | Midnight book leather", (0.018, 0.045, 0.105), 0, 0.5)

def new_asset(name, asset_id, asset_type, description, dims):
    col = bpy.data.collections.new("CASE ZERO | " + name)
    bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[col.name]
    root = bpy.data.objects.new("ASSET_ROOT | " + asset_id.upper().replace(".", "_"), None)
    col.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.15
    root["asset_id"] = asset_id
    root["asset_type"] = asset_type
    root["interactable"] = False
    root["dimensions_m"] = dims
    root["description"] = description
    return col, root

CURRENT_COL = None
CURRENT_ROOT = None

def link_obj(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    CURRENT_COL.objects.link(obj)
    return obj

def bevel(obj, width=0.012, segments=2):
    if width:
        mod = obj.modifiers.new("Crafted softened edges", "BEVEL")
        mod.width = width
        mod.segments = segments
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def cube(name, loc, dims, mat, edge=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = link_obj(bpy.context.object)
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    bevel(o, edge, 3)
    return o

def cylinder(name, loc, radius, depth, mat, rot=(0,0,0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = link_obj(bpy.context.object)
    o.name = name
    if mat:
        o.data.materials.append(mat)
    bevel(o, 0.003, 2)
    return o

def sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=loc)
    o = link_obj(bpy.context.object)
    o.name = name
    o.scale = scale
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def cone_between(name, a, b, r1, r2, mat, verts=16):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2,
                                    depth=d.length, location=(a+b)/2)
    o = link_obj(bpy.context.object)
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    if mat:
        o.data.materials.append(mat)
    bevel(o, 0.003, 2)
    return o

def finish_asset(col, root, filename):
    # Keep asset pieces in world positions under a root at the origin.
    for obj in list(col.objects):
        if obj != root:
            obj.parent = root
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    out = MODEL_DIR / (filename + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False
    )
    print("EXPORTED:", out)

def begin_asset(name, asset_id, asset_type, description, dims):
    global CURRENT_COL, CURRENT_ROOT
    CURRENT_COL, CURRENT_ROOT = new_asset(name, asset_id, asset_type, description, dims)
    return CURRENT_COL, CURRENT_ROOT

# ================================================================
# 1. GRANDFATHER CLOCK - Entrance Hall / E01
# Approx 0.72 x 0.42 x 2.35m. Front faces -Y.
# ================================================================
col, root = begin_asset(
    "Grandfather Clock", "cz.ravenshollow.grandfather_clock", "evidence_furniture",
    "Tall walnut grandfather clock with brass pendulum and stopped clock face; evidence anchor E01",
    "0.72 x 0.42 x 2.35"
)
cube("Clock | plinth base", (0,0,0.12), (0.72,0.42,0.24), WALNUT, 0.025)
cube("Clock | base moulding", (0,-0.015,0.28), (0.68,0.40,0.08), WALNUT_HI, 0.014)
cube("Clock | body", (0,0,1.13), (0.56,0.34,1.62), WALNUT, 0.025)
cube("Clock | lower door panel", (0,-0.177,0.73), (0.38,0.025,0.65), WALNUT_HI, 0.015)
cube("Clock | glass inset", (0,-0.194,0.75), (0.29,0.012,0.53), IRON, 0.006)
# Pendulum bob and rod visible behind glass.
cylinder("Clock | pendulum rod", (0,-0.212,0.80), 0.012, 0.42, BRASS, verts=12)
sphere("Clock | pendulum bob", (0,-0.218,0.61), (0.085,0.025,0.10), BRASS)
# Hood and dial.
cube("Clock | hood", (0,0,2.04), (0.70,0.42,0.46), WALNUT_HI, 0.035)
cube("Clock | hood crown", (0,0,2.29), (0.74,0.46,0.08), WALNUT, 0.025)
cylinder("Clock | dial brass bezel", (0,-0.225,2.08), 0.205, 0.045, BRASS,
         rot=(math.radians(90),0,0), verts=48)
cylinder("Clock | dial face", (0,-0.251,2.08), 0.174, 0.012, PAPER,
         rot=(math.radians(90),0,0), verts=48)
cylinder("Clock | dial centre", (0,-0.262,2.08), 0.018, 0.012, BRASS,
         rot=(math.radians(90),0,0), verts=20)
# Hands frozen at 11:47.
for angle, length in ((math.radians(-55),0.12),(math.radians(90),0.085)):
    # thin hand rods laid in dial plane, rotate around face normal.
    hand = cube("Clock | stopped hand", (0,-0.273,2.08), (0.012,0.008,length), IRON, 0.002)
    hand.rotation_euler[1] = angle
# Dial tick marks.
for i in range(12):
    a = 2*math.pi*i/12
    x, z = 0.145*math.sin(a), 2.08 + 0.145*math.cos(a)
    tick = cube("Clock | dial marker", (x,-0.270,z), (0.012,0.007,0.025), WALNUT, 0.002)
    tick.rotation_euler[1] = a
for x in (-0.26,0.26):
    cube("Clock | front stile", (x,-0.19,1.12), (0.045,0.045,1.55), WALNUT_HI, 0.008)
    sphere("Clock | brass finial", (x,-0.205,2.31), (0.035,0.035,0.06), BRASS)
root["evidence_id"] = "E01"
finish_asset(col, root, "grandfather_clock")

# ================================================================
# 2. INVESTIGATION TABLE - West Library
# Approx 1.65 x 0.85 x 0.82m.
# ================================================================
col, root = begin_asset(
    "Investigation Table", "cz.ravenshollow.investigation_table", "interactive_furniture",
    "Library evidence sorting table with leather top and brass corner fittings",
    "1.65 x 0.85 x 0.82"
)
cube("Investigation table | top", (0,0,0.77), (1.65,0.85,0.10), WALNUT, 0.035)
cube("Investigation table | leather inset", (0,-0.01,0.826), (1.35,0.60,0.018), LEATHER, 0.01)
for x in (-0.68,0.68):
    for y in (-0.31,0.29):
        cylinder("Investigation table | brass corner stud", (x,y,0.84), 0.018, 0.012, BRASS, verts=16)
# Aprons and legs.
cube("Investigation table | front apron", (0,-0.36,0.62), (1.42,0.08,0.20), WALNUT_HI, 0.015)
cube("Investigation table | side apron L", (-0.75,0,0.62), (0.08,0.68,0.20), WALNUT_HI, 0.015)
cube("Investigation table | side apron R", (0.75,0,0.62), (0.08,0.68,0.20), WALNUT_HI, 0.015)
for x in (-0.68,0.68):
    for y in (-0.31,0.31):
        cube("Investigation table | tapered leg", (x,y,0.32), (0.12,0.13,0.62), WALNUT, 0.018)
        cube("Investigation table | foot cap", (x,y,0.055), (0.14,0.15,0.07), BRASS, 0.01)
# One central shallow drawer with brass pull.
cube("Investigation table | drawer", (0,-0.414,0.64), (0.48,0.035,0.12), WALNUT, 0.008)
cylinder("Investigation table | drawer escutcheon", (0,-0.44,0.64), 0.025, 0.012, BRASS,
         rot=(math.radians(90),0,0), verts=24)
sphere("Investigation table | drawer pull", (0,-0.465,0.64), (0.035,0.025,0.035), BRASS)
finish_asset(col, root, "investigation_table")

# ================================================================
# 3. VICTORIAN ARMCHAIR - Library seating
# Approx 0.82 x 0.78 x 1.08m.
# ================================================================
col, root = begin_asset(
    "Victorian Armchair", "cz.ravenshollow.victorian_armchair", "furniture",
    "Carved walnut Victorian armchair with deep forest-green upholstery",
    "0.82 x 0.78 x 1.08"
)
# Seat and cushion.
cube("Armchair | seat frame", (0,0,0.46), (0.72,0.66,0.16), WALNUT, 0.035)
cube("Armchair | upholstered seat", (0,-0.015,0.57), (0.66,0.58,0.16), FABRIC, 0.065)
# Back frame and upholstered panel.
cube("Armchair | back frame", (0,0.25,0.86), (0.72,0.16,0.66), WALNUT, 0.04)
cube("Armchair | back cushion", (0,0.145,0.88), (0.57,0.08,0.52), FABRIC, 0.055)
# Arms, rails and supports.
for x in (-0.38,0.38):
    cube("Armchair | arm support", (x,-0.015,0.70), (0.10,0.12,0.34), WALNUT_HI, 0.025)
    cube("Armchair | arm rest", (x,-0.015,0.87), (0.16,0.66,0.10), WALNUT, 0.035)
    sphere("Armchair | arm front finial", (x,-0.31,0.88), (0.075,0.075,0.07), WALNUT_HI)
# Legs and feet.
for x in (-0.29,0.29):
    for y in (-0.24,0.24):
        cube("Armchair | carved leg", (x,y,0.22), (0.095,0.10,0.43), WALNUT, 0.025)
        sphere("Armchair | brass foot ferrule", (x,y,0.045), (0.055,0.055,0.045), BRASS)
# Decorative brass upholstery tacks across the back.
for x in (-0.22,-0.11,0,0.11,0.22):
    sphere("Armchair | upholstery tack", (x,0.095,0.66), (0.012,0.012,0.012), BRASS)
finish_asset(col, root, "victorian_armchair")

# ================================================================
# 4. LIBRARY SIDE TABLE
# Approx 0.62 x 0.52 x 0.68m.
# ================================================================
col, root = begin_asset(
    "Library Side Table", "cz.ravenshollow.library_side_table", "furniture",
    "Small Victorian walnut side table with lower stretcher and brass drawer pull",
    "0.62 x 0.52 x 0.68"
)
cube("Side table | top", (0,0,0.64), (0.62,0.52,0.08), WALNUT, 0.025)
cube("Side table | apron", (0,-0.20,0.53), (0.50,0.08,0.16), WALNUT_HI, 0.012)
cube("Side table | drawer front", (0,-0.246,0.54), (0.32,0.018,0.09), WALNUT, 0.006)
cylinder("Side table | brass drawer pull", (0,-0.265,0.54), 0.018, 0.012, BRASS,
         rot=(math.radians(90),0,0), verts=20)
for x in (-0.24,0.24):
    for y in (-0.19,0.19):
        cube("Side table | leg", (x,y,0.29), (0.075,0.075,0.55), WALNUT, 0.015)
cube("Side table | lower shelf", (0,0,0.20), (0.48,0.38,0.055), WALNUT_HI, 0.012)
finish_asset(col, root, "library_side_table")

# ================================================================
# 5. EAST DINING TABLE - Six-person dinner
# Approx 2.35 x 1.12 x 0.82m.
# ================================================================
col, root = begin_asset(
    "Dining Table", "cz.ravenshollow.dining_table", "furniture",
    "Long Victorian dining table sized for six guests, dark walnut with carved pedestal supports",
    "2.35 x 1.12 x 0.82"
)
cube("Dining table | main top", (0,0,0.76), (2.35,1.12,0.12), WALNUT, 0.045)
cube("Dining table | top inlay panel", (0,-0.01,0.826), (2.05,0.82,0.012), WALNUT_HI, 0.012)
# Apron.
cube("Dining table | front apron", (0,-0.48,0.62), (2.08,0.10,0.20), WALNUT_HI, 0.02)
cube("Dining table | rear apron", (0,0.48,0.62), (2.08,0.10,0.20), WALNUT_HI, 0.02)
# Four substantial legs.
for x in (-0.98,0.98):
    for y in (-0.39,0.39):
        cube("Dining table | leg upper", (x,y,0.36), (0.19,0.19,0.62), WALNUT, 0.035)
        cube("Dining table | carved leg collar", (x,y,0.60), (0.23,0.23,0.08), WALNUT_HI, 0.018)
        cube("Dining table | brass foot", (x,y,0.055), (0.20,0.20,0.08), BRASS, 0.018)
# Subtle table edge inlay.
for y in (-0.51,0.51):
    cube("Dining table | brass edge inlay", (0,y,0.825), (2.12,0.012,0.008), BRASS, 0.002)
finish_asset(col, root, "dining_table")

# ================================================================
# 6. DINING CHAIR - one chair, reusable x6 in Three.js
# Approx 0.55 x 0.58 x 1.05m.
# ================================================================
col, root = begin_asset(
    "Dining Chair", "cz.ravenshollow.dining_chair", "furniture",
    "Victorian walnut dining chair with upholstered seat and carved slat back; instantiate six copies",
    "0.55 x 0.58 x 1.05"
)
cube("Dining chair | seat frame", (0,0,0.48), (0.52,0.52,0.10), WALNUT, 0.025)
cube("Dining chair | seat cushion", (0,-0.01,0.55), (0.46,0.45,0.09), LEATHER, 0.035)
# Back uprights and top rail.
for x in (-0.22,0.22):
    cube("Dining chair | back upright", (x,0.22,0.78), (0.055,0.07,0.52), WALNUT_HI, 0.012)
cube("Dining chair | back top rail", (0,0.22,1.02), (0.52,0.09,0.12), WALNUT, 0.025)
cube("Dining chair | back centre panel", (0,0.22,0.80), (0.34,0.055,0.30), WALNUT, 0.015)
# Decorative back slats.
for x in (-0.11,0,0.11):
    cube("Dining chair | back slat", (x,0.18,0.80), (0.035,0.045,0.27), WALNUT_HI, 0.008)
# Legs.
for x in (-0.20,0.20):
    for y in (-0.19,0.19):
        cube("Dining chair | leg", (x,y,0.25), (0.065,0.07,0.45), WALNUT, 0.012)
finish_asset(col, root, "dining_chair")

# ================================================================
# 7. DESK ACCESSORIES SET - books, papers, inkwell, quill, magnifier
# A single GLB prop set for dressing the library desk.
# Approx bounding box 0.72 x 0.48 x 0.20m.
# ================================================================
col, root = begin_asset(
    "Desk Accessories Set", "cz.ravenshollow.desk_accessories", "interactive_props",
    "Antique library desk dressing: stacked books, folded letters, brass inkwell, quill and magnifier",
    "0.72 x 0.48 x 0.20"
)
# Two stacked books.
cube("Desk prop | bottom book", (-0.20,0.02,0.045), (0.40,0.25,0.07), BOOK_RED, 0.012)
cube("Desk prop | bottom book page block", (-0.20,0.02,0.084), (0.36,0.22,0.012), PAPER, 0.004)
cube("Desk prop | top book", (-0.19,0.02,0.12), (0.34,0.22,0.06), BOOK_GREEN, 0.01)
cube("Desk prop | top book page block", (-0.19,0.02,0.154), (0.30,0.19,0.01), PAPER, 0.003)
# Folded letter and envelope.
cube("Desk prop | letter", (0.22,-0.08,0.018), (0.30,0.20,0.012), PAPER, 0.003)
cube("Desk prop | envelope flap", (0.22,-0.08,0.026), (0.18,0.07,0.006), WALNUT_HI, 0.002)
# Brass inkwell.
cylinder("Desk prop | inkwell body", (0.25,0.20,0.055), 0.065, 0.09, IRON, verts=32)
cylinder("Desk prop | inkwell brass rim", (0.25,0.20,0.105), 0.069, 0.018, BRASS, verts=32)
cylinder("Desk prop | inkwell cap", (0.25,0.20,0.125), 0.038, 0.025, IRON, verts=24)
# Quill pen, angled across the surface.
cone_between("Desk prop | quill shaft", (-0.02,-0.20,0.035), (0.42,-0.02,0.06),
             0.008, 0.004, BRASS, 12)
# Quill feather stylised as a tapered capsule-like cone.
cone_between("Desk prop | feather", (-0.02,-0.20,0.035), (-0.15,-0.29,0.075),
             0.045, 0.003, PAPER, 12)
# Magnifying glass.
cylinder("Desk prop | magnifier rim", (-0.42,-0.12,0.035), 0.075, 0.018, BRASS,
         verts=40)
cylinder("Desk prop | magnifier glass", (-0.42,-0.12,0.046), 0.059, 0.006, PAPER,
         verts=40)
cone_between("Desk prop | magnifier handle", (-0.36,-0.17,0.035), (-0.20,-0.34,0.035),
             0.018, 0.012, WALNUT, 12)
finish_asset(col, root, "desk_accessories")

# Save the complete editable source containing all generated furniture.
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_BLEND))

print("\n" + "="*72)
print("CASE ZERO | REMAINING FURNITURE GENERATION COMPLETE")
print("MASTER BLEND:", MASTER_BLEND)
print("EXPORTED GLB ASSETS:")
for name in (
    "grandfather_clock",
    "investigation_table",
    "victorian_armchair",
    "library_side_table",
    "dining_table",
    "dining_chair",
    "desk_accessories",
):
    print("  -", MODEL_DIR / (name + ".glb"))
print("All assets are separate GLB files for Three.js.")
print("Existing mansion, desk, bookshelf and fireplace were not modified.")
print("="*72)
