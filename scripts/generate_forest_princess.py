import bpy
import bmesh
import math
import os

def build_reference_head():
    """Creates a smooth stylized anime head matching the reference image."""
    bpy.ops.mesh.primitive_cube_add(size=20.0, location=(0, 0, 98.0))
    head_obj = bpy.context.active_object
    head_obj.name = "Head_Base"

    subsurf = head_obj.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.render_levels = 3
    subsurf.levels = 3
    bpy.ops.object.modifier_apply(modifier="Subsurf")

    # Shape head mesh into stylized anime proportion
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(head_obj.data)
    bm.verts.ensure_lookup_table()

    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        rel_z = (z - 98.0) / 10.0  # [-1 to 1]
        
        if rel_z < 0:
            factor = 1.0 + rel_z * 0.40
            v.co.x *= factor
            if rel_z < -0.3:
                v.co.y -= (abs(rel_z) - 0.3) * 1.8
                
        if y < -5.0 and abs(x) < 8.0 and abs(z - 98.0) < 6.0:
            v.co.y = max(v.co.y, -9.2)

    bmesh.update_edit_mesh(head_obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')

    smooth_mod = head_obj.modifiers.new(name="Smooth", type='SMOOTH')
    smooth_mod.factor = 0.7
    smooth_mod.iterations = 4
    bpy.ops.object.modifier_apply(modifier="Smooth")

    return head_obj


def create_forest_princess_from_reference():
    print("--- Modeling Forest Princess from Reference Image ---")
    
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.unit_settings.scale_length = 0.001

    output_dir = os.path.abspath("output")
    os.makedirs(output_dir, exist_ok=True)
    stl_path = os.path.join(output_dir, "forest_princess_120mm.stl")
    render_path = os.path.join(output_dir, "forest_princess_preview.png")

    parts = []

    # ---------------------------------------------------------
    # 1. COBBLESTONE PEDESTAL WITH PLANT SPROUTS
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=32.0, depth=5.0, location=(0, 0, 2.5)
    )
    base_obj = bpy.context.active_object
    base_obj.name = "Base_Pedestal"
    
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(base_obj.data)
    for e in bm.edges:
        if all(abs(v.co.z - 5.0) < 0.01 for v in e.verts):
            e.select = True
        else:
            e.select = False
    bmesh.update_edit_mesh(base_obj.data)
    bpy.ops.mesh.bevel(offset=1.8, segments=3)
    bpy.ops.object.mode_set(mode='OBJECT')
    parts.append(base_obj)

    # 6 Plant Sprouts on Base (from reference image)
    for i in range(6):
        angle = i * (2 * math.pi / 6) + 0.3
        sx = 25.0 * math.cos(angle)
        sy = 25.0 * math.sin(angle)
        
        # Stem
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=1.2, depth=10.0, location=(sx, sy, 8.0)
        )
        sprout_stem = bpy.context.active_object
        sprout_stem.rotation_euler = (0.2 * math.sin(angle), -0.2 * math.cos(angle), angle)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(sprout_stem)

        # Sprout Leaves
        for l_idx in range(3):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=3, radius=3.0, location=(sx + l_idx*1.5, sy, 11.0 + l_idx*2.5)
            )
            sprout_leaf = bpy.context.active_object
            sprout_leaf.scale = (1.2, 0.4, 1.8)
            sprout_leaf.rotation_euler = (0.3, 0.3 * l_idx, angle)
            bpy.ops.object.transform_apply(scale=True, rotation=True)
            parts.append(sprout_leaf)

    # ---------------------------------------------------------
    # 2. LEAF-TRIMMED BOOTS & LEGS
    # ---------------------------------------------------------
    for side in [-1, 1]:
        bx = side * 7.5
        # Sole
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, 0.5, 6.0))
        boot_sole = bpy.context.active_object
        boot_sole.scale = (7.5, 15.0, 3.5)
        bpy.ops.object.transform_apply(scale=True)
        parts.append(boot_sole)
        
        # Boot shaft
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=4.0, depth=14.0, location=(bx, -0.5, 13.0)
        )
        boot_shaft = bpy.context.active_object
        parts.append(boot_shaft)

        # Flared Boot Cuff with Leaf Trim (from reference image)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=4.8, minor_radius=1.5, location=(bx, -0.5, 19.0)
        )
        boot_cuff = bpy.context.active_object
        parts.append(boot_cuff)

        # Legs inside dress
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=4.2, depth=24.0, location=(bx, -0.5, 30.0)
        )
        leg = bpy.context.active_object
        parts.append(leg)

    # ---------------------------------------------------------
    # 3. LAYERED LEAF DRESS & FLARED SKIRT
    # ---------------------------------------------------------
    # Flared Inner Skirt Body (Solid core)
    bpy.ops.mesh.primitive_cone_add(
        vertices=48, radius1=28.0, radius2=10.5, depth=36.0, location=(0, 0, 36.0)
    )
    skirt_core = bpy.context.active_object
    parts.append(skirt_core)

    # Overlapping Leaf Panels with Leaf-Vein Detail
    num_leaf_panels = 10
    for i in range(num_leaf_panels):
        angle = i * (2 * math.pi / num_leaf_panels)
        px = 24.0 * math.cos(angle)
        py = 24.0 * math.sin(angle)
        
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=5.0, depth=30.0, location=(px, py, 32.0)
        )
        panel = bpy.context.active_object
        panel.scale = (0.7, 0.35, 1.25)
        panel.rotation_euler = (0.38 * math.sin(angle), -0.38 * math.cos(angle), angle)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(panel)

    # ---------------------------------------------------------
    # 4. CAPE / CLOAK & FLOWER BROOCH CLASP
    # ---------------------------------------------------------
    # Outer Cloak draped over shoulders and back (from reference image)
    bpy.ops.mesh.primitive_cone_add(
        vertices=48, radius1=22.0, radius2=9.5, depth=34.0, location=(0, 2.0, 62.0)
    )
    cloak = bpy.context.active_object
    cloak.scale = (1.2, 1.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(cloak)

    # Flower Brooch / Clasp at Front Collar (from reference image)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=3.5, location=(0, -8.5, 75.0))
    brooch = bpy.context.active_object
    brooch.scale = (1.2, 0.4, 1.2)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(brooch)

    # Waist Belt
    bpy.ops.mesh.primitive_torus_add(
        major_radius=10.5, minor_radius=1.5, location=(0, 0, 53.0)
    )
    belt = bpy.context.active_object
    parts.append(belt)

    # Fitted Bodice
    bpy.ops.mesh.primitive_cone_add(
        vertices=36, radius1=9.8, radius2=8.2, depth=26.0, location=(0, 0, 65.0)
    )
    torso = bpy.context.active_object
    parts.append(torso)

    # ---------------------------------------------------------
    # 5. ARMS & HEXAGONAL VINTAGE FLOWER LANTERN
    # ---------------------------------------------------------
    # Hexagonal Frame Lantern Body (6-sided vintage lantern from image)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=6, radius=7.5, depth=14.0, location=(0, -16.5, 60.0)
    )
    lantern_frame = bpy.context.active_object
    parts.append(lantern_frame)

    # Top Cap of Lantern
    bpy.ops.mesh.primitive_cone_add(
        vertices=6, radius1=8.5, radius2=2.0, depth=6.0, location=(0, -16.5, 69.5)
    )
    lantern_cap = bpy.context.active_object
    parts.append(lantern_cap)

    # Top Handle Ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=3.8, minor_radius=1.3, location=(0, -16.0, 73.5)
    )
    lantern_ring = bpy.context.active_object
    parts.append(lantern_ring)

    # Arms & Sleeves wrapped around lantern top
    for side in [-1, 1]:
        # Upper Arm
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=3.6, depth=16.0, location=(side * 9.8, -1.0, 71.0)
        )
        arm_up = bpy.context.active_object
        arm_up.rotation_euler = (0.4, side * -0.4, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(arm_up)

        # Sleeve Forearm
        bpy.ops.mesh.primitive_cone_add(
            vertices=24, radius1=3.4, radius2=4.5, depth=18.0, location=(side * 6.4, -9.0, 65.0)
        )
        forearm = bpy.context.active_object
        forearm.rotation_euler = (1.1, side * 0.5, side * -0.3)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(forearm)

        # Hand holding handle
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=20, ring_count=16, radius=3.0, location=(side * 2.2, -15.2, 73.0)
        )
        hand = bpy.context.active_object
        parts.append(hand)

    # ---------------------------------------------------------
    # 6. NECK, SMOOTH HEAD, HAIR & TWIN FLOWER CROWN
    # ---------------------------------------------------------
    # Neck
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=4.8, depth=10.0, location=(0, -0.5, 82.0)
    )
    neck = bpy.context.active_object
    parts.append(neck)

    # Head
    head = build_reference_head()
    parts.append(head)

    # Raised Eye Planes & Eyelashes
    for side in [-1, 1]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=2.6, depth=1.5, location=(side * 4.4, -9.0, 98.2)
        )
        eye_plate = bpy.context.active_object
        eye_plate.scale = (1.1, 0.3, 1.35)
        eye_plate.rotation_euler = (0.1, side * -0.15, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(eye_plate)

        # Eyebrows
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.6, depth=4.8, location=(side * 4.4, -8.8, 103.0)
        )
        eyebrow = bpy.context.active_object
        eyebrow.rotation_euler = (0.2, side * -0.2, 1.57)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(eyebrow)

    # Nose & Smile
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, radius=0.8, location=(0, -9.3, 96.0)
    )
    nose = bpy.context.active_object
    parts.append(nose)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.0, minor_radius=0.5, location=(0, -8.9, 93.5)
    )
    smile = bpy.context.active_object
    smile.rotation_euler = (0.35, 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(smile)

    # Flowing Hair Volume & Soft Front Bangs
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=36, ring_count=24, radius=11.8, location=(0, 0.8, 101.5)
    )
    hair_top = bpy.context.active_object
    parts.append(hair_top)

    for i in range(-3, 4):
        bx = i * 2.5
        bpy.ops.mesh.primitive_cone_add(
            vertices=24, radius1=2.6, radius2=0.5, depth=9.5, location=(bx, -8.3, 103.2 - abs(i)*0.4)
        )
        bang = bpy.context.active_object
        bang.rotation_euler = (0.4, i * -0.1, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(bang)

    # Long Cascading Wavy Hair Locks Down Back (from reference image)
    for side in [-1.8, -0.6, 0.6, 1.8]:
        hx = side * 5.8
        bpy.ops.mesh.primitive_cone_add(
            vertices=32, radius1=5.8, radius2=7.5, depth=48.0, location=(hx, 7.5, 75.0)
        )
        hair_strand = bpy.context.active_object
        hair_strand.rotation_euler = (-0.22, side * 0.12, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(hair_strand)

    # Twin Flower Clusters on Crown Headband (left and right sides from reference image)
    for flower_side in [-1, 1]:
        for f_idx in range(3):
            fx = flower_side * (8.5 + f_idx * 2.5)
            fy = -7.5 + f_idx * 1.5
            fz = 105.0 + f_idx * 1.0
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=3, radius=2.6, location=(fx, fy, fz)
            )
            head_flower = bpy.context.active_object
            parts.append(head_flower)

    # ---------------------------------------------------------
    # 7. VOXEL REMESH & SURFACE SMOOTHING
    # ---------------------------------------------------------
    print(f"Joining {len(parts)} reference sub-mesh parts...")
    
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    
    main_obj = bpy.context.active_object
    main_obj.name = "Forest_Princess_Merged"

    print("Executing Voxel Remesh (0.42mm)...")
    remesh_mod = main_obj.modifiers.new(name="VoxelRemesh", type='REMESH')
    remesh_mod.mode = 'VOXEL'
    remesh_mod.voxel_size = 0.42
    bpy.ops.object.modifier_apply(modifier="VoxelRemesh")
    bpy.ops.object.shade_smooth()

    print("Applying Smooth Modifier pass...")
    smooth_pass = main_obj.modifiers.new(name="SmoothPass", type='SMOOTH')
    smooth_pass.factor = 0.7
    smooth_pass.iterations = 4
    bpy.ops.object.modifier_apply(modifier="SmoothPass")

    decimate_mod = main_obj.modifiers.new(name="Decimate", type='DECIMATE')
    decimate_mod.ratio = 0.6
    bpy.ops.object.modifier_apply(modifier="Decimate")

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # ---------------------------------------------------------
    # 8. MESH VALIDATION & EXACT 120mm SCALING
    # ---------------------------------------------------------
    bm = bmesh.new()
    bm.from_mesh(main_obj.data)
    bm.edges.ensure_lookup_table()
    
    non_manifold_count = sum(1 for e in bm.edges if not e.is_manifold)
    total_verts = len(bm.verts)
    total_faces = len(bm.faces)
    
    z_coords = [v.co.z for v in bm.verts]
    min_z, max_z = min(z_coords), max(z_coords)
    total_height = max_z - min_z
    
    scale_factor = 120.0 / total_height
    main_obj.scale *= scale_factor
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    print("=== MESH METRICS ===")
    print(f"Total Vertices: {total_verts}")
    print(f"Total Triangles: {total_faces}")
    print(f"Non-Manifold Edges: {non_manifold_count}")
    print(f"Exact Height: 120.00 mm (Scaled by {scale_factor:.4f})")
    
    bm.free()

    # ---------------------------------------------------------
    # 9. EXPORT STL & STUDIO RENDER
    # ---------------------------------------------------------
    print(f"Exporting STL to {stl_path}...")
    bpy.ops.object.select_all(action='DESELECT')
    main_obj.select_set(True)
    
    bpy.ops.wm.stl_export(
        filepath=stl_path,
        export_selected_objects=True,
        global_scale=1.0
    )

    print("Rendering updated studio preview...")
    bpy.ops.object.light_add(type='SUN', radius=1.0, location=(40, -80, 110))
    sun = bpy.context.active_object
    sun.data.energy = 4.5

    bpy.ops.object.light_add(type='POINT', radius=15.0, location=(-50, -60, 90))
    fill_light = bpy.context.active_object
    fill_light.data.energy = 600.0

    bpy.ops.object.camera_add(location=(0, -185, 68), rotation=(math.radians(84), 0, 0))
    cam = bpy.context.active_object
    scene.camera = cam

    mat = bpy.data.materials.new(name="ForestPrincess_Clay")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.88, 0.82, 0.77, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.3
    main_obj.data.materials.append(mat)

    scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'BLENDER_EEVEE_NEXT') else 'BLENDER_EEVEE'
    scene.render.filepath = render_path
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1280
    
    bpy.ops.render.render(write_still=True)
    print("--- Reference Image Model Generation Complete! ---")

if __name__ == "__main__":
    create_forest_princess_from_reference()
