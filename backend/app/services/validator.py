"""STL Engineering Validation Suite.

Parses and validates STL files for mesh integrity, watertightness, dimensions,
and printability, then generates markdown reports and json metrics.
"""

from __future__ import annotations

import contextlib
import json
import struct
from collections import defaultdict
from pathlib import Path

from loguru import logger

# ---------------------------------------------------------------------------
# Validation Result Structures
# ---------------------------------------------------------------------------

class ValidationResult:
    def __init__(self) -> None:
        self.file_exists = False
        self.readable = False
        self.non_empty = False
        self.correct_extension = False
        self.format_type = "Unknown"  # "ASCII", "Binary", "Unknown"
        self.num_triangles = 0
        self.num_vertices = 0
        self.num_unique_vertices = 0
        self.duplicate_vertices = 0
        self.bbox_min = (0.0, 0.0, 0.0)
        self.bbox_max = (0.0, 0.0, 0.0)
        self.dimensions = (0.0, 0.0, 0.0)
        self.detected_units = "mm"

        # Mesh Integrity
        self.open_edges = 0
        self.non_manifold_edges = 0
        self.is_watertight = True
        self.disconnected_bodies = 1
        self.invalid_normals = 0

        # Warnings & Scores
        self.warnings: list[str] = []
        self.quality_score = 100
        self.recommendations: list[str] = []

# ---------------------------------------------------------------------------
# Pure Python STL Parser & Analyzer
# ---------------------------------------------------------------------------

