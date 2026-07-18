"""Build Engineering Specifications from CAD intent."""

from __future__ import annotations

from src.agents.cad.intent import CadIntent
from src.shared.models import EngineeringSpec

FEATURES = {
    "phone_stand": ["rear_support", "front_lip", "fillets"],
    "box": ["outer_shell", "uniform_walls", "corner_fillets"],
    "organizer": ["base_tray", "compartments", "rounded_edges"],
    "keychain": ["reinforced_ring_hole", "raised_text", "rounded_edges"],
    "name_plate": ["base_plate", "raised_or_engraved_text", "chamfered_edges"],
    "coin": ["rim", "relief_face", "rounded_edge"],
    "medal": ["rim", "relief_face", "hanger_loop"],
    "frame": ["outer_frame", "inner_opening", "corner_fillets"],
    "holder": ["retaining_walls", "stable_base", "access_clearance"],
    "cookie_cutter": ["continuous_cutting_wall", "handle_rim", "bridged_islands"],
    "mug_base": ["stable_footprint", "contact_surface", "rounded_edges"],
    "display_stand": ["stable_base", "support_column", "display_surface"],
    "parametric_text": ["text_solid", "base_plate", "merged_letters"],
    "mechanical_part": ["solid_body", "fillets", "chamfers"],
}

RISKS = {
    "phone_stand": ["Check tipping stability."],
    "box": ["Check wall thickness and corner strength."],
    "organizer": ["Check compartment wall thickness."],
    "keychain": ["Check ring hole reinforcement and text readability."],
    "name_plate": ["Check text stroke width and extrusion depth."],
    "coin": ["Check relief depth and rim thickness."],
    "medal": ["Check hanger loop strength and relief clarity."],
    "frame": ["Check corner strength and opening dimensions."],
    "holder": ["Check object fit clearance and retained item access."],
    "cookie_cutter": ["Check continuous cutting wall and no isolated islands."],
    "mug_base": ["Check footprint stability and mug contact area."],
    "display_stand": ["Check base stability and display surface angle."],
    "parametric_text": ["Check merged letters and readable stroke width."],
    "mechanical_part": ["Check for zero-thickness features."],
}


def build_engineering_spec(intent: CadIntent) -> EngineeringSpec:
    dimensions = dict(intent.dimensions_mm)
    wall_thickness = _dimension(dimensions, "wall_thickness", 2.4)
    fillet = _dimension(dimensions, "fillet", 2.0)
    chamfer = _dimension(dimensions, "chamfer", 0.5)

    return EngineeringSpec(
        object_type=intent.object_type,
        object_subtype=intent.object_subtype,
        material=intent.material,
        printer_process=intent.printer_process,
        units="mm",
        dimensions_mm=dimensions,
        functional_requirements=_functional_requirements(intent),
        constraints=[
            "Generate from this Engineering Specification, not from the raw prompt.",
            "Design support-free when feasible.",
        ],
        manufacturing_notes=[
            "Use PLA/FDM-safe wall thickness.",
            "Round load-bearing edges.",
            "Avoid zero-thickness geometry.",
        ],
        cad_features=FEATURES.get(intent.object_subtype, FEATURES["mechanical_part"]),
        risk_flags=RISKS.get(intent.object_subtype, RISKS["mechanical_part"]),
        assumptions=intent.assumptions,
        wall_thickness_mm=wall_thickness,
        minimum_feature_size_mm=0.6,
        fillet_mm=fillet,
        chamfer_mm=chamfer,
        support_free=intent.support_free,
        export_formats=["STEP", "STL"],
        validation_threshold=80,
    )


def _functional_requirements(intent: CadIntent) -> list[str]:
    requirements = [
        f"Create a parametric {intent.object_type}.",
        "Export STEP and STL.",
    ]
    if intent.object_subtype == "phone_stand":
        requirements.extend(
            [
                "Hold a phone at a stable viewing angle.",
                "Include a front lip.",
                "Use a broad stable base.",
            ]
        )
    if intent.text_value:
        requirements.append(f"Include text value: {intent.text_value}.")
    return requirements


def _dimension(
    dimensions: dict[str, float | str],
    key: str,
    default: float,
) -> float:
    value = dimensions.get(key)
    return value if isinstance(value, float) else default
