# generate_logo.md — CadQuery Logo / Badge Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate 3D printable brand badges, emblems, custom text keychains, and raised plaques from geometry sketches or text outlines using CadQuery.

---

## Required Inputs
- **Base silhouette**: Rectangular, oval, or custom border.
- **Graphic elements**: Text lines, font family, or vector paths (SVG).
- **Plate thickness**: Base backing plate height (typically 2.0mm - 4.0mm).
- **Emboss height**: Raised graphic details height (typically 1.0mm - 2.0mm).

---

## Engineering Rules
1. **Contrast and Readability**:
   - The raised graphic/text should protrude at least 1.0mm (5 printed layers at 0.2mm) to ensure visual clarity and facilitate multi-color printing.
2. **Text Kerning / Line Widths**:
   - Keep minimum font detail line widths above 1.2mm so the printer nozzle can resolve the shapes without gaps.
3. **Bevels & Fillets**:
   - Round the outer edges of badges to prevent sharp corners on clothing or gear.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Mounting options: Add keyrings (hole diameter: 4.0mm - 6.0mm) or adhesive tape recesses (0.5mm depth).

---

## Printing Rules
- **Orientation**: Print flat on the build plate with the back side down.
- **Multi-color Printing**: Set up a color change pause layer (`M600`) at the height where the backing plate ends and the logo/text details start.

---

## CadQuery Coding Rules
- Do not use overlapping sketches that cause self-intersections.
- To create clean text badges, overlap the text extrusions slightly into the base backing plate.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use high-precision tolerance settings for stl export (`tolerance=0.05`).

---

## Validation Rules
- Verify the logo text is legible.
- Confirm keyring hole clearances.

---

## Repair Strategy
- **Issue**: Extruded text font curves overlap and cause boolean errors.
  - **Resolution**: Use standard simple fonts like Arial or Sans-Serif. Simplify complex SVG paths in an external vector editor before import.

---

## Examples

### Text Keychain Badge with Keyring Hole
```python
import os
import cadquery as cq

# Dimensions
plate_width = 80.0
plate_height = 30.0
plate_thick = 3.0
emboss_height = 1.5
keyring_dia = 5.0
keyring_margin = 5.0

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Create rounded rectangular base plate
badge = (
    cq.Workplane("XY")
    .box(plate_width, plate_height, plate_thick, centered=(True, True, False))
    .edges("|Z")
    .fillet(4.0)
)

# 2. Add keyring mounting hole near the left edge
badge = (
    badge
    .faces(">Z")
    .workplane()
    .center(-plate_width/2.0 + keyring_margin + keyring_dia/2.0, 0)
    .hole(keyring_dia)
)

# 3. Add raised text logo centered on the right section
text_center_x = (keyring_margin + keyring_dia) / 2.0
logo_text = (
    cq.Workplane("XY")
    .workplane(offset=plate_thick - 0.2) # overlap for solid join
    .center(text_center_x, 0)
    .text("STUDIO", 10.0, emboss_height + 0.2, font="Arial", kind="bold")
)

# Union the text to the plate
badge = badge.union(logo_text)

# Export
cq.exporters.export(badge, os.path.join(output_dir, 'model.step'))
cq.exporters.export(badge, os.path.join(output_dir, 'model.stl'), tolerance=0.05)
```

---

## Common Failure Cases
- **Tiny fonts**: Font sizes below 6mm are impossible to read when printed with standard 0.4mm nozzles. Keep font sizes above 8mm.
- **Keychain hole tear-out**: Keyring holes placed too close to the edge. Maintain a minimum margin of 3.0mm from the hole edge to the badge border.
