from src.shared.models import EngineeringSpec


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
