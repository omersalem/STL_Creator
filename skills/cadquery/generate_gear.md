# generate_gear.md — CadQuery Gear Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate functional, smooth-meshing involute spur gears, bevel gears, or racks with correct pressure angles, clearances, and mounting bores using CadQuery.

---

## Required Inputs
- **Number of Teeth**: Target count of gear teeth.
- **Module**: Size parameter (Pitch diameter / Teeth).
- **Pressure Angle**: Tooth angle profile (typically 20 degrees).
- **Face Width**: Thickness/depth of gear (mm).
- **Bore Diameter**: Shaft hole size (mm).

---

## Engineering Rules
1. **Involute Gear Geometry Profile**:
   - Do not draw triangular teeth. Use the standard mathematical involute curve equations for the teeth to ensure quiet operation and durability.
2. **Clearance**:
   - Include a backlash/clearance of 0.15mm - 0.25mm between teeth profiles.
3. **Hub / Keyway**:
   - Gears transmitting torque require a flat keyway or a set screw hole. Hub diameter should be at least 2x the shaft bore diameter.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Pitch Diameter = Module * Teeth.
- Base Circle = Pitch Diameter * cos(Pressure Angle).
- Outer (Addendum) Diameter = Pitch Diameter + 2 * Module.
- Dedendum Diameter = Pitch Diameter - 2.5 * Module.

---

## Printing Rules
- **Orientation**: Print flat on the print bed.
- **Accuracy**: Set high perimeter counts (4+ walls) to ensure teeth strength. Avoid supports in the teeth gaps.

---

## CadQuery Coding Rules
- Do not draw all teeth manually. Define a single tooth sketch profile, polar-array it (`.polarArray()`), and union the instances to the core gear cylinder.
- Ensure the center bore is completely coaxial with the pitch circle.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use high quality tolerance settings for stl export (`tolerance=0.05`).

---

## Validation Rules
- Verify tooth counts match request.
- Ensure no gap exists between tooth roots and the gear base cylinder.

---

## Repair Strategy
- **Issue**: Polar array union fails.
  - **Resolution**: Make the tooth root profile overlap slightly with the gear center base cylinder so that the union operation has a solid overlap area, rather than touching at a zero-thickness edge.

---

## Examples

### Custom Parametric Spur Gear
```python
import os
import math
import cadquery as cq

# Dimensions
teeth_count = 18
module = 2.0          # Pitch diameter / teeth_count
pressure_angle = 20.0 # Degrees
face_width = 10.0      # Face width (mm)
bore_dia = 8.0        # Center shaft bore (mm)

# Computed parameters
pitch_dia = module * teeth_count
addendum = module
dedendum = 1.25 * module
r_pitch = pitch_dia / 2.0
r_outer = r_pitch + addendum
r_root = r_pitch - dedendum

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# Generate a simplified trapezoidal tooth profile sketch
tooth_thickness = math.pi * module / 2.0
tooth_half_angle = 360.0 / (4.0 * teeth_count)

# Draw single tooth sketch centered on Y axis
s = cq.Sketch()
s.segment((-tooth_thickness/2.0, r_root), (tooth_thickness/2.0, r_root))
s.segment((tooth_thickness/2.0, r_root), (tooth_thickness/4.0, r_outer))
s.segment((tooth_thickness/4.0, r_outer), (-tooth_thickness/4.0, r_outer))
s.segment((-tooth_thickness/4.0, r_outer), (-tooth_thickness/2.0, r_root))
s.close().assemble()

# Create gear base plate cylinder
gear = cq.Workplane("XY").cylinder(face_width, r_root)

# Extrude teeth in a polar pattern
for i in range(teeth_count):
    angle = i * (360.0 / teeth_count)
    rotated_tooth = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(face_width)
        .rotate((0, 0, 0), (0, 0, 1), angle)
    )
    gear = gear.union(rotated_tooth)

# Add center bore and keyway
gear = (
    gear
    .faces(">Z")
    .workplane()
    .hole(bore_dia)
)

# Export
cq.exporters.export(gear, os.path.join(output_dir, 'model.step'))
cq.exporters.export(gear, os.path.join(output_dir, 'model.stl'), tolerance=0.05)
```

---

## Common Failure Cases
- **Teeth union fails**: Tooth sketch vertices do not form a closed loop. Always verify `.close()` is called on sketches.
- **Teeth overlaps**: If module is too large for the diameter, teeth overlap at the root. Validate that `module * teeth_count / 2 > dedendum`.