def validate_stl_file(
    stl_path: Path,
    step_expected: bool = False,
    step_exists: bool = False
) -> ValidationResult:
    res = ValidationResult()

    # 1. Basic File Checks
    if not stl_path.exists():
        res.warnings.append("Missing STL")
        res.quality_score = 0
        res.recommendations.append(
            "The STL output file was not found. Check the AI generation script logs."
        )
        return res

    res.file_exists = True
    res.correct_extension = stl_path.suffix.lower() == ".stl"

    file_size = stl_path.stat().st_size
    if file_size == 0:
        res.warnings.append("Missing STL")
        res.quality_score = 0
        res.recommendations.append("The STL output file is empty (0 bytes).")
        return res

    res.non_empty = True

    try:
        with stl_path.open("rb") as f:
            header = f.read(80)
            res.readable = True
    except Exception as e:
        res.warnings.append("Missing STL")
        res.quality_score = 0
        res.recommendations.append(f"The STL file exists but could not be read: {e}")
        return res

    # 2. Detect ASCII vs Binary
    is_ascii = False
    if len(header) >= 5 and header[:5].lower() == b"solid":
        # Check if file has "facet" in the first 2000 bytes to be sure it's not a binary file
        # whose header happens to start with "solid"
        try:
            with stl_path.open("r", encoding="utf-8", errors="ignore") as f_text:
                sample = f_text.read(2000)
                if "facet" in sample and "outer loop" in sample:
                    is_ascii = True
        except Exception as e:
            logger.debug(f"ASCII detection read error: {e}")

    triangles: list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]] = []  # noqa: E501

    try:
        if is_ascii:
            res.format_type = "ASCII"
            triangles, _ = _parse_ascii_stl(stl_path)
        else:
            res.format_type = "Binary"
            triangles, _ = _parse_binary_stl(stl_path, file_size)
    except Exception as e:
        logger.error(f"Error parsing STL: {e}")
        res.warnings.append("Non-manifold")
        res.quality_score = 10
        res.recommendations.append(
            f"Failed to parse STL file structure (corrupt binary/ASCII): {e}"
        )
        return res

    res.num_triangles = len(triangles)
    if res.num_triangles == 0:
        res.warnings.append("Too Small")
        res.quality_score = 20
        res.recommendations.append("The STL file contains zero triangular facets.")
        return res

    # 3. Geometric and Topological Analysis
    # To do edge and vertex connectivity checks, we index the vertices
    vertex_map: dict[tuple[float, float, float], int] = {}
    unique_vertices: list[tuple[float, float, float]] = []
    indexed_faces: list[tuple[int, int, int]] = []

    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")

    # 5 decimal tolerance to merge close vertices (weld doubles)
    tol = 5

    for tri in triangles:
        face_indices = []
        for vertex in tri:
            # Round for robust vertex matching
            key = (round(vertex[0], tol), round(vertex[1], tol), round(vertex[2], tol))

            # Update Bounding Box
            xmin, ymin, zmin = min(xmin, vertex[0]), min(ymin, vertex[1]), min(zmin, vertex[2])
            xmax, ymax, zmax = max(xmax, vertex[0]), max(ymax, vertex[1]), max(zmax, vertex[2])

            if key not in vertex_map:
                vertex_map[key] = len(unique_vertices)
                unique_vertices.append(vertex)
            face_indices.append(vertex_map[key])

        indexed_faces.append((face_indices[0], face_indices[1], face_indices[2]))

    res.num_vertices = res.num_triangles * 3
    res.num_unique_vertices = len(unique_vertices)
    res.duplicate_vertices = res.num_vertices - res.num_unique_vertices

    res.bbox_min = (xmin, ymin, zmin)
    res.bbox_max = (xmax, ymax, zmax)
    dx = xmax - xmin
    dy = ymax - ymin
    dz = zmax - zmin
    res.dimensions = (dx, dy, dz)

    # 4. Units & Scale checks
    max_dim = max(dx, dy, dz)
    if max_dim > 500.0:
        res.warnings.append("Too Large")
        res.detected_units = "mm (suspected scale mismatch)"
        res.recommendations.append(
            f"The model's bounding box size ({max_dim:.1f} mm) exceeds typical 3D print bed sizes. "
            "Verify that dimensions were not exported in meters or inches instead of millimeters."
        )
    elif max_dim < 1.0:
        res.warnings.append("Too Small")
        res.detected_units = "mm (suspected scale mismatch)"
        res.recommendations.append(
            f"The model size ({max_dim:.3f} mm) is extremely small. "
            "Ensure the exporter unit scaling is correct (did you export in meters but mean mm?)."
        )

    # 5. Mesh Integrity, Watertightness, Manifold checking
    # Map edges to faces. An edge is sorted tuple of vertex indices (v1, v2)
    edge_counts: dict[tuple[int, int], int] = defaultdict(int)
    directed_edges: set[tuple[int, int]] = set()

    # Connected component analysis setup
    adj: dict[int, set[int]] = defaultdict(set)

    for _f_idx, (v1, v2, v3) in enumerate(indexed_faces):
        # Edges
        e1 = tuple(sorted((v1, v2)))
        e2 = tuple(sorted((v2, v3)))
        e3 = tuple(sorted((v3, v1)))

        edge_counts[e1] += 1  # type: ignore[index]
        edge_counts[e2] += 1  # type: ignore[index]
        edge_counts[e3] += 1  # type: ignore[index]

        directed_edges.add((v1, v2))
        directed_edges.add((v2, v3))
        directed_edges.add((v3, v1))

        # Face adjacency graph (via shared vertices/edges)
        adj[v1].add(v2)
        adj[v1].add(v3)
        adj[v2].add(v1)
        adj[v2].add(v3)
        adj[v3].add(v1)
        adj[v3].add(v2)

    for _edge, count in edge_counts.items():
        if count == 1:
            res.open_edges += 1
        elif count > 2:
            res.non_manifold_edges += 1

    if res.open_edges > 0:
        res.is_watertight = False
        res.warnings.append("Holes")
        res.recommendations.append(
            f"Mesh has {res.open_edges} open boundary edges (holes). "
            "Ensure all geometry faces are closed and capped before STL export."
        )

    if res.non_manifold_edges > 0:
        res.warnings.append("Non-manifold")
        res.recommendations.append(
            f"Mesh contains {res.non_manifold_edges} non-manifold edges "
            "(edges shared by 3 or more faces). Check for internal faces or overlapping shells."
        )

    # 6. Connected Components (Bodies)
    visited = [False] * len(unique_vertices)
    bodies = 0
    for v in range(len(unique_vertices)):
        if not visited[v]:
            bodies += 1
            # BFS / DFS
            queue = [v]
            visited[v] = True
            while queue:
                curr = queue.pop(0)
                for neighbor in adj[curr]:
                    if not visited[neighbor]:
                        visited[neighbor] = True
                        queue.append(neighbor)

    res.disconnected_bodies = bodies
    if bodies > 1:
        res.warnings.append("Disconnected Bodies")
        res.recommendations.append(
            f"Detected {bodies} separate mesh bodies. "
            "Ensure all parts of the assembly are joined, or confirm multi-part print intent."
        )

    # 7. Thin wall checking (simplified heuristic via bounding box thickness)
    min_dim = min(dx, dy, dz)
    if min_dim < 0.8:
        res.warnings.append("Too Thin")
        res.recommendations.append(
            f"The minimum dimension ({min_dim:.2f} mm) is thinner than 0.8mm "
            "(typical 2-wall limits). Thicken thin parts to prevent print failure."
        )

    # 8. STEP Warning (for CadQuery)
    if step_expected and not step_exists:
        res.warnings.append("Missing STEP")
        res.recommendations.append(
            "The corresponding STEP file is missing. Ensure both STEP and STL are exported."
        )

    # 9. Compute Quality Score
    score = 100
    if not res.is_watertight:
        score -= 25
    if res.non_manifold_edges > 0:
        score -= 20
    if res.disconnected_bodies > 1:
        score -= 10
    if max_dim > 500.0 or max_dim < 1.0:
        score -= 15
    if min_dim < 0.8:
        score -= 10
    if step_expected and not step_exists:
        score -= 10

    res.quality_score = max(5, score)
    return res

