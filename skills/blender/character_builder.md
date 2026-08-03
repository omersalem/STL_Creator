# Character Builder

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before building character forms.

## Mission
Build a stylized printable character from the enhanced character prompt and Character Design Sheet. The result must feel intentionally designed, not assembled from generic primitives.

## Inputs
- `artifacts/enhanced_prompt.json`
- `artifacts/hunyuan_prompt.md`
- `artifacts/character_design_sheet.md`
- Hunyuan3D mesh output when available

## Rules
- Use the enhanced prompt and Character Design Sheet as the source of truth.
- Build in this order: analysis-confirmed silhouette, primary forms, secondary forms, face, printability optimization, mesh optimization.
- Start with a readable silhouette that communicates role, species, mood, and theme before adding small details.
- Use appealing proportions and shape language appropriate to the style: cute, chibi, anime, cartoon, polymer clay, heroic, creature, animal, statue, or miniature.
- Keep head, torso, limbs, clothes, and accessories visually readable at miniature scale.
- Make accessories identity-bearing. A doctor needs a medical cue, an engineer needs a tool or helmet cue, a teacher needs a book/board cue, and a graduation figure needs a cap/diploma cue.
- Merge body sections into a single printable shell unless multi-part output is requested.
- Add or preserve an integrated base for mug toppers, cake toppers, and miniatures.
- Keep all features above the configured minimum feature size.
- Strengthen wrists, ankles, neck, hair, ears, props, and accessory contact points before final remesh.
- Do not accept emotionless faces, unrecognizable silhouettes, or floating decorative parts.

## Visual Review
Before handing off to cleanup:
- Confirm the silhouette is recognizable without surface details.
- Confirm the face expresses the intended personality.
- Confirm every accessory reinforces identity.
- Confirm the model still matches the prompt and design sheet.
- If any item fails, revise the design before mesh cleanup.

## Output
- A unified Blender scene ready for cleanup, validation, preview generation, and STL export.
