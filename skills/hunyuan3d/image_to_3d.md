# Hunyuan3D Skill — Image-to-3D Generation

## Description
Converts input 2D image (concept art, character sheet, photo) into a 3D printable mesh using Hunyuan3D image-to-3D pipeline.

## Workflow
1. Inspect input image in `input/` folder (base64 image or file path).
2. Preprocess image for clean silhouette extraction.
3. Submit image to Hunyuan3D image-to-3D inference backend.
4. Pass output mesh to Blender for thickness verification and STL export.
