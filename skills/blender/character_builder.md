# Character Builder

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Mission
Build a stylized printable character from the enhanced character prompt.

## Inputs
- `artifacts/enhanced_prompt.json`
- `artifacts/hunyuan_prompt.md`
- Hunyuan3D mesh output when available

## Rules
- Use the enhanced prompt as the source of truth.
- Keep head, torso, limbs, clothes, and accessories visually readable at miniature scale.
- Merge body sections into a single printable shell unless multi-part output is requested.
- Add or preserve an integrated base for mug toppers, cake toppers, and miniatures.
- Keep all features above the configured minimum feature size.

## Output
- A unified Blender scene ready for cleanup, validation, and STL export.
