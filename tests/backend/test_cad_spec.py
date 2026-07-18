from src.shared.models import EngineeringSpec

from src.agents.cad.intent import analyze_cad_intent
from src.agents.cad.spec import build_engineering_spec


def test_engineering_spec_supports_cad_mvp_fields() -> None:
    spec = EngineeringSpec(
        object_type="Phone Stand",
        object_subtype="phone_stand",
        units="mm",
        dimensions_mm={"height": 120.0, "viewing_angle_degrees": 65.0},
        constraints=["Generate from this Engineering Specification, not the raw prompt."],
        manufacturing_notes=["Use PLA/FDM-safe wall thickness."],
        cad_features=["rear_support", "front_lip", "fillets"],
        risk_flags=["Check tipping stability."],
        assumptions=[],
    )

    payload = spec.model_dump()

    assert payload["object_subtype"] == "phone_stand"
    assert payload["units"] == "mm"
    assert payload["cad_features"] == ["rear_support", "front_lip", "fillets"]
    assert payload["risk_flags"] == ["Check tipping stability."]


def test_builds_phone_stand_spec_with_features_and_risks() -> None:
    intent = analyze_cad_intent(
        "phone stand height 120 mm viewing angle 65",
        "5 mm thickness, 2 mm fillet, support free",
    )

    spec = build_engineering_spec(intent)

    assert spec.object_type == "Phone Stand"
    assert spec.object_subtype == "phone_stand"
    assert "rear_support" in spec.cad_features
    assert "front_lip" in spec.cad_features
    assert "Check tipping stability." in spec.risk_flags
    assert spec.wall_thickness_mm == 5.0
    assert spec.fillet_mm == 2.0


def test_records_assumptions_when_dimensions_are_missing() -> None:
    intent = analyze_cad_intent("phone stand")

    spec = build_engineering_spec(intent)

    assert spec.assumptions
    assert any("Viewing angle" in assumption for assumption in spec.assumptions)
