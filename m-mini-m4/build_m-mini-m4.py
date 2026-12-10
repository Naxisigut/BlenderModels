"""
Procedural 2024 Apple Mac mini (M4) 3D Model Generator for Blender 4.2+ / 5.x
- Real-world dimensions: 127.0 x 127.0 x 50.0 mm
- Clean unibody anodized aluminum chassis (NO Apple logo)
- Accurate front ports (2x USB-C, 3.5mm jack, status LED)
- Accurate rear ports (AC power, Ethernet, HDMI, 3x Thunderbolt)
- Circular floating black pedestal base with thermal vent ring & underside power button
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


OUTPUT_DIR = "/Users/sdj_mac_air/Desktop/Repos/Blender/m-mini-m4"
BLEND_PATH = os.path.join(OUTPUT_DIR, "m-mini-m4.blend")
GLB_PATH = os.path.join(OUTPUT_DIR, "m-mini-m4.glb")

# Real-world dimensions (in meters)
MM = 0.001
WIDTH = 127.0 * MM
DEPTH = 127.0 * MM
TOTAL_HEIGHT = 50.0 * MM

# Vertical breakdown
BASE_HEIGHT = 4.6 * MM          # Visible lift from desk (Z=0) to bottom of aluminum shell
BODY_Z_MIN = 4.2 * MM           # Slight overlap into pedestal recess
BODY_Z_MAX = TOTAL_HEIGHT       # 50.0 mm
CORNER_RADIUS = 16.0 * MM       # Vertical XY corner radius
TOP_BEVEL = 0.95 * MM           # Crisp CNC-milled top edge fillet
BOTTOM_BEVEL = 1.5 * MM         # Tight bottom undercut fillet

# Normalized CCW outer contour extracted from LocalServe app-icon.png ("LS" mark)
LS_LOGO_CONTOUR = [
    (0.14964, 0.47660), (0.12285, 0.47651), (0.11300, 0.47354), (0.10291, 0.47317),
    (0.04475, 0.45840), (0.01154, 0.44511), (-0.01272, 0.43293), (-0.04134, 0.41503),
    (-0.07477, 0.38870), (-0.10611, 0.35358), (-0.12069, 0.33161), (-0.13619, 0.30071),
    (-0.14699, 0.26843), (-0.15430, 0.23590), (-0.15454, 0.17589), (-0.15133, 0.16283),
    (-0.15095, 0.15274), (-0.14367, 0.12354), (-0.13287, 0.09458), (-0.12185, 0.07250),
    (-0.10133, 0.04318), (-0.07308, 0.01493), (-0.03265, -0.01439), (0.02814, -0.04650),
    (0.07374, -0.06401), (0.12466, -0.07973), (0.16334, -0.09739), (0.18934, -0.11458),
    (0.21095, -0.13619), (0.22150, -0.15223), (0.23004, -0.17337), (0.23402, -0.18929),
    (0.23425, -0.21276), (0.22487, -0.24314), (0.20932, -0.26413), (0.18534, -0.27992),
    (0.16552, -0.28656), (0.14300, -0.29073), (-0.14964, -0.29073), (-0.16878, -0.28651),
    (-0.19211, -0.27683), (-0.21575, -0.25394), (-0.22593, -0.23434), (-0.23094, -0.21276),
    (-0.23103, 0.35548), (-0.23495, 0.37479), (-0.24250, 0.39704), (-0.25132, 0.41467),
    (-0.26406, 0.43183), (-0.27903, 0.44680), (-0.30284, 0.46285), (-0.32941, 0.47261),
    (-0.35885, 0.47683), (-0.38477, 0.47261), (-0.40920, 0.46399), (-0.43995, 0.44493),
    (-0.46008, 0.42518), (-0.47282, 0.40803), (-0.48497, 0.38375), (-0.49246, 0.36144),
    (-0.50000, 0.31905), (-0.49993, -0.08304), (-0.50000, -0.25926), (-0.49676, -0.27233),
    (-0.49644, -0.28905), (-0.48497, -0.33060), (-0.47480, -0.35366), (-0.45157, -0.39012),
    (-0.41691, -0.42524), (-0.40010, -0.43831), (-0.38144, -0.44954), (-0.34722, -0.46504),
    (-0.30567, -0.47651), (-0.29225, -0.47683), (-0.27919, -0.48007), (0.25594, -0.48007),
    (0.30171, -0.47256), (0.33725, -0.46172), (0.36030, -0.45155), (0.40193, -0.42355),
    (0.43351, -0.39197), (0.45951, -0.35486), (0.47923, -0.31490), (0.48914, -0.28504),
    (0.49644, -0.25252), (0.49676, -0.23910), (0.50000, -0.22604), (0.49976, -0.16936),
    (0.48914, -0.12022), (0.47833, -0.09126), (0.46731, -0.06918), (0.44015, -0.02990),
    (0.42023, -0.00991), (0.36815, 0.02768), (0.30735, 0.05646), (0.26840, 0.07065),
    (0.17007, 0.10208), (0.13444, 0.11626), (0.10150, 0.13638), (0.07324, 0.16460),
    (0.06312, 0.18427), (0.05830, 0.19926), (0.05830, 0.22924), (0.06334, 0.24404),
    (0.07140, 0.25577), (0.07824, 0.26226), (0.09790, 0.27238), (0.12617, 0.28052),
    (0.35559, 0.28061), (0.36866, 0.28385), (0.38538, 0.28417), (0.40375, 0.28895),
    (0.43995, 0.30911), (0.45012, 0.31889), (0.45951, 0.33274), (0.46836, 0.35036),
    (0.47318, 0.36535), (0.47260, 0.39804), (0.46067, 0.42576), (0.45012, 0.44179),
    (0.44179, 0.45012), (0.42794, 0.45951), (0.40137, 0.47258), (0.36224, 0.48007),
    (0.16592, 0.48007), (0.15778, 0.47833),
]


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, collection):
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)


def set_smooth_with_weighted_normals(obj, angle_deg=35.0):
    """Blender 4.2+/5.x compatible smooth shading with clean hard-surface normals."""
    mesh = obj.data
    if not isinstance(mesh, bpy.types.Mesh):
        return
    # Smooth all polygons
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    # Mark sharp edges where dihedral angle exceeds threshold
    bm = bmesh.new()
    bm.from_mesh(mesh)
    threshold = math.radians(angle_deg)
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            angle = edge.calc_face_angle(0.0)
            edge.smooth = angle < threshold
        else:
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    # Add WeightedNormal modifier for flat-face reflection perfection
    mod = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
    mod.keep_sharp = True


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def create_materials():
    mats = {}

    # 1. Anodized Silver Aluminum (Apple bead-blasted finish)
    m_alu = bpy.data.materials.new("MacMini_Aluminum")
    m_alu.use_nodes = True
    nt = m_alu.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.83, 0.84, 0.85, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.90
    bsdf.inputs["Roughness"].default_value = 0.26

    # Subtle micro-grain roughness & bump for realistic anodized aluminum
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4200.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = 0.35
    map_r.inputs["From Max"].default_value = 0.65
    map_r.inputs["To Min"].default_value = 0.23
    map_r.inputs["To Max"].default_value = 0.29

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.012
    bump.inputs["Distance"].default_value = 0.0001

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["aluminum"] = m_alu

    # 2. Matte Black Pedestal Plastic
    m_black = bpy.data.materials.new("MacMini_Base_Black")
    m_black.use_nodes = True
    bsdf = m_black.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.025, 0.026, 0.028, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.42
    mats["base_black"] = m_black

    # 3. Bottom Silicone / Rubber Foot
    m_rubber = bpy.data.materials.new("MacMini_Rubber_Foot")
    m_rubber.use_nodes = True
    bsdf = m_rubber.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.055, 0.057, 0.06, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["rubber"] = m_rubber

    # 4. Deep Port Interior (pure matte black so ports have crisp dark depth)
    m_cavity = bpy.data.materials.new("MacMini_Port_Cavity")
    m_cavity.use_nodes = True
    bsdf = m_cavity.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.002, 0.002, 0.003, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.94
    mats["port_cavity"] = m_cavity

    # 5. Port Metal Shield / Collar (darkened gunmetal so USB-C doesn't wash out under studio IBL)
    m_pmetal = bpy.data.materials.new("MacMini_Port_Metal")
    m_pmetal.use_nodes = True
    bsdf = m_pmetal.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.032, 0.034, 0.038, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.42
    mats["port_metal"] = m_pmetal

    # 6. Copper / Gold Contacts (for AC pins & subtle internal contacts)
    m_pin = bpy.data.materials.new("MacMini_Metal_Pins")
    m_pin.use_nodes = True
    bsdf = m_pin.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.68, 0.66, 0.60, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.20
    mats["pins"] = m_pin

    # 7. Status LED (soft warm white)
    m_led = bpy.data.materials.new("MacMini_Status_LED")
    m_led.use_nodes = True
    bsdf = m_led.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.15
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.92, 0.96, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 3.5
    mats["led"] = m_led

    # 8. Obsidian Piano-Black Inlaid Top Logo (authentic Mac mini Apple logo finish)
    m_logo = bpy.data.materials.new("MacMini_Top_Logo")
    m_logo.use_nodes = True
    bsdf = m_logo.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.008, 0.009, 0.011, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.08
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    mats["top_logo"] = m_logo

    return mats


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------
def create_rounded_rect_profile(width, depth, radius, corner_segs=16):
    """Return 2D (x, y) CCW points for a centered rounded rectangle."""
    hw = width / 2.0
    hd = depth / 2.0
    r = min(radius, hw - 1e-5, hd - 1e-5)
    pts = []
    corners = [
        (hw - r, hd - r, 0.0, math.pi / 2.0),
        (-hw + r, hd - r, math.pi / 2.0, math.pi),
        (-hw + r, -hd + r, math.pi, 1.5 * math.pi),
        (hw - r, -hd + r, 1.5 * math.pi, 2.0 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(corner_segs + 1):
            t = i / corner_segs
            a = a0 + (a1 - a0) * t
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def build_chassis_mesh(name, mats):
    """
    Build the unibody aluminum shell directly via lofted rounded-rect rings
    so top/bottom fillets and vertical corners are mathematically exact and smooth.
    """
    bm = bmesh.new()

    # Build vertical profile of (z, inset_from_outer_edge)
    # Bottom fillet (Z_MIN to Z_MIN + BOTTOM_BEVEL) -> Straight wall -> Top fillet (Z_MAX - TOP_BEVEL to Z_MAX)
    bot_segs = 8
    top_segs = 8
    z_rings = []

    # Bottom fillet: curves inward toward the bottom underside
    for i in range(bot_segs + 1):
        theta = (math.pi / 2.0) * (i / bot_segs)  # 0 at bottom-inner, pi/2 at outer vertical wall
        z = BODY_Z_MIN + BOTTOM_BEVEL * (1.0 - math.cos(theta))
        inset = BOTTOM_BEVEL * (1.0 - math.sin(theta))
        z_rings.append((z, inset))

    # Top fillet: curves inward toward the flat top surface
    for i in range(top_segs + 1):
        theta = (math.pi / 2.0) * (i / top_segs)  # 0 at outer vertical wall, pi/2 at top-inner
        z = (BODY_Z_MAX - TOP_BEVEL) + TOP_BEVEL * math.sin(theta)
        inset = TOP_BEVEL * (1.0 - math.cos(theta))
        z_rings.append((z, inset))

    corner_segs = 18
    rings_verts = []
    for z, inset in z_rings:
        w = WIDTH - 2.0 * inset
        d = DEPTH - 2.0 * inset
        r = max(1.0 * MM, CORNER_RADIUS - inset)
        pts = create_rounded_rect_profile(w, d, r, corner_segs=corner_segs)
        ring = [bm.verts.new((x, y, z)) for (x, y) in pts]
        rings_verts.append(ring)

    n = len(rings_verts[0])
    # Connect rings with quad strips
    for ri in range(len(rings_verts) - 1):
        r0 = rings_verts[ri]
        r1 = rings_verts[ri + 1]
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    # Cap top (flat clean surface, NO logo) and bottom
    top_face = bm.faces.new(rings_verts[-1])
    bot_face = bm.faces.new(list(reversed(rings_verts[0])))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mats["aluminum"])
    return obj


def make_stadium_cutter(name, width, height, depth, location, rotation=(0, 0, 0), segs=12):
    """Create a pill/stadium-shaped prism along local Y (depth) for USB-C / power cutouts."""
    bm = bmesh.new()
    r = height / 2.0
    straight = max(0.0, width - height)
    hx = straight / 2.0

    pts = []
    # Right semicircle
    for i in range(segs + 1):
        a = -math.pi / 2.0 + math.pi * (i / segs)
        pts.append((hx + r * math.cos(a), r * math.sin(a)))
    # Left semicircle
    for i in range(segs + 1):
        a = math.pi / 2.0 + math.pi * (i / segs)
        pts.append((-hx + r * math.cos(a), r * math.sin(a)))

    hy = depth / 2.0
    front_v = [bm.verts.new((x, -hy, z)) for (x, z) in pts]
    back_v = [bm.verts.new((x, hy, z)) for (x, z) in pts]

    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((front_v[i], front_v[ni], back_v[ni], back_v[i]))
    bm.faces.new(list(reversed(front_v)))
    bm.faces.new(back_v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def make_rounded_box_cutter(name, width, height, depth, corner_r, location, segs=6):
    """Create a rounded-rectangle prism along local Y for AC power / Ethernet cutouts."""
    bm = bmesh.new()
    pts = create_rounded_rect_profile(width, height, corner_r, corner_segs=segs)
    hy = depth / 2.0
    front_v = [bm.verts.new((x, -hy, z)) for (x, z) in pts]
    back_v = [bm.verts.new((x, hy, z)) for (x, z) in pts]

    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((front_v[i], front_v[ni], back_v[ni], back_v[i]))
    bm.faces.new(list(reversed(front_v)))
    bm.faces.new(back_v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return obj


def make_hdmi_cutter(name, width, height, depth, location):
    """Create a realistic HDMI trapezoidal prism along local Y."""
    bm = bmesh.new()
    hw = width / 2.0
    hh = height / 2.0
    chamfer_x = 1.6 * MM
    chamfer_z = 1.4 * MM

    # HDMI profile: flat top, angled bottom corners
    pts = [
        (-hw, hh),
        (hw, hh),
        (hw, -hh + chamfer_z),
        (hw - chamfer_x, -hh),
        (-hw + chamfer_x, -hh),
        (-hw, -hh + chamfer_z),
    ]
    hy = depth / 2.0
    front_v = [bm.verts.new((x, -hy, z)) for (x, z) in pts]
    back_v = [bm.verts.new((x, hy, z)) for (x, z) in pts]
    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((front_v[i], front_v[ni], back_v[ni], back_v[i]))
    bm.faces.new(list(reversed(front_v)))
    bm.faces.new(back_v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return obj


def make_cylinder_cutter(name, radius, depth, location, segs=32):
    """Create a cylinder oriented along Y axis for headphone jack / LED."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=Matrix.Rotation(math.pi / 2.0, 4, "X"),
    )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return obj


