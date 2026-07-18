"""Unit tests for the STL Engineering Validation Suite."""

from __future__ import annotations

import struct
from pathlib import Path

from backend.app.services.validator import run_validation_suite, validate_stl_file

# ---------------------------------------------------------------------------
# Helpers to generate mock STL files
# ---------------------------------------------------------------------------

def write_mock_ascii_stl(path: Path) -> None:
    # A simple watertight tetrahedron centered at origin
    # Vertices: (1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)
    content = """solid tetrahedron
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex 1 -1 -1
      vertex -1 1 -1
    endloop
  endfacet
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex -1 1 -1
      vertex -1 -1 1
    endloop
  endfacet
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex -1 -1 1
      vertex 1 -1 -1
    endloop
  endfacet
  facet normal 0 0 0
    outer loop
      vertex 1 -1 -1
      vertex -1 -1 1
      vertex -1 1 -1
    endloop
  endfacet
endsolid tetrahedron
"""
    with path.open("w", encoding="utf-8") as f:
        f.write(content)


def write_mock_binary_stl(path: Path) -> None:
    # A simple watertight tetrahedron in binary format
    # Header: 80 bytes
    header = b"A" * 80
    num_triangles = 4

    # 4 facets * 50 bytes = 200 bytes
    # A facet has: normal (12 bytes), v1 (12 bytes), v2 (12 bytes), v3 (12 bytes),
    # attribute (2 bytes)
    facets = [
        # Facet 1
        (0.0, 0.0, 0.0,  1.0, 1.0, 1.0,  1.0, -1.0, -1.0,  -1.0, 1.0, -1.0),
        # Facet 2
        (0.0, 0.0, 0.0,  1.0, 1.0, 1.0,  -1.0, 1.0, -1.0,  -1.0, -1.0, 1.0),
        # Facet 3
        (0.0, 0.0, 0.0,  1.0, 1.0, 1.0,  -1.0, -1.0, 1.0,  1.0, -1.0, -1.0),
        # Facet 4
        (0.0, 0.0, 0.0,  1.0, -1.0, -1.0,  -1.0, -1.0, 1.0,  -1.0, 1.0, -1.0)
    ]

    with path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", num_triangles))
        for facet in facets:
            f.write(struct.pack("<12f", *facet))
            f.write(b"\x00\x00")  # 2 attribute bytes


def write_mock_open_edges_stl(path: Path) -> None:
    # A tetrahedron missing one face (leaves 3 open edges)
    content = """solid open_tetrahedron
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex 1 -1 -1
      vertex -1 1 -1
    endloop
  endfacet
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex -1 1 -1
      vertex -1 -1 1
    endloop
  endfacet
  facet normal 0 0 0
    outer loop
      vertex 1 1 1
      vertex -1 -1 1
      vertex 1 -1 -1
    endloop
  endfacet
endsolid open_tetrahedron
"""
    with path.open("w", encoding="utf-8") as f:
        f.write(content)

# ---------------------------------------------------------------------------
# Test Cases
# ---------------------------------------------------------------------------

def test_validate_ascii_stl_watertight(tmp_path: Path) -> None:
    file_path = tmp_path / "tetra.stl"
    write_mock_ascii_stl(file_path)

    res = validate_stl_file(file_path)

    assert res.file_exists is True
    assert res.correct_extension is True
    assert res.non_empty is True
    assert res.format_type == "ASCII"
    assert res.num_triangles == 4
    assert res.is_watertight is True
    assert res.open_edges == 0
    assert res.non_manifold_edges == 0
    assert res.disconnected_bodies == 1

    # Bounding Box should go from -1 to 1 along all axes
    assert res.bbox_min == (-1.0, -1.0, -1.0)
    assert res.bbox_max == (1.0, 1.0, 1.0)
    assert res.dimensions == (2.0, 2.0, 2.0)

    # Large score since it is watertight and valid
    assert res.quality_score >= 80


def test_validate_binary_stl_watertight(tmp_path: Path) -> None:
    file_path = tmp_path / "tetra_bin.stl"
    write_mock_binary_stl(file_path)

    res = validate_stl_file(file_path)

    assert res.file_exists is True
    assert res.correct_extension is True
    assert res.non_empty is True
    assert res.format_type == "Binary"
    assert res.num_triangles == 4
    assert res.is_watertight is True
    assert res.open_edges == 0
    assert res.disconnected_bodies == 1
    assert res.quality_score >= 80


def test_validate_open_edges(tmp_path: Path) -> None:
    file_path = tmp_path / "tetra_open.stl"
    write_mock_open_edges_stl(file_path)

    res = validate_stl_file(file_path)

    assert res.file_exists is True
    assert res.format_type == "ASCII"
    assert res.num_triangles == 3
    assert res.is_watertight is False
    assert res.open_edges == 3
    assert "Holes" in res.warnings
    assert res.quality_score < 80


def test_run_validation_suite(tmp_path: Path) -> None:
    # Set up mock job folders
    job_dir = tmp_path / "job_20260717_120000"
    output_dir = job_dir / "output"
    output_dir.mkdir(parents=True)

    stl_path = output_dir / "model.stl"
    write_mock_ascii_stl(stl_path)

    # Run the validation suite
    report = run_validation_suite(job_dir)

    assert report["quality_score"] >= 80
    assert report["is_watertight"] is True
    assert report["open_edges"] == 0

    # Assert generated files exist
    assert (job_dir / "artifacts" / "validation_report.md").exists()
    assert (job_dir / "artifacts" / "quality_score.json").exists()
    assert (job_dir / "artifacts" / "warnings.json").exists()
