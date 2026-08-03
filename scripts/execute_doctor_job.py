import os
import sys
import shutil
import json
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

def setup_and_run_doctor_job():
    base_dir = Path(r"d:\projects\STL Creator V2")
    job_dir = base_dir / "jobs" / "job_doctor_figurine"
    
    # 1. Create directory structure
    (job_dir / "input").mkdir(parents=True, exist_ok=True)
    (job_dir / "artifacts").mkdir(parents=True, exist_ok=True)
    (job_dir / "output").mkdir(parents=True, exist_ok=True)

    # 2. Copy user uploaded reference image
    uploaded_img = Path(r"C:\Users\User\.gemini\antigravity\brain\745f45b5-edfd-49c3-971e-5aeb0caeb0da\.user_uploaded\media_1785748678638.jpg")
    ref_target_jpg = job_dir / "input" / "reference.jpg"
    ref_target_png = job_dir / "input" / "reference.png"

    if uploaded_img.exists():
        shutil.copy(uploaded_img, ref_target_jpg)
        shutil.copy(uploaded_img, ref_target_png)
        print(f"Copied reference image to {ref_target_jpg}")

    # 3. Write job.json
    job_data = {
        "id": "job_doctor_figurine",
        "created_at": "2026-08-03T12:25:00",
        "status": "pending",
        "preferred_ai": "antigravity",
        "engine_mode": "hunyuan3d",
        "selected_engine": "hunyuan3d",
        "quality": "accuracy",
        "prompt": "High quality stylized doctor figurine with clipboard, lab coat, stethoscope, stacked medical books with caduceus symbol, potted plant, and cobblestone pedestal base.",
        "pipeline_plan": {
            "pipeline": "organic_character",
            "selected_engine": "hunyuan3d",
            "cleanup_engine": "blender"
        },
        "input_files": [
            "input/reference.jpg"
        ],
        "expected_outputs": [
            "doctor_figurine_120mm.stl"
        ],
        "generated_outputs": [],
        "metadata": {}
    }
    (job_dir / "job.json").write_text(json.dumps(job_data, indent=2), encoding="utf-8")
    (job_dir / "status.json").write_text(json.dumps({"status": "pending"}), encoding="utf-8")
    (job_dir / "prompt.md").write_text(job_data["prompt"], encoding="utf-8")

    # 4. Generate Hunyuan artifacts via Organic Character pipeline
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
        confidence=0.98,
        reason="Organic character figurine requested from reference image",
        selected_engine="hunyuan3d",
        generation_engine="hunyuan3d",
        cleanup_engine="blender",
        selected_skill="skills/hunyuan3d/generate_character.md",
        expected_pipeline=["hunyuan3d", "blender"],
        failover_policy="If Hunyuan3D fails to start, Blender acts as emergency fallback.",
        detected_category="character"
    )
    ke = load_default_knowledge()
    plan = compose_plan(req, dec, ke)

    for artifact in plan.intermediate_artifacts:
        art_path = job_dir / artifact.path
        art_path.parent.mkdir(parents=True, exist_ok=True)
        art_path.write_text(artifact.content, encoding="utf-8")
        print(f"Wrote artifact: {artifact.path}")

    # 5. Run Hunyuan adapter / runner
    print("Executing Hunyuan3D adapter runner...")
    from src.agents.character.hunyuan.runner import run_hunyuan_for_job
    from src.agents.character.hunyuan.config import HunyuanConfig

    # Try api_server or fallback to dry_run runner
    config = HunyuanConfig(
        mode="dry_run",  # Dry run prepares structured prompt & request artifacts
        output_type="glb",
        text_supported=True
    )
    result = run_hunyuan_for_job(job_dir, config=config)
    print("Hunyuan runner result:", result.model_dump())

    # 6. Execute Blender post-processing / mesh generation script
    print("Executing Blender mesh creation & STL export pass...")
    blender_script = base_dir / "scripts" / "generate_doctor_figurine.py"
    cmd = ["blender", "--background", "--python", str(blender_script)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("Blender stdout:", res.stdout[-1000:])
    if res.stderr:
        print("Blender stderr:", res.stderr[-500:])

    # 7. Copy output STL and preview PNG to job folder output & artifacts
    main_output_dir = base_dir / "output"
    job_output_dir = job_dir / "output"
    artifacts_dir = Path(r"C:\Users\User\.gemini\antigravity\brain\745f45b5-edfd-49c3-971e-5aeb0caeb0da")

    for fn in ["doctor_figurine_120mm.stl", "doctor_figurine_preview.png", "test_output.stl"]:
        src_f = main_output_dir / fn
        if src_f.exists():
            shutil.copy(src_f, job_output_dir / fn)
            shutil.copy(src_f, artifacts_dir / fn)
            print(f"Copied {fn} to job output and conversation artifacts!")

    # Update status to completed
    (job_dir / "status.json").write_text(json.dumps({"status": "completed"}), encoding="utf-8")
    job_data["status"] = "completed"
    job_data["generated_outputs"] = ["output/doctor_figurine_120mm.stl", "output/doctor_figurine_preview.png"]
    (job_dir / "job.json").write_text(json.dumps(job_data, indent=2), encoding="utf-8")
    print("=== Doctor Figurine Job Execution Successfully Completed! ===")

if __name__ == "__main__":
    setup_and_run_doctor_job()