# ---------------------------------------------------------------------------
# Internal Parsers
# ---------------------------------------------------------------------------

def _parse_ascii_stl(stl_path: Path) -> tuple[list[tuple], list[tuple]]:
    triangles = []
    normals = []

    current_tri = []
    current_normal = (0.0, 0.0, 0.0)

    with stl_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue

            if parts[0] == "facet" and len(parts) >= 5:
                with contextlib.suppress(ValueError):
                    current_normal = (float(parts[2]), float(parts[3]), float(parts[4]))
            elif parts[0] == "vertex" and len(parts) >= 4:
                with contextlib.suppress(ValueError):
                    current_tri.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == "endfacet":
                if len(current_tri) == 3:
                    triangles.append(tuple(current_tri))
                    normals.append(current_normal)
                current_tri = []

    return triangles, normals


def _parse_binary_stl(stl_path: Path, file_size: int) -> tuple[list[tuple], list[tuple]]:
    triangles = []
    normals = []

    with stl_path.open("rb") as f:
        f.seek(80)  # skip header
        num_triangles_bytes = f.read(4)
        if len(num_triangles_bytes) < 4:
            raise ValueError("Corrupted binary STL: missing triangle count.")

        num_triangles = struct.unpack("<I", num_triangles_bytes)[0]

        # Verify size matches expected size
        expected_size = 84 + num_triangles * 50
        if file_size < expected_size:
            # File is truncated, read as many as possible
            num_triangles = (file_size - 84) // 50

        for _ in range(num_triangles):
            data = f.read(50)
            if len(data) < 50:
                break

            floats = struct.unpack("<12f", data[:48])
            normal = (floats[0], floats[1], floats[2])
            v1 = (floats[3], floats[4], floats[5])
            v2 = (floats[6], floats[7], floats[8])
            v3 = (floats[9], floats[10], floats[11])

            triangles.append((v1, v2, v3))
            normals.append(normal)

    return triangles, normals

# ---------------------------------------------------------------------------
# Report & Metadata Generator
# ---------------------------------------------------------------------------