def apply_boolean_cut(target_obj, cutter_obj, col):
    """Apply a clean EXACT boolean difference and remove the temporary cutter."""
    link_obj(cutter_obj, col)
    mod = target_obj.modifiers.new(name=f"Cut_{cutter_obj.name}", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter_obj

    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

    mesh_data = cutter_obj.data
    bpy.data.objects.remove(cutter_obj, do_unlink=True)
    bpy.data.meshes.remove(mesh_data, do_unlink=True)


def make_hollow_pocket(name, outer_pts, depth, y_surface, facing_sign, mat_wall):
    """Create a hollow recessed pocket (inner walls + deep back cap, NO front cap) so ports have real depth."""
    bm = bmesh.new()
    y0 = y_surface - facing_sign * 0.15 * MM
    y1 = y_surface - facing_sign * (0.15 * MM + depth)

    v0 = [bm.verts.new((px, y0, pz)) for px, pz in outer_pts]
    v1 = [bm.verts.new((px, y1, pz)) for px, pz in outer_pts]
    n = len(outer_pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    # Cap only the deep back wall (facing outward toward the viewer)
    bm.faces.new(v1 if facing_sign > 0 else list(reversed(v1)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Flip normals inward so interior walls & back wall are lit from the port opening
    for f in bm.faces:
        f.normal_flip()

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat_wall)
    return obj


def add_usbc_detail(name, x, y_surface, z, facing_sign, mats, col, parent):
    """
    Add realistic internal USB-C hollow dark cavity + metallic sleeve + center tongue tab.
    facing_sign: -1 for front face (Y = -DEPTH/2), +1 for rear face (Y = +DEPTH/2).
    """
    objs = []
    # Build stadium profile points centered at (x, z)
    def stadium_pts(w, h, segs=10):
        r = h / 2.0
        hx = max(0.0, w - h) / 2.0
        pts = []
        for i in range(segs + 1):
            a = -math.pi / 2.0 + math.pi * (i / segs)
            pts.append((x + hx + r * math.cos(a), z + r * math.sin(a)))
        for i in range(segs + 1):
            a = math.pi / 2.0 + math.pi * (i / segs)
            pts.append((x - hx + r * math.cos(a), z + r * math.sin(a)))
        return pts

    # 1. Hollow dark recessed inner pocket (no front cap!)
    cav = make_hollow_pocket(
        f"{name}_Cavity",
        stadium_pts(8.55 * MM, 2.85 * MM),
        depth=5.2 * MM,
        y_surface=y_surface,
        facing_sign=facing_sign,
        mat_wall=mats["port_cavity"],
    )
    link_obj(cav, col)
    cav.parent = parent
    objs.append(cav)

    # 2. Inner brushed-metal sleeve rim (recessed 0.35mm inside aluminum opening)
    bm = bmesh.new()
    outer_pts = stadium_pts(8.65 * MM, 2.95 * MM)
    inner_pts = stadium_pts(8.05 * MM, 2.35 * MM)

    sleeve_len = 2.8 * MM
    y0 = y_surface - facing_sign * 0.35 * MM
    y1 = y_surface - facing_sign * (0.35 * MM + sleeve_len)
    n = len(outer_pts)

    ov0 = [bm.verts.new((px, y0, pz)) for px, pz in outer_pts]
    iv0 = [bm.verts.new((px, y0, pz)) for px, pz in inner_pts]
    iv1 = [bm.verts.new((px, y1, pz)) for px, pz in inner_pts]
    ov1 = [bm.verts.new((px, y1, pz)) for px, pz in outer_pts]

    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((ov0[i], ov0[ni], iv0[ni], iv0[i]))
        bm.faces.new((iv0[i], iv0[ni], iv1[ni], iv1[i]))
        bm.faces.new((ov1[i], ov1[ni], ov0[ni], ov0[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(f"{name}_Sleeve")
    bm.to_mesh(m)
    bm.free()
    sleeve = bpy.data.objects.new(f"{name}_Sleeve", m)
    sleeve.data.materials.append(mats["port_metal"])
    link_obj(sleeve, col)
    sleeve.parent = parent
    objs.append(sleeve)

    # 3. Center USB-C tongue tab (recessed deeper inside dark cavity)
    tongue_depth = 3.0 * MM
    y_tongue = y_surface - facing_sign * (2.2 * MM + tongue_depth / 2.0)
    tongue = make_rounded_box_cutter(
        f"{name}_Tongue", 6.0 * MM, 0.65 * MM, tongue_depth, 0.20 * MM, (x, y_tongue, z), segs=4
    )
    tongue.data.materials.append(mats["port_metal"])
    link_obj(tongue, col)
    tongue.parent = parent
    objs.append(tongue)

    return objs


def build_pedestal_and_bottom(mats, col, parent):
    """Build the floating circular matte-black base, rubber foot ring, vent fins, and underside power button."""
    # 1. Main circular pedestal (slightly tapered cylinder, centered at XY=0, Z=0.4mm to Z=6.2mm)
    # Recessed underneath the aluminum shell so the Mac mini appears to float!
    bm = bmesh.new()
    segs = 96
    # Profile of (radius, z) from bottom center to outer edge and up into body
    profile = [
        (46.5 * MM, 0.35 * MM),
        (48.0 * MM, 0.65 * MM),
        (49.5 * MM, 1.40 * MM),
        (51.8 * MM, 4.60 * MM),
        (52.2 * MM, 6.20 * MM),
    ]
    rings = []
    for r, z in profile:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)

    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    # Cap bottom & top
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new("Base_Black_Pedestal")
    bm.to_mesh(mesh)
    bm.free()
    pedestal = bpy.data.objects.new("Base_Black_Pedestal", mesh)
    pedestal.data.materials.append(mats["base_black"])
    set_smooth_with_weighted_normals(pedestal, angle_deg=40.0)
    link_obj(pedestal, col)
    pedestal.parent = parent

    # 2. Bottom Silicone / Rubber Foot Ring (touches Z = 0.0 exactly)
    bm = bmesh.new()
    segs = 96
    r_in = 43.0 * MM
    r_out = 46.8 * MM
    z_bot = 0.0
    z_top = 0.55 * MM

    v_bi = [bm.verts.new((r_in * math.cos(2 * math.pi * i / segs), r_in * math.sin(2 * math.pi * i / segs), z_bot)) for i in range(segs)]
    v_bo = [bm.verts.new((r_out * math.cos(2 * math.pi * i / segs), r_out * math.sin(2 * math.pi * i / segs), z_bot)) for i in range(segs)]
    v_to = [bm.verts.new((r_out * math.cos(2 * math.pi * i / segs), r_out * math.sin(2 * math.pi * i / segs), z_top)) for i in range(segs)]
    v_ti = [bm.verts.new((r_in * math.cos(2 * math.pi * i / segs), r_in * math.sin(2 * math.pi * i / segs), z_top)) for i in range(segs)]

    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((v_bi[i], v_bo[i], v_bo[ni], v_bi[ni]))  # bottom face
        bm.faces.new((v_bo[i], v_to[i], v_to[ni], v_bo[ni]))  # outer wall
        bm.faces.new((v_to[i], v_ti[i], v_ti[ni], v_to[ni]))  # top face
        bm.faces.new((v_ti[i], v_bi[i], v_bi[ni], v_ti[ni]))  # inner wall

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Base_Rubber_Foot")
    bm.to_mesh(mesh)
    bm.free()
    foot = bpy.data.objects.new("Base_Rubber_Foot", mesh)
    foot.data.materials.append(mats["rubber"])
    set_smooth_with_weighted_normals(foot, angle_deg=45.0)
    link_obj(foot, col)
    foot.parent = parent

    # 3. Recessed Thermal Vent Ring (tucked cleanly inside pedestal perimeter so outer profile stays sleek)
    bm = bmesh.new()
    fin_count = 64
    r_inner_fin = 47.2 * MM
    r_outer_fin = 49.4 * MM
    z0, z1 = 2.8 * MM, 4.4 * MM
    half_thick = 0.35 * MM

    for i in range(fin_count):
        ang = 2.0 * math.pi * i / fin_count
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa * half_thick, ca * half_thick

        p0 = (r_inner_fin * ca - tx, r_inner_fin * sa - ty)
        p1 = (r_outer_fin * ca - tx, r_outer_fin * sa - ty)
        p2 = (r_outer_fin * ca + tx, r_outer_fin * sa + ty)
        p3 = (r_inner_fin * ca + tx, r_inner_fin * sa + ty)

        vb = [bm.verts.new((px, py, z0)) for px, py in (p0, p1, p2, p3)]
        vt = [bm.verts.new((px, py, z1)) for px, py in (p0, p1, p2, p3)]
        for k in range(4):
            nk = (k + 1) % 4
            bm.faces.new((vb[k], vb[nk], vt[nk], vt[k]))
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Base_Vent_Grille")
    bm.to_mesh(mesh)
    bm.free()
    grille = bpy.data.objects.new("Base_Vent_Grille", mesh)
    grille.data.materials.append(mats["port_cavity"])
    link_obj(grille, col)
    grille.parent = parent

    # 4. Underside Power Button (rear-left underside when viewed from front: -X, +Y corner of aluminum bottom)
    # Located on the flat underside aluminum bevel / near the rear-left corner
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=32,
        radius1=4.2 * MM,
        radius2=4.0 * MM,
        depth=1.2 * MM,
    )
    mesh = bpy.data.meshes.new("Base_Power_Button")
    bm.to_mesh(mesh)
    bm.free()
    pwr_btn = bpy.data.objects.new("Base_Power_Button", mesh)
    pwr_btn.location = (-43.0 * MM, 43.0 * MM, BODY_Z_MIN - 0.1 * MM)
    pwr_btn.data.materials.append(mats["base_black"])
    set_smooth_with_weighted_normals(pwr_btn, angle_deg=45.0)
    link_obj(pwr_btn, col)
    pwr_btn.parent = parent


def build_rear_port_details(chassis, mats, col, parent):
    """Cut rear ports into aluminum chassis and populate realistic hollow port interiors."""
    y_rear = DEPTH / 2.0
    z_row = 21.5 * MM

    # Rear ports looking from +Y toward -Y (Left to Right = +X to -X):
    # 1. AC Power Port (X = +36.2 mm)
    x_pwr = 36.2 * MM
    pwr_w, pwr_h = 15.6 * MM, 9.8 * MM
    cutter = make_rounded_box_cutter("Cut_Power", pwr_w, pwr_h, 12.0 * MM, 2.2 * MM, (x_pwr, y_rear - 2.0 * MM, z_row))
    apply_boolean_cut(chassis, cutter, col)

    # Hollow dark power socket recess
    pwr_pts = [(x_pwr + px, z_row + pz) for px, pz in create_rounded_rect_profile(pwr_w - 0.25 * MM, pwr_h - 0.25 * MM, 2.1 * MM, corner_segs=6)]
    pwr_cav = make_hollow_pocket("Rear_Power_Cavity", pwr_pts, 6.2 * MM, y_rear, +1.0, mats["port_cavity"])
    link_obj(pwr_cav, col)
    pwr_cav.parent = parent

    # 2 cylindrical AC metal pins inside power socket
    for dx in (-3.6 * MM, 3.6 * MM):
        pin = make_cylinder_cutter(f"Rear_Power_Pin_{dx:.4f}", 1.15 * MM, 5.2 * MM, (x_pwr + dx, y_rear - 3.6 * MM, z_row), segs=20)
        pin.data.materials.append(mats["pins"])
        set_smooth_with_weighted_normals(pin, angle_deg=45.0)
        link_obj(pin, col)
        pin.parent = parent

    # 2. Ethernet RJ-45 Port (X = +17.35 mm)
    x_eth = 17.35 * MM
    eth_w, eth_h = 12.2 * MM, 10.2 * MM
    cutter = make_rounded_box_cutter("Cut_Ethernet", eth_w, eth_h, 12.0 * MM, 0.8 * MM, (x_eth, y_rear - 2.0 * MM, z_row))
    apply_boolean_cut(chassis, cutter, col)

    eth_pts = [(x_eth + px, z_row + pz) for px, pz in create_rounded_rect_profile(eth_w - 0.25 * MM, eth_h - 0.25 * MM, 0.7 * MM, corner_segs=5)]
    eth_cav = make_hollow_pocket("Rear_Ethernet_Cavity", eth_pts, 6.5 * MM, y_rear, +1.0, mats["port_cavity"])
    link_obj(eth_cav, col)
    eth_cav.parent = parent

    # Subtle gold contact pins inside Ethernet top
    for i in range(8):
        px = x_eth + (-3.5 + i) * 1.0 * MM
        c_pin = make_rounded_box_cutter(f"Eth_Pin_{i}", 0.35 * MM, 1.8 * MM, 3.2 * MM, 0.05 * MM, (px, y_rear - 3.2 * MM, z_row + 3.2 * MM), segs=2)
        c_pin.data.materials.append(mats["pins"])
        link_obj(c_pin, col)
        c_pin.parent = parent

    # 3. HDMI 2.1 Port (X = -0.25 mm)
    x_hdmi = -0.25 * MM
    hdmi_w, hdmi_h = 14.0 * MM, 4.8 * MM
    cutter = make_hdmi_cutter("Cut_HDMI", hdmi_w, hdmi_h, 12.0 * MM, (x_hdmi, y_rear - 2.0 * MM, z_row))
    apply_boolean_cut(chassis, cutter, col)

    hw, hh = (hdmi_w - 0.25 * MM) / 2.0, (hdmi_h - 0.25 * MM) / 2.0
    cx, cz = 1.55 * MM, 1.35 * MM
    hdmi_pts = [
        (x_hdmi - hw, z_row + hh),
        (x_hdmi + hw, z_row + hh),
        (x_hdmi + hw, z_row - hh + cz),
        (x_hdmi + hw - cx, z_row - hh),
        (x_hdmi - hw + cx, z_row - hh),
        (x_hdmi - hw, z_row - hh + cz),
    ]
    hdmi_cav = make_hollow_pocket("Rear_HDMI_Cavity", hdmi_pts, 5.8 * MM, y_rear, +1.0, mats["port_cavity"])
    link_obj(hdmi_cav, col)
    hdmi_cav.parent = parent

    hdmi_tongue = make_rounded_box_cutter("Rear_HDMI_Tongue", 10.6 * MM, 0.9 * MM, 4.0 * MM, 0.18 * MM, (x_hdmi, y_rear - 3.2 * MM, z_row + 0.3 * MM), segs=3)
    hdmi_tongue.data.materials.append(mats["port_metal"])
    link_obj(hdmi_tongue, col)
    hdmi_tongue.parent = parent

    # 4. Three Thunderbolt (USB-C) Ports
    for idx, x_tb in enumerate((-16.05 * MM, -27.85 * MM, -39.65 * MM), start=1):
        cutter = make_stadium_cutter(f"Cut_TB_{idx}", 8.8 * MM, 3.1 * MM, 12.0 * MM, (x_tb, y_rear - 2.0 * MM, z_row))
        apply_boolean_cut(chassis, cutter, col)
        add_usbc_detail(f"Rear_TB_{idx}", x_tb, y_rear, z_row, +1.0, mats, col, parent)


def build_front_port_details(chassis, mats, col, parent):
    """Cut front ports (2x USB-C, 3.5mm headphone jack, status LED) on Y = -DEPTH/2."""
    y_front = -DEPTH / 2.0
    z_front = 17.5 * MM

    # 1. Front USB-C 1 & 2 (left to right on lower-right half of front face)
    for idx, x_u in enumerate((8.5 * MM, 21.0 * MM), start=1):
        cutter = make_stadium_cutter(f"Cut_Front_USBC_{idx}", 8.8 * MM, 3.1 * MM, 12.0 * MM, (x_u, y_front + 2.0 * MM, z_front))
        apply_boolean_cut(chassis, cutter, col)
        add_usbc_detail(f"Front_USBC_{idx}", x_u, y_front, z_front, -1.0, mats, col, parent)

    # 2. 3.5mm Headphone Jack (X = +33.0 mm)
    x_jack = 33.0 * MM
    cutter = make_cylinder_cutter("Cut_Headphone", 1.95 * MM, 12.0 * MM, (x_jack, y_front + 2.0 * MM, z_front), segs=32)
    apply_boolean_cut(chassis, cutter, col)

    jack_pts = [(x_jack + 1.82 * MM * math.cos(2 * math.pi * i / 32), z_front + 1.82 * MM * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    jack_cav = make_hollow_pocket("Front_Headphone_Cavity", jack_pts, 6.5 * MM, y_front, -1.0, mats["port_cavity"])
    link_obj(jack_cav, col)
    jack_cav.parent = parent

    # 3. Status LED (subtle pinhole on right side, X = +41.0 mm)
    x_led = 41.0 * MM
    cutter = make_cylinder_cutter("Cut_LED", 0.62 * MM, 4.0 * MM, (x_led, y_front + 1.0 * MM, z_front), segs=24)
    apply_boolean_cut(chassis, cutter, col)

    led = make_cylinder_cutter("Front_Status_LED", 0.58 * MM, 1.2 * MM, (x_led, y_front + 0.65 * MM, z_front), segs=24)
    led.data.materials.append(mats["led"])
    link_obj(led, col)
    led.parent = parent


def offset_ccw_polygon(pts, delta):
    """Offset a 2D CCW polygon outward (delta > 0) or inward (delta < 0) along mitered vertex normals."""
    n = len(pts)
    out = []
    for i in range(n):
        x0, y0 = pts[(i - 1) % n]
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]

        # Outward unit normal for CCW edge (p_a -> p_b) is (dy, -dx) / len
        dx1, dy1 = x1 - x0, y1 - y0
        l1 = math.hypot(dx1, dy1) or 1e-9
        n1x, n1y = dy1 / l1, -dx1 / l1

        dx2, dy2 = x2 - x1, y2 - y1
        l2 = math.hypot(dx2, dy2) or 1e-9
        n2x, n2y = dy2 / l2, -dx2 / l2

        mx, my = n1x + n2x, n1y + n2y
        ml = math.hypot(mx, my)
        if ml < 1e-6:
            nx, ny = n1x, n1y
            scale = delta
        else:
            nx, ny = mx / ml, my / ml
            cos_half = max(0.5, nx * n1x + ny * n1y)
            scale = delta / cos_half
        out.append((x1 + nx * scale, y1 + ny * scale))
    return out


def build_top_logo_inlay(chassis, mats, col, parent, size=39.0 * MM):
    """
    CNC-cut a flush pocket into the top aluminum face and inlay a solid micro-beveled
    obsidian-black 3D LS emblem (authentic Mac mini Apple logo construction).
    """
    base_pts = [(x * size, y * size) for (x, y) in LS_LOGO_CONTOUR]

    # 1. Cut crisp 0.60 mm CNC pocket into top aluminum face (+0.05 mm hairline clearance)
    pocket_pts = offset_ccw_polygon(base_pts, 0.05 * MM)
    bm_cut = bmesh.new()
    z_cut_bot = BODY_Z_MAX - 0.60 * MM
    z_cut_top = BODY_Z_MAX + 1.00 * MM
    v_bot = [bm_cut.verts.new((px, py, z_cut_bot)) for (px, py) in pocket_pts]
    v_top = [bm_cut.verts.new((px, py, z_cut_top)) for (px, py) in pocket_pts]
    n = len(pocket_pts)
    for i in range(n):
        ni = (i + 1) % n
        bm_cut.faces.new((v_bot[i], v_bot[ni], v_top[ni], v_top[i]))
    bm_cut.faces.new(list(reversed(v_bot)))
    bm_cut.faces.new(v_top)
    bmesh.ops.recalc_face_normals(bm_cut, faces=bm_cut.faces)

    cut_mesh = bpy.data.meshes.new("Cut_Top_Logo_Pocket")
    bm_cut.to_mesh(cut_mesh)
    bm_cut.free()
    cutter = bpy.data.objects.new("Cut_Top_Logo_Pocket", cut_mesh)
    apply_boolean_cut(chassis, cutter, col)

    # 2. Build solid flush 3D inlay with a jewel-like top perimeter micro-bevel
    # Rings from bottom inside pocket up to dead-flat mirror top plane at Z = BODY_Z_MAX
    bevel_pts = offset_ccw_polygon(base_pts, -0.08 * MM)
    ring_specs = [
        (BODY_Z_MAX - 0.56 * MM, base_pts),
        (BODY_Z_MAX - 0.06 * MM, base_pts),
        (BODY_Z_MAX,             bevel_pts),
    ]

    bm = bmesh.new()
    rings = []
    for z, rpts in ring_specs:
        rings.append([bm.verts.new((px, py, z)) for (px, py) in rpts])

    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    bm.faces.new(list(reversed(rings[0])))
    top_face = bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Assign clean planar UVs
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for loop in face.loops:
            co = loop.vert.co
            loop[uv_layer].uv = (co.x / size + 0.5, co.y / size + 0.5)

    logo_mesh = bpy.data.meshes.new("Top_App_Logo")
    bm.to_mesh(logo_mesh)
    bm.free()

    logo_obj = bpy.data.objects.new("Top_App_Logo", logo_mesh)
    logo_obj.data.materials.append(mats["top_logo"])
    set_smooth_with_weighted_normals(logo_obj, angle_deg=35.0)
    link_obj(logo_obj, col)
    logo_obj.parent = parent
    return logo_obj


# ---------------------------------------------------------------------------
# Studio Lighting, Backdrop & Cameras
# ---------------------------------------------------------------------------
def build_studio(col):
    # Subtle studio floor plane
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.5)
    mesh = bpy.data.meshes.new("Studio_Floor")
    bm.to_mesh(mesh)
    bm.free()
    floor = bpy.data.objects.new("Studio_Floor", mesh)
    floor.location = (0, 0, -0.00005)
    m_floor = bpy.data.materials.new("Studio_Floor_Mat")
    m_floor.use_nodes = True
    bsdf = m_floor.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.36, 0.37, 0.39, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.52
    floor.data.materials.append(m_floor)
    link_obj(floor, col)

    # Studio World Environment (balanced studio tone so silver aluminum pops with crisp contrast)
    world = bpy.data.worlds.new("Studio_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (0.18, 0.19, 0.21, 1.0)
    bg.inputs["Strength"].default_value = 0.45

    def add_area_light(name, loc, target, energy, size_x, size_y, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        link_obj(lobj, col)
        return lobj

    # Key softbox (front-left high)
    add_area_light("Key_Light", (-0.34, -0.36, 0.34), (0, 0, 0.025), energy=3.8, size_x=0.38, size_y=0.28, color=(1.0, 0.99, 0.97))
    # Fill softbox (front-right mid)
    add_area_light("Fill_Light", (0.40, -0.28, 0.20), (0, 0, 0.025), energy=1.6, size_x=0.45, size_y=0.30, color=(0.94, 0.97, 1.0))
    # Rear rim light (top-back for crisp silver edge highlight)
    add_area_light("Rim_Light", (0.06, 0.40, 0.28), (0, 0, 0.03), energy=3.0, size_x=0.50, size_y=0.18, color=(1.0, 1.0, 1.0))
    # Subtle rear fill so back ports render clearly too
    add_area_light("Rear_Fill", (-0.30, 0.36, 0.14), (0, 0.06, 0.02), energy=1.8, size_x=0.35, size_y=0.20, color=(0.98, 0.99, 1.0))

    # Hero Camera
    cam_data = bpy.data.cameras.new("Camera_Hero")
    cam_data.lens = 85.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new("Camera_Hero", cam_data)
    link_obj(cam, col)
    bpy.context.scene.camera = cam
    return cam


def point_camera(cam, location, target):
    cam.location = location
    direction = Vector(target) - Vector(location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def configure_render(samples=48, res_x=1200, res_y=900):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    clear_scene()

    col_model = get_or_create_collection("MacMini_M4")
    col_studio = get_or_create_collection("Studio_Setup")

    mats = create_materials()

    # Root Empty for convenient transform
    root = bpy.data.objects.new("MacMini_M4_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.05
    link_obj(root, col_model)

    # Build main aluminum unibody chassis (clean top, NO Apple logo)
    chassis = build_chassis_mesh("Chassis_Aluminum", mats)
    link_obj(chassis, col_model)
    chassis.parent = root

    # Cut ports and add internal port details
    build_front_port_details(chassis, mats, col_model, root)
    build_rear_port_details(chassis, mats, col_model, root)

    # Cut CNC pocket and inlay flush obsidian-black LS emblem on top surface
    build_top_logo_inlay(chassis, mats, col_model, root)

    # Finalize clean hard-surface normals on chassis AFTER booleans
    set_smooth_with_weighted_normals(chassis, angle_deg=32.0)

    # Build floating circular black base, rubber foot, vent grille, underside power button
    build_pedestal_and_bottom(mats, col_model, root)

    # Build studio lighting & camera
    cam = build_studio(col_studio)
    configure_render(samples=48, res_x=1200, res_y=900)

    # Set default hero angle before saving .blend
    point_camera(cam, (-0.25, -0.40, 0.195), (0.0, 0.0, 0.024))

    # Save .blend file
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved Blender file: {BLEND_PATH}")

    # Render multi-angle previews for visual verification
    views = [
        ("preview_front.png", (-0.25, -0.40, 0.195), (0.0, 0.0, 0.024)),
        ("preview_rear.png", (0.22, 0.42, 0.175), (0.0, 0.0, 0.024)),
        ("preview_bottom.png", (-0.22, 0.30, -0.22), (0.0, 0.0, 0.015)),
    ]

    # Hide floor for bottom view so we can see the underside clearly
    floor = bpy.data.objects.get("Studio_Floor")
    for filename, loc, tgt in views:
        if floor:
            floor.hide_render = (filename == "preview_bottom.png")
        point_camera(cam, loc, tgt)
        bpy.context.scene.render.filepath = os.path.join(OUTPUT_DIR, filename)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {filename}")

    # Restore hero camera and floor visibility, then re-save clean .blend
    if floor:
        floor.hide_render = False
    point_camera(cam, (-0.25, -0.40, 0.195), (0.0, 0.0, 0.024))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # Export clean GLB containing only the MacMini_M4 collection.
    # Unlink procedural noise nodes before glTF export so Blender writes explicit roughnessFactor.
    m_alu = bpy.data.materials.get("MacMini_Aluminum")
    if m_alu and m_alu.node_tree:
        bsdf = m_alu.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            for sock_name in ("Roughness", "Normal"):
                sock = bsdf.inputs.get(sock_name)
                if sock:
                    for link in list(sock.links):
                        m_alu.node_tree.links.remove(link)
            bsdf.inputs["Roughness"].default_value = 0.26

    bpy.ops.object.select_all(action="DESELECT")
    for obj in col_model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )
    print(f"Exported GLB file: {GLB_PATH}")


if __name__ == "__main__":
    main()
