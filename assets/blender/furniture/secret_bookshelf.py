import bpy
import math
from pathlib import Path

# ============================================================
# CASE ZERO | RAVENSHOLLOW ESTATE
# Asset: Movable Secret Bookshelf
# Blender 5.x | Standalone generation
#
# Outputs:
#   assets/blender/furniture/secret_bookshelf.blend
#   assets/models/furniture/secret_bookshelf.glb
#
# Dimensions approx: 2.35m wide x 0.48m deep x 2.65m high
# Front faces -Y. Pivot/root is at LEFT FRONT FLOOR CORNER.
# Rotate root around local Z to animate opening in Three.js.
# ============================================================

ROOT = Path(__file__).resolve().parents[3]
BLEND_DIR = ROOT / "assets" / "blender" / "furniture"
MODEL_DIR = ROOT / "assets" / "models" / "furniture"
BLEND_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
BLEND_PATH = BLEND_DIR / "secret_bookshelf.blend"
GLB_PATH = MODEL_DIR / "secret_bookshelf.glb"

# This is a fresh standalone scene; the existing mansion is never opened.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset_col = bpy.data.collections.new("CASE ZERO | Secret Movable Bookshelf")
scene.collection.children.link(asset_col)

def mat(name, color, metallic=0.0, roughness=0.48):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

wood = mat("Bookshelf | Aged dark walnut", (0.075, 0.029, 0.014), 0, 0.34)
wood_mid = mat("Bookshelf | Raised walnut panels", (0.14, 0.052, 0.022), 0, 0.36)
wood_dark = mat("Bookshelf | Recesses", (0.025, 0.012, 0.008), 0, 0.5)
gold = mat("Bookshelf | Aged brass", (0.43, 0.25, 0.075), 0.72, 0.28)
book_colors = [
    mat("Book leather | Burgundy", (0.19, 0.018, 0.027), 0, 0.52),
    mat("Book leather | Forest green", (0.025, 0.095, 0.058), 0, 0.52),
    mat("Book leather | Midnight blue", (0.018, 0.045, 0.105), 0, 0.5),
    mat("Book leather | Umber", (0.16, 0.065, 0.025), 0, 0.55),
    mat("Book leather | Charcoal", (0.035, 0.032, 0.029), 0, 0.58),
]

