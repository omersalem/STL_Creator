from src.agents.cad.composer import (
    render_cadquery_prompt,
    render_engineering_spec_markdown,
)
from src.shared.models import EngineeringSpec


def _spec() -> EngineeringSpec:
    return EngineeringSpec(
        object_type="Phone Stand",
        object_subtype="phone_stand",
        material="PLA",
        printer_process="FDM",
        dimensions_mm={"height": 120.0, "viewing_angle_degrees": 65.0},
        constraints=["Design support-free when feasible."],
        manufacturing_notes=["Use PLA/FDM-safe wall thickness."],
        cad_features=["rear_support", "front_lip"],
        risk_flags=["Check tipping stability."],
        assumptions=["Viewing angle not specified; assume 65 degrees."],
        wall_thickness_mm=5.0,
        minimum_feature_size_mm=0.6,
        fillet_mm=2.0,
        chamfer_mm=0.5,
        support_free=True,
        export_formats=["STEP", "STL"],
        validation_threshold=80,
    )


def test_engineering_spec_markdown_contains_source_of_truth_fields() -> None:
    markdown = render_engineering_spec_markdown(_spec())

    assert "# Engineering Specification" in markdown
    assert "Do not generate CadQuery from `prompt.md` directly." in markdown
    assert "- Object subtype: phone_stand" in markdown
    assert "- height: 120.0" in markdown
    assert "- rear_support" in markdown
    assert "Viewing angle not specified" in markdown


def test_cadquery_prompt_uses_spec_as_source_of_truth() -> None:
    prompt = render_cadquery_prompt(
        _spec(),
        "cadquery/generate_phone_stand.md",
        ["cadquery/fillet_optimizer.md"],
        ["Include a stable back support and front retaining lip."],
    )

    assert "Read `artifacts/engineering_spec.json` first" in prompt
    assert "Do not generate CadQuery directly from `prompt.md`" in prompt
    assert "cadquery/generate_phone_stand.md" in prompt
    assert "height: 120.0" in prompt
    assert "Design support-free when feasible." in prompt
    assert "Use PLA/FDM-safe wall thickness." in prompt
    assert "Viewing angle not specified" in prompt
    assert "Check tipping stability." in prompt
    assert "Validation threshold: 80" in prompt
    assert "rear_support" in prompt
    assert "Export both STEP and STL" in prompt
