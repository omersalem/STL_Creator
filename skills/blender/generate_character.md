# generate_character.md — Blender Character Design Pipeline Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate professional 3D-printable humanoid characters using the Blender Python API (`bpy`). This skill must behave like a senior 3D character artist: analyze first, create a design sheet, build a memorable silhouette, then model printable forms from large to small.

Do not generate from `prompt.md` directly. Use the enhanced character artifacts and the Character Design Sheet as the modeling source of truth.

---

## Required Inputs
- `artifacts/enhanced_prompt.json`
- `artifacts/hunyuan_prompt.md`
- `artifacts/blender_cleanup_plan.md` when present
- Hunyuan3D mesh output when present

---

## Mandatory Workflow

### Stage 1: Character Analysis
Extract or infer:
- Character Type
- Age
- Personality
- Visual Theme
- Mood
- Art Style
- Target Audience
- Main Identity
- Accessories
- Important Features

Reject ambiguity internally by choosing the most reasonable printable interpretation and recording assumptions. If the prompt says "doctor graduation mug topper," infer a young adult celebratory doctor with cap, gown or coat cues, cheerful face, stable mug-top base, and medical identity accessories.

### Stage 2: Character Design Sheet
Before any modeling, write `artifacts/character_design_sheet.md`.

It must include:
- Character Name
- Species
- Body Proportions
- Head Size
- Eye Style
- Face Style
- Hair Style
- Clothing
- Accessories
- Pose
- Silhouette
- Primary Shapes
- Secondary Shapes
- Printing Constraints
- Target Height
- Estimated Difficulty
- Recommended Blender Workflow

Do not create mesh objects before this sheet exists.

### Stage 3: Silhouette Design
Block the silhouette first using large readable masses:
- Head and hair outline
- Clothing or robe outline
- Hat, graduation cap, helmet, crown, backpack, cape, or tool silhouette
- Base footprint and stance

The silhouette alone should reveal the character identity. Avoid generic sphere bodies and plain stick limbs.

### Stage 4: Primary Forms
Create clean printable proportions:
- Head
- Torso
- Legs
- Arms
- Feet
- Hands

Overlap intersections for later boolean union or voxel remesh. Use appealing stylized proportions rather than anatomical realism when scale demands it.

### Stage 5: Secondary Forms
Add role-defining details:
- Hair masses
- Clothing layers
- Cape or coat
- Belt, bag, tools, badge, book, stethoscope, helmet, diploma, or other accessories

Every accessory must reinforce identity and must be attached to the body, clothing, or base. No unsupported floating parts.

### Stage 6: Facial Design
Design an expressive face:
- Large readable eyes
- Clear mouth expression
- Eyebrows when appropriate
- Nose only when it improves identity
- Cheeks or simple facial planes for cute, cartoon, chibi, anime, and polymer clay styles

Never export an emotionless face unless the prompt explicitly asks for neutral statue styling.

### Stage 7: Printing Optimization
Modify the design for FDM printing:
- Merge floating parts.
- Thicken wrists, ankles, fingers, hair, glasses, ears, tools, weapons, and accessories.
- Keep arms and props close enough to torso, clothes, base, or supports.
- Add an integrated base for mug toppers, cake toppers, and miniatures.
- Round sharp corners and remove needle-like tips.
- Prefer support-free or support-light geometry.

### Stage 8: Mesh Optimization
Clean the model:
- Boolean union or voxel remesh all body and accessory sections into one printable shell unless multi-part output is requested.
- Remove internal geometry, duplicate meshes, loose vertices, and hidden intersections.
- Apply transforms.
- Check normals.
- Generate a watertight mesh.
- Decimate only after preserving silhouette and facial readability.

### Stage 9: Visual Review
Before export, answer internally:
- Does the character look unique?
- Can the silhouette be recognized?
- Are accessories clearly visible?
- Does the face express personality?
- Does it still match the prompt and Design Sheet?
- Would this look good on Printables or MakerWorld?

If any answer is no, improve the design before exporting. Do not stop at the first printable mesh if it looks generic.

### Stage 10: Export
Export:
- `output/model.stl`
- `output/model.obj`
- Preview image when rendering is available
- Validation report describing topology, printability, dimensions, and any support requirements

---

## Topology Rules
- Ensure characters have clean, manifold, closed watertight meshes.
- Avoid loose geometry, internal floating faces, or overlapping polygons inside the final shell.
- Use quads for clean subdivision where practical, then apply repair/remesh as needed for watertight print output.

---

## Mesh Rules
- Join head, limbs, torso, clothing, hair, and accessories into a unified printable shell using boolean union or voxel remesh.
- Smooth transition seams between shoulders, neck, hips, wrists, ankles, hair, and accessories.
- Preserve large silhouette forms during cleanup.

---

## Subdivision Rules
- Apply subdivision or smoothing only when it improves character appeal without erasing details.
- Limit subdivision level based on `job.json` quality:
  - `fast`: 1 level or none.
  - `balanced`: 2 levels.
  - `accuracy`: 3+ levels.

---

## Thickness Rules
- Ensure thin parts satisfy minimum printable wall thickness of 1.5mm - 2.0mm.
- Scale up limbs or use clothing, gloves, boots, armor, hair, cuffs, or sleeves to bulk up thin extremities.
- Accessories must be thick stylized solids, not thin realistic sheets.

---

## Printability Rules
- The figure must stand flat on its base, or use a solid integrated circular/hexagonal plate with 2.0mm - 4.0mm thickness.
- Hollow large characters only when safe, and add bottom vent holes of at least 2.5mm diameter.
- Prefer stable compact poses over fragile dramatic poses.

---

## Supports
- Avoid unsupported overhangs where possible by tucking arms, props, capes, and hair toward the body or base.
- Apply the 45-degree rule to identify areas that require support generation.
- If supports are unavoidable, keep supported features chunky enough to survive removal.

---

## Export Rules
- Always export `model.stl` and `model.obj` to `output/`.
- Apply all scale, translation, and rotation transforms before exporting.
- Generate a preview render when Blender rendering is available.

---

## Repair Rules
- **Issue**: Non-manifold joints when merging limbs, hair, clothing, or accessories.
  - **Resolution**: Use voxel remesh at an appropriate resolution, then smooth and decimate while preserving silhouette and facial readability.
- **Issue**: Accessories detach or slice as islands.
  - **Resolution**: Increase overlap, add hidden support bridges, and boolean-union the accessory into the character shell.
- **Issue**: Expressive face details vanish after remesh.
  - **Resolution**: Rebuild eyes, mouth, brows, and cheeks as larger raised/engraved features after primary remesh.

---

## Validation Rules
- Check vertex and face counts.
- Confirm the character stands completely inside the print volume.
- Confirm watertightness, no non-manifold edges, no loose parts, and minimum feature size.
- Confirm the visual review questions passed before export.

---

## Optimization Rules
- Apply decimation if poly count exceeds 150,000 vertices for balanced mode.
- Do not decimate away face expression, silhouette identity, or accessory readability.