def link_asset(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    asset_col.objects.link(obj)
    return obj

def bevel(obj, width=0.012, segments=2):
    b = obj.modifiers.new("Hand-finished softened edges", "BEVEL")
    b.width = width
    b.segments = segments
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

def cylinder(name, loc, radius, depth, material, rot=(0, 0, 0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot
    )
    o = link_asset(bpy.context.object)
    o.name = name
    if material:
        o.data.materials.append(material)
    bevel(o, 0.003, 2)
    return o

# Coordinate convention:
# Hinge/root at (0,0,0), bookcase extends +X and +Z.
# Front is -Y. Main depth spans -0.24 to +0.24.
W, D, H = 2.35, 0.48, 2.65
front_y = -D / 2 - 0.012
back_y = D / 2

# Structural carcass.
cube("Carcass | back board", (W/2, 0.205, H/2), (W-0.12, 0.07, H-0.18), wood_dark, 0.008)
cube("Carcass | left side", (0.055, 0, H/2), (0.11, D, H), wood, 0.018)
cube("Carcass | right side", (W-0.055, 0, H/2), (0.11, D, H), wood, 0.018)
cube("Carcass | base plinth", (W/2, 0, 0.09), (W, D+0.04, 0.18), wood, 0.025)
cube("Carcass | top board", (W/2, 0, H-0.12), (W, D, 0.16), wood, 0.02)

# Recessed back panels behind the shelves.
for z in (0.48, 1.05, 1.62, 2.19):
    cube("Back | inset panel", (W/2, 0.158, z), (W-0.34, 0.018, 0.49), wood, 0.008)

# Shelves with front nosing.
shelf_z = (0.39, 0.94, 1.49, 2.04, 2.48)
for i, z in enumerate(shelf_z, start=1):
    cube(f"Shelf {i} | board", (W/2, -0.005, z), (W-0.16, D-0.035, 0.075), wood_mid, 0.012)
    cube(f"Shelf {i} | front nosing", (W/2, front_y-0.006, z+0.005),
         (W-0.12, 0.045, 0.09), wood, 0.009)

# Vertical dividers add believable joinery and break the shelf spans.
for x in (0.82, 1.55):
    cube("Shelf bay | vertical divider", (x, 0.01, 1.43), (0.055, 0.39, 2.02), wood, 0.012)

# Front side pilasters and moulded trim.
for x in (0.12, W-0.12):
    cube("Front | carved pilaster", (x, front_y-0.018, 1.34), (0.105, 0.075, 2.38), wood_mid, 0.018)
    cube("Front | pilaster inset", (x, front_y-0.060, 1.34), (0.042, 0.012, 1.98), wood, 0.006)
    for z in (0.42, 2.22):
        cube("Front | pilaster collar", (x, front_y-0.025, z), (0.14, 0.09, 0.075), gold, 0.008)

# Crown moulding: layered stepped cornice.
cube("Crown | lower moulding", (W/2, 0, 2.53), (W+0.08, D+0.08, 0.075), wood_mid, 0.018)
cube("Crown | main cornice", (W/2, 0, 2.60), (W+0.15, D+0.12, 0.075), wood, 0.018)
cube("Crown | top cap", (W/2, 0, 2.655), (W+0.19, D+0.15, 0.035), wood_mid, 0.012)

# Base moulding.
cube("Base | upper moulding", (W/2, 0, 0.19), (W+0.06, D+0.07, 0.055), wood_mid, 0.012)

# Decorative brass pin details along the crown.
for x in (0.22, 0.48, 0.74, 1.00, 1.26, 1.52, 1.78, 2.04, 2.30):
    cylinder("Crown | brass pin", (x, front_y-0.068, 2.60), 0.012, 0.008, gold,
             rot=(math.radians(90), 0, 0), verts=12)

# Books: individual simple bevelled mesh blocks with subtle spine bands.
# Deterministic hand-laid pattern; all books remain part of the asset.
book_rows = [
    (0.43, (0.18, 0.82)),
    (0.98, (0.18, 0.82)),
    (1.53, (0.18, 0.82)),
    (2.08, (0.18, 0.82)),
]
heights = [0.31, 0.38, 0.34, 0.42, 0.29, 0.36, 0.40, 0.32, 0.37]
widths  = [0.105,0.12,0.09,0.13,0.10,0.115,0.095,0.12,0.105]

for row_index, (base_z, _) in enumerate(book_rows):
    x = 0.22
    book_index = 0
    max_x = W - 0.22
    while x < max_x - 0.12:
        w = widths[(book_index + row_index*2) % len(widths)]
        h = heights[(book_index*2 + row_index) % len(heights)]
        # Leave a few deliberate gaps so the shelves feel used, not repetitive.
        if not (row_index == 1 and 5 <= book_index <= 6) and not (row_index == 3 and book_index == 2):
            y = -0.095 + (0.012 if book_index % 3 == 0 else 0)
            z = base_z + 0.045 + h/2
            b = cube(f"Book | row {row_index+1} | volume {book_index+1}",
                     (x+w/2, y, z), (w, 0.17, h),
                     book_colors[(book_index + row_index) % len(book_colors)], 0.008)
            # Gold spine rules facing the room.
            for dz in (-h*0.31, h*0.31):
                cube("Book | gilt spine rule",
                     (x+w/2, y-0.088, z+dz), (w*0.72, 0.008, 0.012), gold, 0.002)
            cube("Book | title cartouche",
                 (x+w/2, y-0.091, z), (w*0.42, 0.008, min(0.075, h*0.25)), gold, 0.003)
        x += w + 0.018
        book_index += 1

# A few horizontal stacks on the lower shelf for natural variation.
for i in range(3):
    cube(f"Stacked book | lower shelf {i+1}",
         (1.18 + i*0.12, -0.075, 0.49 + i*0.035),
         (0.30, 0.20, 0.055), book_colors[(i+2) % len(book_colors)], 0.006)

# Concealed activation handle: small brass pull disguised as a decorative spine fitting.
cylinder("Secret mechanism | brass escutcheon",
         (W-0.17, front_y-0.078, 1.27), 0.045, 0.012, gold,
         rot=(math.radians(90), 0, 0), verts=32)
cube("Secret mechanism | hidden pull tab",
     (W-0.17, front_y-0.092, 1.27), (0.018, 0.018, 0.09), gold, 0.006)

# Hinge barrels along the LEFT side (hinge axis is Z at X=0).
for z in (0.24, 1.28, 2.38):
    cylinder("Secret mechanism | hinge barrel", (0.018, 0.255, z), 0.035, 0.18, gold, verts=20)
    cylinder("Secret mechanism | hinge pin cap", (0.018, 0.255, z+0.105), 0.043, 0.025, gold, verts=24)

# Root at hinge pivot. Child object world transforms remain unchanged.
root = bpy.data.objects.new("ASSET_ROOT | CZ_SECRET_BOOKSHELF_PIVOT", None)
asset_col.objects.link(root)
root.empty_display_type = "CIRCLE"
root.empty_display_size = 0.22
root.location = (0, 0, 0)
root["asset_id"] = "cz.ravenshollow.secret_bookshelf"
root["asset_type"] = "interactive_furniture"
root["interactable"] = True
root["interaction_id"] = "west_library.secret_bookshelf"
root["pivot"] = "left vertical edge at floor level"
root["animation_hint"] = "Rotate root around local Z; closed=0 radians; open approx -1.35 radians"
root["dimensions_m"] = "2.35 x 0.48 x 2.65"
root["front_direction"] = "-Y"
root["description"] = "Victorian walnut bookcase concealing the Ravenshollow archive passage"

for obj in list(asset_col.objects):
    if obj != root:
        obj.parent = root

# Export root and all geometry only.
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
print("CASE ZERO SECRET BOOKSHELF CREATED")
print(f"BLEND: {BLEND_PATH}")
print(f"GLB:   {GLB_PATH}")
print("Pivot: left vertical edge at floor level")
print("Three.js animation: rotate root around local Z")
print("="*62)
