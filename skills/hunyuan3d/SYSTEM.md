# Hunyuan3D Skill Pack — System Architecture & Guidelines

## Engine Role
Hunyuan3D is AI STL Studio's primary specialist for **artistic, organic, and complex high-detail 3D model generation**.

## Primary Capabilities
- Characters (humanoid, anime, stylized, chibi, realistic)
- Creatures & Animals (dragons, wildlife, pets, fantasy beasts)
- Statues, Busts, & Monuments
- Tabletop Miniatures & Figurines
- Text-to-3D generation
- Image-to-3D generation

## Orchestration Pipeline & Hand-off
1. **Prompt Analysis**: Classify organic intent, style, posture, and key features.
2. **Hunyuan3D Generation**: Produce raw high-resolution 3D mesh (OBJ / GLB).
3. **Automatic Blender Post-Processing**:
   - Mesh cleanup & hole repair
   - Manifold topology correction
   - Wall thickness verification (>= 0.8mm for FDM)
   - Decimation / Poly-count optimization if triangle count > 500k
   - Integrated base plate attachment for standing figures
4. **Final Export**: Export print-ready STL (plus optional OBJ/BLEND deliverables).

## Quality Target
- Visual Quality & Artistic Appeal
- Recognizable Silhouette
- Printability & Mesh Integrity
- Support-free or support-optimized printing orientation
