"""
NHIẾP HỒN: EQ 300! — BLENDER 1-CLICK CHIBI STARTER KIT GENERATOR
================================================================
Cách dùng (chạy trong 2 giây trên cả máy yếu lẫn máy mạnh!):
1. Mở Blender (3.6 hoặc 4.x - Miễn phí 100%).
2. Chuyển sang tab [Scripting] ở thanh trên cùng.
3. Bấm [Open] → chọn file build_chibi_starter_kit.py này → bấm nút Play (Run Script).
4. Toàn bộ 8 asset Chibi 3D chuẩn tỉ lệ 1:2 (kèm sẵn UV Palette & Face Plate 4x4) sẽ tự xuất hiện!
5. Chọn từng Collection → File → Export → FBX (Scale: 1.0, Forward: -Y, Up: Z, Apply Transform) để kéo thẳng vào UE5!
"""

import bpy
import bmesh
import math
import os

PALETTE_PATH = r"C:\Users\PC\.gemini\antigravity\scratch\NiepHon_EQ300_StarterPack\02_UE5_Textures\T_Chibi_PastelPalette_256.png"
FACES_PATH = r"C:\Users\PC\.gemini\antigravity\scratch\NiepHon_EQ300_StarterPack\02_UE5_Textures\T_Chibi_Faces_4x4_1024.png"


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def make_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_palette_material(name="MI_Chibi_Palette", img_path=PALETTE_PATH, alpha=False):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.62

    tex = nodes.new("ShaderNodeTexImage")
    tex.location = (-350, 260)
    if os.path.exists(img_path):
        tex.image = bpy.data.images.load(img_path, check_existing=True)
    tex.interpolation = 'Closest' if not alpha else 'Linear'
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if alpha:
        links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        mat.blend_method = 'BLEND'
    return mat


def assign_palette_uv(obj, grid_x, grid_y):
    """Map entire mesh UV to the center of cell (grid_x, grid_y) in 8x8 palette (row 0 = top)."""
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    u = (grid_x + 0.5) / 8.0
    v = 1.0 - (grid_y + 0.5) / 8.0
    for loop in uv_layer:
        loop.uv = (u, v)


