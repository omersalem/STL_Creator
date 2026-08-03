# Hunyuan3D Quality & Printability Rules

## Quality Targets
1. **Visual Quality**: High surface fidelity, clean silhouettes, artistic appeal.
2. **Mesh Integrity**: Watertight 2-manifold surfaces, zero open edges.
3. **Printability**: Minimum wall thickness >= 0.8mm, self-supporting angles where possible.
4. **Base Contact**: Integrated flat base plate for secure build-plate adhesion.

## Validation Triggers for Blender Repair
If Hunyuan3D output exhibits any of the following:
- Non-manifold edges or vertices
- Disconnected floating geometry components
- Thin walls (< 0.8mm)
- Open boundaries / hole breaches
- Excessive polygon count (> 500,000 triangles)

-> Automatically trigger **Blender Post-Processing Repair**.
