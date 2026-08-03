import bpy
import bmesh
import math
import os

def build_stylized_head():
    """Creates a smooth stylized anime head matching the reference image."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=24, radius=7.5, location=(0, -1.0, 83.0)
    )
    head_obj = bpy.context.active_object
    head_obj.name = "Head_Base"

    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(head_obj.data)
    bm.verts.ensure_lookup_table()

    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        rel_z = z / 7.5  # [-1.0 to 1.0] in local coordinates
        
        # Taper jaw / chin towards bottom
        if rel_z < 0:
            factor = 1.0 + rel_z * 0.40
            v.co.x *= factor
            if rel_z < -0.2:
                v.co.y -= (abs(rel_z) - 0.2) * 1.2
                
        # Flatten eye/face region slightly at front
        if y < -3.5 and abs(x) < 6.0 and abs(z) < 4.0:
            v.co.y = max(v.co.y, -6.8)

    bmesh.update_edit_mesh(head_obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')

    smooth_mod = head_obj.modifiers.new(name="Smooth", type='SMOOTH')
    smooth_mod.factor = 0.7
    smooth_mod.iterations = 3
    bpy.ops.object.modifier_apply(modifier="Smooth")

    return head_obj


def create_doctor_figurine_from_reference():
    print("--- Modeling Masterpiece Doctor Figurine from Reference Image ---")
    
    # Clear existing scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.unit_settings.scale_length = 0.001

    output_dir = os.path.abspath("output")
    os.makedirs(output_dir, exist_ok=True)
    stl_path = os.path.join(output_dir, "doctor_figurine_120mm.stl")
    render_path = os.path.join(output_dir, "doctor_figurine_preview.png")

    parts = []

    # ---------------------------------------------------------
    # 1. CIRCULAR COBBLESTONE DISPLAY PEDESTAL BASE
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=34.0, depth=3.0, location=(0, 0, 1.5)
    )
    base_bottom = bpy.context.active_object
    base_bottom.name = "Base_Tier1"
    parts.append(base_bottom)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=32.0, depth=4.0, location=(0, 0, 5.0)
    )
    base_top = bpy.context.active_object
    base_top.name = "Base_Tier2"
    
    bevel_mod = base_top.modifiers.new(name="Bevel", type='BEVEL')
    bevel_mod.width = 1.2
    bevel_mod.segments = 3
    bpy.ops.object.modifier_apply(modifier="Bevel")
    parts.append(base_top)

    # Cobblestone tile pattern overlay on top face of base
    for ring in range(3):
        r = 9.0 + ring * 8.0
        count = 6 + ring * 6
        for i in range(count):
            ang = i * (2 * math.pi / count) + ring * 0.25
            cx = r * math.cos(ang)
            cy = r * math.sin(ang)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, 7.1))
            cobble = bpy.context.active_object
            cobble.scale = (5.5, 4.0, 0.5)
            cobble.rotation_euler = (0, 0, ang)
            bpy.ops.object.transform_apply(scale=True, rotation=True)
            parts.append(cobble)

    # ---------------------------------------------------------
    # 2. POTTED PLANT ON LEFT SIDE OF BASE
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cone_add(
        vertices=32, radius1=6.0, radius2=8.0, depth=11.0, location=(-20.0, 3.0, 12.5)
    )
    pot = bpy.context.active_object
    parts.append(pot)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=8.0, minor_radius=1.0, location=(-20.0, 3.0, 18.0)
    )
    pot_rim = bpy.context.active_object
    parts.append(pot_rim)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=7.5, depth=2.0, location=(-20.0, 3.0, 17.5)
    )
    soil = bpy.context.active_object
    parts.append(soil)

    plant_center = (-20.0, 3.0, 18.5)
    for i in range(7):
        ang = i * (2 * math.pi / 7) + 0.3
        lx = plant_center[0] + 5.0 * math.cos(ang)
        ly = plant_center[1] + 5.0 * math.sin(ang)
        lz = plant_center[2] + 5.0 + (i % 3) * 2.2

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12, radius=0.75, depth=9.0, location=(lx, ly, lz - 2.5)
        )
        stem = bpy.context.active_object
        stem.rotation_euler = (0.2 * math.sin(ang), -0.2 * math.cos(ang), ang)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(stem)

        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=3, radius=2.6, location=(lx * 1.05, ly * 1.05, lz + 1.8)
        )
        leaf = bpy.context.active_object
        leaf.scale = (1.3, 0.35, 1.8)
        leaf.rotation_euler = (0.35 * math.cos(ang), 0.35 * math.sin(ang), ang)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(leaf)

    # ---------------------------------------------------------
    # 3. STACKED MEDICAL BOOKS & CADUCEUS EMBLEM ON RIGHT SIDE
    # ---------------------------------------------------------
    book_center = (20.0, 2.0, 7.0)
    for b_idx in range(3):
        bz = book_center[2] + b_idx * 4.4 + 2.2
        rot_z = (b_idx - 1) * 0.10
        
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(book_center[0], book_center[1], bz))
        book_pages = bpy.context.active_object
        book_pages.scale = (15.0, 12.0, 4.0)
        book_pages.rotation_euler = (0, 0, rot_z)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(book_pages)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(book_center[0] - 7.6, book_center[1], bz))
        spine = bpy.context.active_object
        spine.scale = (1.1, 12.4, 4.4)
        spine.rotation_euler = (0, 0, rot_z)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(spine)

    cad_base_z = book_center[2] + 3 * 4.4 + 1.6
    cad_x, cad_y = book_center[0], book_center[1]

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=0.9, depth=18.0, location=(cad_x, cad_y, cad_base_z + 9.0)
    )
    staff = bpy.context.active_object
    parts.append(staff)

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, radius=2.2, location=(cad_x, cad_y, cad_base_z + 18.0)
    )
    top_knob = bpy.context.active_object
    parts.append(top_knob)

    for wing_side in [-1, 1]:
        bpy.ops.mesh.primitive_cone_add(
            vertices=16, radius1=4.0, radius2=0.8, depth=9.0, location=(cad_x + wing_side * 4.8, cad_y, cad_base_z + 15.5)
        )
        wing = bpy.context.active_object
        wing.scale = (1.0, 0.3, 0.6)
        wing.rotation_euler = (0, wing_side * 1.1, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(wing)

    for turn in range(4):
        t_z = cad_base_z + 3.0 + turn * 3.2
        r_snake = 2.2
        for snake_i in range(8):
            ang = snake_i * (2 * math.pi / 8) + turn * 1.57
            sx = cad_x + r_snake * math.cos(ang)
            sy = cad_y + r_snake * math.sin(ang)
            sz = t_z + (snake_i / 8.0) * 3.2
            
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=12, ring_count=8, radius=0.95, location=(sx, sy, sz)
            )
            snake_segment = bpy.context.active_object
            parts.append(snake_segment)

    # ---------------------------------------------------------
    # 4. HIGH HEEL SHOES & LEGS
    # ---------------------------------------------------------
    for side in [-1, 1]:
        lx = side * 5.2
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, -0.5, 7.8))
        shoe_sole = bpy.context.active_object
        shoe_sole.scale = (4.8, 10.0, 2.0)
        shoe_sole.rotation_euler = (0.1, 0, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(shoe_sole)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12, radius=0.8, depth=4.5, location=(lx, 3.2, 9.0)
        )
        heel = bpy.context.active_object
        parts.append(heel)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=2.6, depth=18.0, location=(lx, 0.0, 17.5)
        )
        lower_leg = bpy.context.active_object
        lower_leg.rotation_euler = (-0.04, side * -0.03, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(lower_leg)

        bpy.ops.mesh.primitive_torus_add(
            major_radius=2.7, minor_radius=0.75, location=(lx, 0.0, 10.5)
        )
        trouser_cuff = bpy.context.active_object
        parts.append(trouser_cuff)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=3.2, depth=22.0, location=(lx * 0.9, 0.0, 36.5)
        )
        upper_leg = bpy.context.active_object
        upper_leg.rotation_euler = (0.02, side * 0.03, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(upper_leg)

    # ---------------------------------------------------------
    # 5. TORSO, BUTTON-DOWN SHIRT, BELT & LAB COAT
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=6.2, depth=13.0, location=(0, 0, 47.0)
    )
    hips = bpy.context.active_object
    parts.append(hips)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=6.0, minor_radius=0.95, location=(0, 0, 52.5)
    )
    belt = bpy.context.active_object
    parts.append(belt)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -6.0, 52.5))
    buckle = bpy.context.active_object
    buckle.scale = (2.6, 0.9, 1.6)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(buckle)

    bpy.ops.mesh.primitive_cone_add(
        vertices=32, radius1=6.0, radius2=5.2, depth=18.0, location=(0, 0, 61.5)
    )
    shirt = bpy.context.active_object
    parts.append(shirt)

    bpy.ops.mesh.primitive_cone_add(
        vertices=40, radius1=10.5, radius2=6.6, depth=34.0, location=(0, 0.3, 53.0)
    )
    coat_body = bpy.context.active_object
    coat_body.scale = (1.05, 1.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(coat_body)

    for lapel_side in [-1, 1]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lapel_side * 3.5, -5.6, 64.0))
        lapel = bpy.context.active_object
        lapel.scale = (2.5, 0.9, 13.0)
        lapel.rotation_euler = (0.15, lapel_side * -0.20, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(lapel)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=5.2, minor_radius=1.1, location=(0, -0.5, 72.5)
    )
    collar = bpy.context.active_object
    parts.append(collar)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(4.0, -5.8, 66.0))
    pocket = bpy.context.active_object
    pocket.scale = (3.0, 0.75, 3.5)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(pocket)

    for pen_i in range(2):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12, radius=0.45, depth=4.5, location=(3.2 + pen_i * 1.4, -6.2, 69.0)
        )
        pen = bpy.context.active_object
        parts.append(pen)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-6.6, -4.0, 49.0))
    side_pocket = bpy.context.active_object
    side_pocket.scale = (3.2, 2.8, 4.8)
    side_pocket.rotation_euler = (0, -0.16, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    parts.append(side_pocket)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 6.2, 54.0))
    back_belt = bpy.context.active_object
    back_belt.scale = (8.8, 0.9, 1.8)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(back_belt)

    # ---------------------------------------------------------
    # 6. ARMS, HANDS, CLIPBOARD & STETHOSCOPE
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=2.5, depth=12.0, location=(6.8, -0.8, 66.0)
    )
    r_arm_up = bpy.context.active_object
    r_arm_up.rotation_euler = (0.3, -0.32, 0.16)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(r_arm_up)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=2.3, depth=13.0, location=(4.5, -5.0, 60.0)
    )
    r_forearm = bpy.context.active_object
    r_forearm.rotation_euler = (1.15, -0.25, 0.16)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(r_forearm)

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, radius=2.0, location=(2.6, -8.2, 64.0)
    )
    r_hand = bpy.context.active_object
    parts.append(r_hand)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.8, -9.0, 62.0))
    clipboard = bpy.context.active_object
    clipboard.scale = (8.8, 0.95, 12.5)
    clipboard.rotation_euler = (0.2, 0.20, -0.08)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    parts.append(clipboard)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.8, -9.5, 68.0))
    clip_top = bpy.context.active_object
    clip_top.scale = (4.0, 1.2, 1.6)
    clip_top.rotation_euler = (0.2, 0.20, -0.08)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    parts.append(clip_top)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=2.5, depth=12.0, location=(-6.8, -0.6, 66.0)
    )
    l_arm_up = bpy.context.active_object
    l_arm_up.rotation_euler = (0.20, 0.28, -0.16)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(l_arm_up)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=2.3, depth=12.0, location=(-5.8, -3.5, 55.0)
    )
    l_forearm = bpy.context.active_object
    l_forearm.rotation_euler = (0.50, 0.16, -0.08)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(l_forearm)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=5.0, minor_radius=0.75, location=(0, -0.8, 71.5)
    )
    steth_loop = bpy.context.active_object
    steth_loop.scale = (1.0, 1.12, 0.52)
    bpy.ops.object.transform_apply(scale=True)
    parts.append(steth_loop)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=0.68, depth=13.0, location=(-1.6, -6.2, 64.0)
    )
    steth_tube = bpy.context.active_object
    steth_tube.rotation_euler = (0.16, -0.08, 0)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(steth_tube)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=1.6, depth=0.9, location=(-2.0, -6.8, 57.5)
    )
    steth_disc = bpy.context.active_object
    steth_disc.rotation_euler = (0.25, 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(steth_disc)

    # ---------------------------------------------------------
    # 7. NECK, SMOOTH HEAD & FACIAL FEATURES
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=3.2, depth=10.0, location=(0, -0.5, 76.0)
    )
    neck = bpy.context.active_object
    parts.append(neck)

    head = build_stylized_head()
    parts.append(head)

    for side in [-1, 1]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=2.0, depth=1.1, location=(side * 3.2, -7.4, 83.5)
        )
        eye_plate = bpy.context.active_object
        eye_plate.scale = (0.95, 0.22, 1.15)
        eye_plate.rotation_euler = (0.1, side * -0.14, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        parts.append(eye_plate)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.45, depth=3.5, location=(side * 3.2, -7.2, 87.5)
        )
        eyebrow = bpy.context.active_object
        eyebrow.rotation_euler = (0.18, side * -0.18, 1.57)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(eyebrow)

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, radius=0.6, location=(0, -7.7, 81.8)
    )
    nose = bpy.context.active_object
    parts.append(nose)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.35, minor_radius=0.35, location=(0, -7.3, 79.8)
    )
    smile = bpy.context.active_object
    smile.rotation_euler = (0.30, 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    parts.append(smile)

    # ---------------------------------------------------------
    # 8. ELEGANT WAVING HAIR LOCKS
    # ---------------------------------------------------------
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=24, radius=7.8, location=(0, 0.2, 84.0)
    )
    hair_top = bpy.context.active_object
    parts.append(hair_top)

    for i in range(-3, 4):
        bx = i * 1.8
        bpy.ops.mesh.primitive_cone_add(
            vertices=24, radius1=1.8, radius2=0.35, depth=7.0, location=(bx, -6.6, 85.0 - abs(i)*0.25)
        )
        bang = bpy.context.active_object
        bang.rotation_euler = (0.32, i * -0.09, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(bang)

    for side in [-1.8, -0.8, 0.0, 0.8, 1.8]:
        hx = side * 3.2
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=2.8, depth=26.0, location=(hx, 3.8, 72.0)
        )
        hair_strand = bpy.context.active_object
        hair_strand.rotation_euler = (-0.16, side * 0.08, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(hair_strand)

    for s_side in [-1, 1]:
        bpy.ops.mesh.primitive_cone_add(
            vertices=24, radius1=2.8, radius2=0.45, depth=18.0, location=(s_side * 6.5, -2.8, 73.0)
        )
        shoulder_hair = bpy.context.active_object
        shoulder_hair.rotation_euler = (0.28, s_side * -0.15, 0)
        bpy.ops.object.transform_apply(rotation=True)
        parts.append(shoulder_hair)

    # ---------------------------------------------------------
    # 9. VOXEL REMESH & SURFACE SMOOTHING
    # ---------------------------------------------------------
    print(f"Joining {len(parts)} sub-mesh parts for Doctor Figurine...")
    
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    
    main_obj = bpy.context.active_object
    main_obj.name = "Doctor_Figurine_Merged"

    print("Executing High-Precision Voxel Remesh (0.35mm)...")
    remesh_mod = main_obj.modifiers.new(name="VoxelRemesh", type='REMESH')
    remesh_mod.mode = 'VOXEL'
    remesh_mod.voxel_size = 0.35
    bpy.ops.object.modifier_apply(modifier="VoxelRemesh")
    bpy.ops.object.shade_smooth()

    print("Applying Smooth Modifier pass...")
    smooth_pass = main_obj.modifiers.new(name="SmoothPass", type='SMOOTH')
    smooth_pass.factor = 0.65
    smooth_pass.iterations = 3
    bpy.ops.object.modifier_apply(modifier="SmoothPass")

    decimate_mod = main_obj.modifiers.new(name="Decimate", type='DECIMATE')
    decimate_mod.ratio = 0.70
    bpy.ops.object.modifier_apply(modifier="Decimate")

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # ---------------------------------------------------------
    # 10. MESH VALIDATION & EXACT 120mm SCALING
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
    # 11. EXPORT STL & STUDIO RENDER
    # ---------------------------------------------------------
    print(f"Exporting STL to {stl_path}...")
    bpy.ops.object.select_all(action='DESELECT')
    main_obj.select_set(True)
    
    bpy.ops.wm.stl_export(
        filepath=stl_path,
        export_selected_objects=True,
        global_scale=1.0
    )

    alt_stl = os.path.join(output_dir, "test_output.stl")
    bpy.ops.wm.stl_export(
        filepath=alt_stl,
        export_selected_objects=True,
        global_scale=1.0
    )

    print("Rendering Studio Preview Image with Eye-Level Camera Framing...")
    
    # 3-Point Lighting Setup facing front
    bpy.ops.object.light_add(type='SUN', radius=1.0, location=(40, -120, 110))
    key_light = bpy.context.active_object
    key_light.data.energy = 5.5
    key_light.rotation_euler = (math.radians(55), math.radians(10), math.radians(-15))

    bpy.ops.object.light_add(type='POINT', radius=15.0, location=(-50, -90, 80))
    fill_light = bpy.context.active_object
    fill_light.data.energy = 700.0

    bpy.ops.object.light_add(type='POINT', radius=10.0, location=(0, 60, 110))
    rim_light = bpy.context.active_object
    rim_light.data.energy = 500.0

    # Camera at Y = -240, Z = 60 looking directly at Z = 55
    bpy.ops.object.camera_add(location=(0, -240, 60), rotation=(math.radians(90), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 65  # studio portrait lens
    scene.camera = cam

    mat = bpy.data.materials.new(name="Doctor_Clay")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.88, 0.84, 0.80, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.32
    main_obj.data.materials.append(mat)

    scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'BLENDER_EEVEE_NEXT') else 'BLENDER_EEVEE'
    scene.render.filepath = render_path
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1280
    
    bpy.ops.render.render(write_still=True)
    print("--- Doctor Figurine STL Generation Complete! ---")

if __name__ == "__main__":
    create_doctor_figurine_from_reference()