def smooth_shade(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def add_part(name, prim, loc, scale, mat, gx, gy, col, rot=(0, 0, 0)):
    if prim == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc, rotation=rot)
    elif prim == 'cube':
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    elif prim == 'cyl':
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, location=loc, rotation=rot)
    elif prim == 'cone':
        bpy.ops.mesh.primitive_cone_add(vertices=16, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    assign_palette_uv(obj, gx, gy)
    smooth_shade(obj)
    link_to(obj, col)
    return obj


def build_chibi_base(mat_pal, mat_face):
    """1:2 ratio stylized Chibi Base Mesh + curved 4x4 Face Decal plate."""
    col = make_collection("01_SK_Chibi_Base")
    # Head (large adorable rounded head)
    add_part("Chibi_Head", 'sphere', (0, 0, 1.08), (0.42, 0.39, 0.39), mat_pal, 0, 0, col)
    # Ears
    add_part("Chibi_Ear_L", 'sphere', (-0.40, 0.0, 1.04), (0.09, 0.07, 0.11), mat_pal, 1, 0, col)
    add_part("Chibi_Ear_R", 'sphere', (0.40, 0.0, 1.04), (0.09, 0.07, 0.11), mat_pal, 1, 0, col)
    # Cute Hair Cap + Twin Buns (Lam Chi style)
    add_part("Chibi_Hair_Main", 'sphere', (0, 0.04, 1.15), (0.45, 0.43, 0.40), mat_pal, 0, 1, col)
    add_part("Chibi_Hair_Bun_L", 'sphere', (-0.34, 0.10, 1.44), (0.14, 0.14, 0.14), mat_pal, 0, 1, col)
    add_part("Chibi_Hair_Bun_R", 'sphere', (0.34, 0.10, 1.44), (0.14, 0.14, 0.14), mat_pal, 0, 1, col)
    # Torso (Starfall Pastel Blue Uniform)
    add_part("Chibi_Torso", 'cyl', (0, 0, 0.56), (0.21, 0.17, 0.22), mat_pal, 2, 2, col)
    add_part("Chibi_Skirt", 'cone', (0, 0, 0.34), (0.28, 0.25, 0.14), mat_pal, 4, 2, col)
    # Chubby Arms & Hands
    add_part("Chibi_Arm_L", 'cyl', (-0.28, 0, 0.58), (0.07, 0.07, 0.16), mat_pal, 1, 2, col, rot=(0, 0.35, 0))
    add_part("Chibi_Hand_L", 'sphere', (-0.35, 0, 0.44), (0.075, 0.075, 0.075), mat_pal, 0, 0, col)
    add_part("Chibi_Arm_R", 'cyl', (0.28, 0, 0.58), (0.07, 0.07, 0.16), mat_pal, 1, 2, col, rot=(0, -0.35, 0))
    add_part("Chibi_Hand_R", 'sphere', (0.35, 0, 0.44), (0.075, 0.075, 0.075), mat_pal, 0, 0, col)
    # Legs & Shoes
    add_part("Chibi_Leg_L", 'cyl', (-0.11, 0, 0.18), (0.075, 0.075, 0.14), mat_pal, 0, 0, col)
    add_part("Chibi_Leg_R", 'cyl', (0.11, 0, 0.18), (0.075, 0.075, 0.14), mat_pal, 0, 0, col)
    add_part("Chibi_Shoe_L", 'sphere', (-0.11, -0.04, 0.06), (0.085, 0.12, 0.06), mat_pal, 5, 2, col)
    add_part("Chibi_Shoe_R", 'sphere', (0.11, -0.04, 0.06), (0.085, 0.12, 0.06), mat_pal, 5, 2, col)

    # Curved Face Plate mapped cleanly to cell (0,0) of T_Chibi_Faces_4x4_1024.png
    bpy.ops.mesh.primitive_plane_add(size=0.46, location=(0, -0.395, 1.04), rotation=(math.pi / 2, 0, 0))
    face = bpy.context.active_object
    face.name = "Chibi_FacePlate_4x4"
    face.data.materials.append(mat_face)
    uv = face.data.uv_layers.active.data
    # Map plane to top-left cell (FaceIndex=0) of 4x4 grid
    uv_coords = [(0.0, 0.75), (0.25, 0.75), (0.25, 1.0), (0.0, 1.0)]
    for i, loop in enumerate(uv):
        loop.uv = uv_coords[i % 4]
    link_to(face, col)


def build_fp_arms(mat_pal):
    """Dedicated cute First-Person Arms for Lam Chi POV (Left: Items, Right: Grass Bloodline)."""
    col = make_collection("02_SK_LamChi_FPArms")
    ox = 2.2
    add_part("FP_Sleeve_L", 'cyl', (ox - 0.32, -0.15, 0.50), (0.08, 0.08, 0.24), mat_pal, 2, 2, col, rot=(1.35, 0, -0.15))
    add_part("FP_Hand_L", 'sphere', (ox - 0.28, -0.40, 0.56), (0.095, 0.11, 0.085), mat_pal, 0, 0, col)
    add_part("FP_Sleeve_R", 'cyl', (ox + 0.32, -0.15, 0.50), (0.08, 0.08, 0.24), mat_pal, 2, 2, col, rot=(1.35, 0, 0.15))
    add_part("FP_Hand_R", 'sphere', (ox + 0.28, -0.40, 0.56), (0.095, 0.11, 0.085), mat_pal, 0, 0, col)


def build_props_and_vfx_meshes(mat_pal):
    """5 signature props from the novel + 3 Wild Grass clusters for Niagara Mesh Renderer."""
    col = make_collection("03_SM_Signature_Props")

    # 1. Can Cau Ca (B-rank Fishing Rod)
    add_part("Prop_FishingRod_Handle", 'cyl', (-2.0, 0, 0.4), (0.04, 0.04, 0.22), mat_pal, 3, 3, col)
    add_part("Prop_FishingRod_Pole", 'cone', (-2.0, 0, 1.15), (0.032, 0.032, 0.65), mat_pal, 2, 3, col)
    add_part("Prop_FishingRod_Bobber", 'sphere', (-2.0, -0.25, 1.55), (0.07, 0.07, 0.09), mat_pal, 6, 2, col)

    # 2. Khoai An Do (Tieu Hac's Half-Eaten Sweet Potato projectile!)
    add_part("Prop_SweetPotato_Body", 'sphere', (-1.2, 0, 0.35), (0.14, 0.24, 0.13), mat_pal, 5, 3, col)
    add_part("Prop_SweetPotato_Bite", 'sphere', (-1.2, -0.18, 0.36), (0.10, 0.08, 0.10), mat_pal, 4, 4, col)

    # 3. Thanh Socola (So Hoang Du's Chocolate Bar)
    add_part("Prop_Chocolate_Bar", 'cube', (-0.5, -1.2, 0.22), (0.14, 0.24, 0.035), mat_pal, 4, 3, col)
    add_part("Prop_Chocolate_Wrap", 'cube', (-0.5, -1.08, 0.22), (0.15, 0.12, 0.042), mat_pal, 0, 6, col)

    # 4. Khung Anh Gia Dinh (Ch1 Nha Ba Nguoi Key Clue)
    add_part("Prop_PhotoFrame_Border", 'cube', (0.5, -1.2, 0.32), (0.22, 0.03, 0.16), mat_pal, 3, 3, col)
    add_part("Prop_PhotoFrame_Paper", 'cube', (0.5, -1.22, 0.32), (0.18, 0.015, 0.12), mat_pal, 0, 3, col)

    # 5. Co Dai Khong Chi La Co Dai (3 stylized grass & flower blades for UE5 Niagara Mesh Renderer)
    col_grass = make_collection("04_SM_WildGrass_Niagara")
    for idx, xoff in enumerate([3.5, 4.1, 4.7]):
        for b, ang in enumerate([-0.35, 0.0, 0.35]):
            add_part(f"GrassBlade_{idx}_{b}", 'cone', (xoff + b * 0.06, 0, 0.22),
                     (0.055, 0.025, 0.24 + idx * 0.05), mat_pal, b % 3, 4, col_grass, rot=(0.15, ang, b * 0.8))
        # Cute little wildflower blossom on top
        add_part(f"WildFlower_{idx}", 'sphere', (xoff + 0.06, 0, 0.48 + idx * 0.05),
                 (0.08, 0.08, 0.05), mat_pal, 4 + idx, 4, col_grass)


def main():
    clear_scene()
    mat_pal = make_palette_material("MI_Chibi_Palette", PALETTE_PATH, alpha=False)
    mat_face = make_palette_material("MI_Chibi_Face_4x4", FACES_PATH, alpha=True)
    build_chibi_base(mat_pal, mat_face)
    build_fp_arms(mat_pal)
    build_props_and_vfx_meshes(mat_pal)
    print("NHIEP HON EQ 300 - BLENDER STARTER KIT GENERATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
