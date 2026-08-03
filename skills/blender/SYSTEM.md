# Blender Skill Pack — Post-Processing, Repair & Optimization System

## Engine Role
Blender is AI STL Studio's **optimization, cleanup, repair, validation, preview rendering, and final export specialist**.

## Core Mission & Responsibilities
- **Cleanup**: Mesh cleanup, loose part removal, degenerate face removal, normal recalculation.
- **Optimization**: Smart decimation, remeshing, poly-count reduction, support optimization.
- **Repair**: Non-manifold geometry repair, hole filling, boolean union/fix, wall thickness correction.
- **Validation**: Watertight checks, printability inspection, thin wall detection.
- **Rendering**: Preview rendering (PNG thumbnails) of final models.
- **Export**: STL export (with optimal scale, orientation, units in mm).

## Hand-off & Pipeline Integration
Blender receives generated meshes from Hunyuan3D (or raw CAD exports) and performs post-processing before final STL output delivery.