def run_validation_suite(job_dir: Path) -> dict:
    """Execute the full validation suite on a job's output directory.

    Generates:
      - artifacts/validation_report.md
      - artifacts/quality_score.json
      - artifacts/warnings.json
    """
    output_dir = job_dir / "output"
    artifacts_dir = job_dir / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Read job.json to check engine selection
    job_json_path = job_dir / "job.json"
    engine_mode = "auto"
    if job_json_path.exists():
        try:
            with job_json_path.open("r", encoding="utf-8") as jf:
                job_data = json.load(jf)
                engine_mode = job_data.get("engine_mode", "auto")
        except Exception as e:
            logger.debug(f"Could not read job.json: {e}")

    stl_path = output_dir / "model.stl"
    step_path = output_dir / "model.step"

    step_expected = engine_mode == "cadquery"
    step_exists = step_path.exists()

    # Run analysis
    res = validate_stl_file(stl_path, step_expected=step_expected, step_exists=step_exists)

    # Save quality_score.json
    q_score_path = artifacts_dir / "quality_score.json"
    with q_score_path.open("w", encoding="utf-8") as qf:
        json.dump({"quality_score": res.quality_score}, qf, indent=2)

    # Save warnings.json
    warnings_path = artifacts_dir / "warnings.json"
    with warnings_path.open("w", encoding="utf-8") as wf:
        json.dump({"warnings": res.warnings}, wf, indent=2)

    # Generate validation_report.md
    report_path = artifacts_dir / "validation_report.md"

    # Format Bounding Box and Dimensions
    dx, dy, dz = res.dimensions
    dim_str = f"{dx:.2f} x {dy:.2f} x {dz:.2f} mm" if res.file_exists else "N/A"

    # Status badges
    status_badge = "🟢 PASS" if res.quality_score >= 80 else "🟡 WARNING" if res.quality_score >= 50 else "🔴 FAIL"  # noqa: E501
    format_badge = "🟢 OK" if res.file_exists else "🔴 MISSING"
    triangle_badge = "🟢 OK" if res.num_triangles > 0 else "🔴 EMPTY"
    vertex_badge = "🟢 OK" if res.num_unique_vertices > 0 else "🔴 EMPTY"
    dim_badge = "🟢 OK" if (res.file_exists and 1.0 < dx < 300.0) else "🟡 OUT OF RANGE" if res.file_exists else "🔴 MISSING"  # noqa: E501
    watertight_badge = "🟢 YES" if res.is_watertight else "🔴 NO (Holes)"

    # Integrity row values
    file_status = "PASS" if res.file_exists else "FAIL"
    ext_status = "PASS" if res.correct_extension else "FAIL"
    open_status = "PASS" if res.open_edges == 0 else "FAIL"
    manifold_status = "PASS" if res.non_manifold_edges == 0 else "FAIL"
    bodies_status = "PASS" if res.disconnected_bodies == 1 else "WARNING"
    step_status = "PASS" if (not step_expected or step_exists) else "FAIL"

    report_content = f"""# Validation Report — Job Output Analysis

This report is generated by the local **STL Engineering Validation Suite** after 3D file production.

---

## 1. Summary

| Metric | Value | Status |
|---|---|---|
| **Quality Score** | **{res.quality_score}/100** | {status_badge} |
| **Mesh Format** | {res.format_type} | {format_badge} |
| **Triangles Count** | {res.num_triangles:,} | {triangle_badge} |
| **Unique Vertices** | {res.num_unique_vertices:,} | {vertex_badge} |
| **Dimensions** | {dim_str} | {dim_badge} |
| **Watertight** | {"Yes" if res.is_watertight else "No"} | {watertight_badge} |

---

## 2. Detailed Integrity Diagnostics

| Test Parameter | Result | Details / Edges |
|---|---|---|
| **File Exists** | {file_status} | Path: `output/model.stl` |
| **Extension Check** | {ext_status} | Must end in `.stl` |
| **Open Boundary Edges** | {open_status} | {res.open_edges} open edges found (holes) |
| **Non-manifold Edges** | {manifold_status} | {res.non_manifold_edges} non-manifold edges found |
| **Duplicate Vertices** | PASS | {res.duplicate_vertices} duplicate vertices merged |
| **Connected Bodies** | {bodies_status} | {res.disconnected_bodies} disconnected components |
| **STEP Counterpart** | {step_status} | STEP expected: {step_expected}, Exists: {step_exists} |

---

## 3. Warnings Identified

"""
    if res.warnings:
        for w in res.warnings:
            report_content += f"- **{w}**: An engineering violation occurred. Check recommendations.\n"  # noqa: E501
    else:
        report_content += "*No critical engineering warnings identified. Good quality!*\n"

    report_content += """
---

## 4. Engineering Recommendations

"""
    if res.recommendations:
        for rec in res.recommendations:
            report_content += f"- 💡 {rec}\n"
    else:
        report_content += "- 💡 No actions required. Ready for slicing and printing!\n"

    with report_path.open("w", encoding="utf-8") as rf:
        rf.write(report_content)

    logger.info(
        f"Generated validation report for job '{job_dir.name}' "
        f"(Score: {res.quality_score})."
    )

    return {
        "quality_score": res.quality_score,
        "warnings": res.warnings,
        "is_watertight": res.is_watertight,
        "open_edges": res.open_edges,
        "non_manifold_edges": res.non_manifold_edges,
        "dimensions": res.dimensions,
        "disconnected_bodies": res.disconnected_bodies,
    }
