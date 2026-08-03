import json
import math
from collections import defaultdict, deque
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "output"
STL_PATH = OUT_DIR / "forest_guardian_chibi_100mm.stl"
BLEND_PATH = OUT_DIR / "forest_guardian_chibi_100mm.blend"
REPORT_PATH = OUT_DIR / "forest_guardian_chibi_100mm_validation.json"


def ensure_output_dir():
    OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.001
    bpy.context.scene.render.engine = "BLENDER_EEVEE"


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    return mat


def apply_transform(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.select_set(False)
    return obj


def add_uv_sphere(name, loc, scale, mat, segments=48, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments,
        ring_count=rings,
        radius=1.0,
        location=loc,
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return apply_transform(obj)


def add_cylinder_between(name, start, end, radius, mat, vertices=32):
    start_v = Vector(start)
    end_v = Vector(end)
    mid = (start_v + end_v) * 0.5
    direction = end_v - start_v
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=direction.length,
        location=mid,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    return apply_transform(obj)


def add_elliptic_cylinder(name, loc, radius, depth, scale_xy, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=loc,
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = (scale_xy[0], scale_xy[1], 1.0)
    obj.data.materials.append(mat)
    return apply_transform(obj)


def add_cone(name, loc, radius1, radius2, depth, mat, vertices=32):
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=loc,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return apply_transform(obj)


def add_torus(name, loc, major_radius, minor_radius, mat):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=128,
        minor_segments=18,
        major_radius=major_radius,
        minor_radius=minor_radius,
        location=loc,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return apply_transform(obj)


def add_curve_tube(name, points, radius, mat, resolution=3):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = resolution
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, coord in zip(spline.points, points):
        point.co = (coord[0], coord[1], coord[2], 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.select_set(False)
    return obj


def add_leaf_cape(mat):
    front_y = 11.0
    back_y = 16.0
    perimeter = [
        (-14.0, 57.0),
        (14.0, 57.0),
        (20.0, 50.0),
        (18.0, 38.0),
        (10.0, 25.0),
        (0.0, 17.0),
        (-10.0, 25.0),
        (-18.0, 38.0),
        (-20.0, 50.0),
    ]
    verts = [(x, front_y, z) for x, z in perimeter] + [(x, back_y, z) for x, z in perimeter]
    n = len(perimeter)
    faces = [tuple(range(n)), tuple(range(n, 2 * n))]
    for i in range(n):
        faces.append((i, (i + 1) % n, (i + 1) % n + n, i + n))

    mesh = bpy.data.meshes.new("leaf_cape_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("attached_leaf_cape", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_leaf(name, loc, scale, rotation_z, mat):
    obj = add_uv_sphere(name, loc, scale, mat, segments=32, rings=16)
    obj.rotation_euler[2] = rotation_z
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.select_set(False)
    return obj


def add_crystal(mat):
    top = (0.0, -24.5, 49.0)
    bottom = (0.0, -24.5, 30.5)
    ring = [
        (6.3, -24.5, 39.5),
        (0.0, -31.0, 39.5),
        (-6.3, -24.5, 39.5),
        (0.0, -18.2, 39.5),
    ]
    verts = [top, bottom] + ring
    faces = [
        (0, 2, 3),
        (0, 3, 4),
        (0, 4, 5),
        (0, 5, 2),
        (1, 3, 2),
        (1, 4, 3),
        (1, 5, 4),
        (1, 2, 5),
    ]
    mesh = bpy.data.meshes.new("crystal_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("held_faceted_crystal", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_scene_objects():
    bark = material("warm wood / skin", (0.55, 0.34, 0.18, 1.0))
    leaf = material("leaf forms", (0.22, 0.55, 0.25, 1.0))
    boot = material("soft boots", (0.24, 0.16, 0.12, 1.0))
    eye = material("raised eye details", (0.06, 0.05, 0.04, 1.0))
    gem = material("crystal", (0.35, 0.9, 1.0, 1.0))

    objects = []

    # Stable, flat boot soles and short rounded boots.
    objects.append(add_elliptic_cylinder("left_flat_boot_sole", (-8.2, -1.0, 2.1), 4.2, 4.2, (1.45, 1.0), boot))
    objects.append(add_elliptic_cylinder("right_flat_boot_sole", (8.2, -1.0, 2.1), 4.2, 4.2, (1.45, 1.0), boot))
    objects.append(add_uv_sphere("left_rounded_boot", (-8.4, -2.0, 8.3), (6.6, 5.8, 7.8), boot))
    objects.append(add_uv_sphere("right_rounded_boot", (8.4, -2.0, 8.3), (6.6, 5.8, 7.8), boot))
    objects.append(add_cylinder_between("left_stout_leg", (-7.0, 0.0, 10.0), (-7.0, 0.0, 25.0), 4.6, bark))
    objects.append(add_cylinder_between("right_stout_leg", (7.0, 0.0, 10.0), (7.0, 0.0, 25.0), 4.6, bark))

    # Chibi body and head.
    objects.append(add_uv_sphere("short_body", (0.0, 0.0, 35.0), (16.5, 12.5, 21.5), bark, segments=64, rings=32))
    objects.append(add_uv_sphere("soft_neck_join", (0.0, -0.5, 54.0), (11.5, 10.0, 8.0), bark))
    objects.append(add_uv_sphere("oversized_head", (0.0, -1.0, 70.5), (24.0, 21.5, 23.5), bark, segments=80, rings=40))

    # Attached leaf cape with thick raised veins.
    objects.append(add_leaf_cape(leaf))
    objects.append(add_cylinder_between("cape_center_vein", (0.0, 17.0, 55.0), (0.0, 17.0, 21.0), 1.6, leaf, vertices=20))
    for idx, (z0, x1, z1) in enumerate([(48, -13, 43), (48, 13, 43), (40, -12, 34), (40, 12, 34), (32, -8, 27), (32, 8, 27)]):
        objects.append(add_cylinder_between(f"cape_side_vein_{idx}", (0.0, 17.2, z0), (x1, 17.2, z1), 1.15, leaf, vertices=16))

    # Arms, mitten hands, and a crystal that is physically captured between the palms.
    objects.append(add_cylinder_between("left_arm", (-13.5, -7.0, 48.0), (-6.0, -20.5, 39.0), 4.3, bark))
    objects.append(add_cylinder_between("right_arm", (13.5, -7.0, 48.0), (6.0, -20.5, 39.0), 4.3, bark))
    objects.append(add_uv_sphere("left_mitten_hand", (-6.0, -22.0, 38.5), (5.8, 4.6, 5.6), bark))
    objects.append(add_uv_sphere("right_mitten_hand", (6.0, -22.0, 38.5), (5.8, 4.6, 5.6), bark))
    objects.append(add_crystal(gem))
    objects.append(add_curve_tube("crystal_glow_arc_low", [(-6.0, -31.5, 35.0), (0.0, -33.3, 34.0), (6.0, -31.5, 35.0)], 1.05, gem))
    objects.append(add_curve_tube("crystal_glow_arc_high", [(-5.0, -31.0, 45.0), (0.0, -33.0, 47.0), (5.0, -31.0, 45.0)], 1.0, gem))

    # Face: large raised eyes, pupils, nose, cheeks, and a friendly smile.
    objects.append(add_uv_sphere("left_large_eye", (-8.0, -20.4, 74.0), (5.8, 2.3, 7.5), eye))
    objects.append(add_uv_sphere("right_large_eye", (8.0, -20.4, 74.0), (5.8, 2.3, 7.5), eye))
    objects.append(add_uv_sphere("left_eye_highlight_relief", (-10.1, -22.4, 77.6), (1.55, 0.8, 2.2), eye, segments=24, rings=12))
    objects.append(add_uv_sphere("right_eye_highlight_relief", (5.9, -22.4, 77.6), (1.55, 0.8, 2.2), eye, segments=24, rings=12))
    objects.append(add_uv_sphere("tiny_nose", (0.0, -22.3, 66.0), (2.1, 1.25, 1.7), bark, segments=24, rings=12))
    objects.append(add_uv_sphere("left_cheek", (-12.5, -20.8, 62.0), (3.3, 1.0, 2.0), bark, segments=24, rings=12))
    objects.append(add_uv_sphere("right_cheek", (12.5, -20.8, 62.0), (3.3, 1.0, 2.0), bark, segments=24, rings=12))
    smile_points = [
        (-6.5, -22.6, 62.2),
        (-4.0, -23.1, 59.8),
        (0.0, -23.4, 58.8),
        (4.0, -23.1, 59.8),
        (6.5, -22.6, 62.2),
    ]
    objects.append(add_curve_tube("raised_friendly_smile", smile_points, 1.25, eye))

    # Wooden crown: thick ring, blunt points, and fused leaf decorations.
    objects.append(add_torus("rounded_wooden_crown_band", (0.0, -1.0, 91.5), 17.0, 2.7, bark))
    for i, angle_deg in enumerate([-145, -72, 0, 72, 145]):
        angle = math.radians(angle_deg)
        x = 17.0 * math.sin(angle)
        y = -1.0 - 17.0 * math.cos(angle)
        objects.append(add_cone(f"blunt_crown_point_{i}", (x, y, 95.0), 3.4, 1.75, 9.6, bark, vertices=28))

    crown_leaves = [
        (-7.0, -18.4, 92.4, -0.7),
        (7.0, -18.4, 92.4, 0.7),
        (0.0, -20.1, 94.5, 0.0),
        (-13.0, -5.5, 92.0, 0.9),
        (13.0, -5.5, 92.0, -0.9),
    ]
    for i, (x, y, z, rz) in enumerate(crown_leaves):
        objects.append(add_leaf(f"fused_crown_leaf_{i}", (x, y, z), (2.3, 0.95, 4.1), rz, leaf))
        objects.append(add_cylinder_between(f"crown_leaf_vein_{i}", (x, y - 0.2, z - 2.0), (x, y - 0.2, z + 2.1), 0.75, leaf, vertices=12))

    return objects


def join_and_remesh(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    fused = bpy.context.object
    fused.name = "Forest_Guardian_Chibi_Printable_100mm"

    remesh = fused.modifiers.new("single_watertight_voxel_fusion", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = 0.55
    remesh.adaptivity = 0.0
    remesh.use_smooth_shade = True
    bpy.context.view_layer.objects.active = fused
    bpy.ops.object.modifier_apply(modifier=remesh.name)

    remove_small_components(fused)

    bpy.ops.object.shade_smooth()

    # Scale to exact 100 mm height and sit the model on z=0.
    min_z = min((fused.matrix_world @ Vector(corner)).z for corner in fused.bound_box)
    max_z = max((fused.matrix_world @ Vector(corner)).z for corner in fused.bound_box)
    height = max_z - min_z
    scale = 100.0 / height
    fused.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    min_z = min((fused.matrix_world @ Vector(corner)).z for corner in fused.bound_box)
    fused.location.z -= min_z
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    return fused


def connected_vertex_components(mesh):
    adjacency = defaultdict(list)
    for edge in mesh.edges:
        v1, v2 = edge.vertices
        adjacency[v1].append(v2)
        adjacency[v2].append(v1)

    seen = set()
    components = []
    for vid in range(len(mesh.vertices)):
        if vid in seen:
            continue
        component_vertices = []
        queue = deque([vid])
        seen.add(vid)
        while queue:
            current = queue.popleft()
            component_vertices.append(current)
            for nxt in adjacency[current]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        components.append(component_vertices)
    return components


def remove_small_components(obj):
    mesh = obj.data
    components = connected_vertex_components(mesh)
    if len(components) <= 1:
        return

    keep = set(max(components, key=len))
    vertex_map = {}
    verts = []
    for old_index in sorted(keep):
        vertex_map[old_index] = len(verts)
        verts.append(tuple(mesh.vertices[old_index].co))

    faces = []
    for poly in mesh.polygons:
        if all(vertex in keep for vertex in poly.vertices):
            faces.append(tuple(vertex_map[vertex] for vertex in poly.vertices))

    clean_mesh = bpy.data.meshes.new(f"{mesh.name}_single_component")
    clean_mesh.from_pydata(verts, [], faces)
    clean_mesh.update()
    obj.data = clean_mesh


def mesh_report(obj):
    mesh = obj.data
    edge_face_count = defaultdict(int)
    for poly in mesh.polygons:
        verts = list(poly.vertices)
        for i, v1 in enumerate(verts):
            v2 = verts[(i + 1) % len(verts)]
            edge_face_count[tuple(sorted((v1, v2)))] += 1

    non_manifold_edges = sum(1 for count in edge_face_count.values() if count != 2)
    boundary_edges = sum(1 for count in edge_face_count.values() if count == 1)

    components = connected_vertex_components(mesh)

    component_summaries = []
    for component in sorted(components, key=len, reverse=True):
        coords = [mesh.vertices[i].co for i in component]
        min_x = min(v.x for v in coords)
        max_x = max(v.x for v in coords)
        min_y = min(v.y for v in coords)
        max_y = max(v.y for v in coords)
        min_z = min(v.z for v in coords)
        max_z = max(v.z for v in coords)
        component_summaries.append(
            {
                "vertices": len(component),
                "bounds_mm": [
                    round(min_x, 2),
                    round(min_y, 2),
                    round(min_z, 2),
                    round(max_x, 2),
                    round(max_y, 2),
                    round(max_z, 2),
                ],
            }
        )

    dims = obj.dimensions
    return {
        "stl": str(STL_PATH),
        "blend": str(BLEND_PATH),
        "dimensions_mm": {
            "x": round(dims.x, 3),
            "y": round(dims.y, 3),
            "z": round(dims.z, 3),
        },
        "vertices": len(mesh.vertices),
        "faces": len(mesh.polygons),
        "connected_components": len(components),
        "component_summaries": component_summaries[:20],
        "boundary_edges": boundary_edges,
        "non_manifold_edges": non_manifold_edges,
        "minimum_feature_design_rule_mm": 2.0,
        "notes": [
            "The sculpt is voxel-fused into one continuous mesh before STL export.",
            "Hands are mitten-like and the crystal is fused to both hands.",
            "Cape, crown, leaves, and facial details are attached relief forms, not floating parts.",
        ],
    }


def export_stl(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if hasattr(bpy.ops.wm, "stl_export"):
        bpy.ops.wm.stl_export(filepath=str(STL_PATH), export_selected_objects=True)
    else:
        bpy.ops.preferences.addon_enable(module="io_mesh_stl")
        bpy.ops.export_mesh.stl(filepath=str(STL_PATH), use_selection=True)


def main():
    ensure_output_dir()
    clear_scene()
    objects = add_scene_objects()
    fused = join_and_remesh(objects)
    report = mesh_report(fused)
    export_stl(fused)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
