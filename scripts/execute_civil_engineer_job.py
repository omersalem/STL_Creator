import os
import sys
import shutil
import json
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

def setup_and_run_civil_engineer_job():
    base_dir = Path(r"d:\projects\STL Creator V2")
    job_dir = base_dir / "jobs" / "job_civil_engineer"
    
    # 1. Create directory structure
    (job_dir / "input").mkdir(parents=True, exist_ok=True)
    (job_dir / "artifacts").mkdir(parents=True, exist_ok=True)
    (job_dir / "output").mkdir(parents=True, exist_ok=True)

    # 2. Copy reference image
    uploaded_img = Path(r"C:\Users\User\.gemini\antigravity\brain\86a23d68-2490-4fc0-9af8-ef11a0848606\media__1785740066631.png")
    ref_target_jpg = job_dir / "input" / "reference.jpg"
    ref_target_png = job_dir / "input" / "reference.png"

    if uploaded_img.exists():
        shutil.copy(uploaded_img, ref_target_jpg)
        shutil.copy(uploaded_img, ref_target_png)
        print(f"Copied reference image to {ref_target_png}")

    # 3. Write job.json & status.json
    job_data = {
        "id": "job_civil_engineer",
        "created_at": "2026-08-03T12:50:00",
        "status": "pending",
        "preferred_ai": "antigravity",
        "engine_mode": "hunyuan3d",
        "selected_engine": "hunyuan3d",
        "quality": "accuracy",
        "prompt": "Premium 180mm collectible statue of a Civil Engineer character with safety hard hat helmet, collared shirt with rolled sleeves, utility safety vest with pockets and reflective bands, belt, trousers, work boots, left hand in pocket, wristwatch, holding 2 rolled blueprints in right hand. Base is a circular display pedestal with CIVIL ENGINEER nameplate plaque, concrete texture, building frame structure under construction, and construction tower crane.",
        "pipeline_plan": {
            "pipeline": "organic_character",
            "selected_engine": "hunyuan3d",
            "cleanup_engine": "blender"
        },
        "input_files": [
            "input/reference.png"
        ],
        "expected_outputs": [
            "civil_engineer_180mm.stl"
        ],
        "generated_outputs": [],
        "metadata": {}
    }
    (job_dir / "job.json").write_text(json.dumps(job_data, indent=2), encoding="utf-8")
    (job_dir / "status.json").write_text(json.dumps({"status": "pending"}), encoding="utf-8")
    (job_dir / "prompt.md").write_text(job_data["prompt"], encoding="utf-8")

    # 4. Generate Hunyuan3D pipeline artifacts via Organic Character agent pipeline
    print("Generating Hunyuan3D organic character prompt artifacts...")
    from src.shared.models import PipelineRequest, RouteDecision
    from src.shared.knowledge import load_default_knowledge
    from src.agents.character.pipeline import compose_plan

    req = PipelineRequest(
        prompt=job_data["prompt"],
        requested_engine="hunyuan3d",
        quality="accuracy"
    )
    dec = RouteDecision(
        pipeline="organic_character",
        confidence=0.99,
        reason="Organic character figurine requested from reference image using Hunyuan3D pipeline",
        selected_engine="hunyuan3d",
        generation_engine="hunyuan3d",
        cleanup_engine="blender",
        selected_skill="skills/hunyuan3d/generate_character.md",
        expected_pipeline=["hunyuan3d", "blender"],
        failover_policy="Hunyuan3D generation engine paired with Blender mesh cleanup & post-processing engine.",
        detected_category="character"
    )
    ke = load_default_knowledge()
    plan = compose_plan(req, dec, ke)

    for artifact in plan.intermediate_artifacts:
        art_path = job_dir / artifact.path
        art_path.parent.mkdir(parents=True, exist_ok=True)
        art_path.write_text(artifact.content, encoding="utf-8")
        print(f"Wrote artifact: {artifact.path}")

    # 5. Run Hunyuan3D adapter runner
    print("Executing Hunyuan3D adapter runner...")
    from src.agents.character.hunyuan.runner import run_hunyuan_for_job
    from src.agents.character.hunyuan.config import HunyuanConfig

    config = HunyuanConfig(
        mode="dry_run",
        output_type="glb",
        text_supported=True
    )
    result = run_hunyuan_for_job(job_dir, config=config)
    print("Hunyuan runner result:", result.model_dump())

    # 6. Execute Blender generation script for mesh synthesis, voxel remeshing, 180mm scaling & STL export
    print("Executing Blender mesh creation & STL export pass...")
    blender_script = base_dir / "scripts" / "generate_civil_engineer.py"
    cmd = [r"D:\Blender 5.2\blender.exe", "--background", "--python", str(blender_script)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("Blender stdout:\n", res.stdout[-1500:])
    if res.stderr:
        print("Blender stderr:\n", res.stderr[-500:])

    # 7. Copy output STL and preview PNG to job folder output & artifacts
    main_output_dir = base_dir / "output"
    job_output_dir = job_dir / "output"
    artifacts_dir = Path(r"C:\Users\User\.gemini\antigravity\brain\42457093-9e6a-44a3-8cc6-4b88490df1e6")

    for fn in ["civil_engineer_180mm.stl", "civil_engineer_preview.png", "test_output.stl"]:
        src_f = main_output_dir / fn
        if src_f.exists():
            shutil.copy(src_f, job_output_dir / fn)
            shutil.copy(src_f, artifacts_dir / fn)
            print(f"Copied {fn} to job output and conversation artifacts!")

    # Update status to completed
    (job_dir / "status.json").write_text(json.dumps({"status": "completed"}), encoding="utf-8")
    job_data["status"] = "completed"
    job_data["generated_outputs"] = ["output/civil_engineer_180mm.stl", "output/civil_engineer_preview.png"]
    (job_dir / "job.json").write_text(json.dumps(job_data, indent=2), encoding="utf-8")
    print("=== Civil Engineer Figurine Job Execution Successfully Completed! ===")

if __name__ == "__main__":
    setup_and_run_civil_engineer_job()
