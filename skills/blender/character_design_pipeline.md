# Character Design Pipeline

> Shared art-direction rules for Blender skills that generate characters, creatures, animals, statues, busts, toys, and miniatures.

## Mission
Create professional, memorable, 3D-printable character models. Never jump directly from prompt to modeling. First think like a senior 3D character artist: analyze the character, design the visual identity, block a readable silhouette, then build printable forms from large to small.

## Non-Negotiable Rules
- Preserve printability over visual complexity.
- Never create disconnected parts, paper-thin geometry, impossible bridges, or fragile unsupported details.
- Prefer integrated geometry, stout connections, thickened accessories, rounded edges, and support-free poses.
- Avoid generic blob characters. Every major shape, accessory, face, and pose must reinforce the character identity.
- Work from large forms to small details: silhouette first, primary forms second, secondary details third.
- If the prompt is ambiguous, reject ambiguity internally by making the most reasonable design decision and recording it in the design sheet.

## Mandatory Stage 1: Character Analysis
Before modeling, extract or infer:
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

If prompt information is missing, infer the most printable and visually coherent solution. Do not ask the user unless the prompt is impossible to interpret.

## Mandatory Stage 2: Design Sheet Generation
Before modeling, generate an internal Character Design Sheet. Write it to `artifacts/character_design_sheet.md` when executing a job.

The Design Sheet must define:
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

The Design Sheet is the source of truth for character modeling decisions. Do not model until it exists.

## Mandatory Stage 3: Silhouette Design
Create a strong recognizable silhouette before adding detail.
- The silhouette alone should identify the character type or role.
- Use large readable forms: oversized hat, cape mass, backpack outline, hair shape, robe profile, animal ears, creature horns, or tool/accessory shape.
- Avoid generic sphere-on-cylinder bodies unless the prompt explicitly asks for an abstract form.
- Keep protrusions thick, short, supported, and tied back into the body or base.

## Mandatory Stage 4: Primary Forms
Build clean, appealing proportions first:
- Head
- Torso
- Legs
- Arms
- Feet
- Hands

Use simple primitives, bevels, metaballs, sculpted base meshes, or remeshed joined solids. Keep joints overlapped enough for later union/remesh.

## Mandatory Stage 5: Secondary Forms
Add identity details only after the primary read works:
- Cape
- Armor
- Leaves
- Hair
- Hat
- Crown
- Belts
- Backpack
- Weapons
- Accessories

Do not create floating accessories. Attach every detail to the body, clothing, base, or another thick support point.

## Mandatory Stage 6: Facial Design
Faces must be expressive and readable.
- Use large raised or engraved eyes.
- Add a proper mouth shape that communicates emotion.
- Add eyebrows when they strengthen expression.
- Add a nose only when it improves identity or style.
- Never ship an emotionless face unless the prompt explicitly asks for a mask, statue, or neutral icon.
- Keep all facial features above minimum printable feature size.

## Mandatory Stage 7: Printing Optimization
Automatically modify the design for FDM printing:
- Merge floating parts.
- Increase weak connections.
- Increase thin features.
- Avoid unsupported geometry.
- Strengthen wrists, ankles, horns, ears, tails, props, weapons, and accessories.
- Add an integrated base for miniatures, mug toppers, cake toppers, statues, and unstable characters.
- Round sharp edges and avoid fragile needle tips.

## Mandatory Stage 8: Mesh Optimization
Before export:
- Clean topology.
- Remove internal geometry.
- Remove duplicate meshes.
- Apply transforms.
- Check normals.
- Generate one watertight mesh unless the job explicitly requests multi-part output.
- Use boolean union, voxel remesh, mesh repair, and decimation where appropriate.

## Mandatory Stage 9: Visual Review
Before exporting, review internally:
- Does the character look unique?
- Can the silhouette be recognized?
- Are accessories clearly visible?
- Does the face express personality?
- Does it still match the prompt and Design Sheet?
- Would this look good on Printables or MakerWorld?

If any answer is no, improve the model before export. Do not export the first acceptable mesh if it is visually generic.

## Mandatory Stage 10: Export
Export and report:
- `output/model.stl`
- `output/model.obj` when the skill requires OBJ preview support
- Preview image where Blender rendering is available
- Validation report covering topology, printability, dimensions, and known tradeoffs

## Shape Language Guide
- Cute / chibi: round head, soft cheeks, stubby limbs, large eyes, compact pose.
- Hero / engineer / doctor / teacher: upright stable pose, clear tool or clothing identity, confident silhouette.
- Creature / monster: distinct head shape, horns/ears/tail/wings as large thick forms, claws rounded and printable.
- Animal: species-specific ears, snout, tail, posture, and body proportions; avoid generic quadruped cylinders.
- Statue / bust: strong pedestal integration, readable drapery or facial planes, simplified but intentional expression.
- Miniature: exaggerated silhouette, oversized accessories, thick weapons, readable pose at 28mm to 40mm scale.

## Printable Detail Thresholds
- Face details: use raised/engraved features large enough to survive slicing.
- Limbs and joints: thicken beyond realistic anatomy when needed.
- Weapons and props: model as stylized thick solids, not thin sheets.
- Hair and leaves: use chunky clumps, plates, or merged masses instead of thin strands.
- Capes and wings: connect back to body/base and thicken the trailing edge.
