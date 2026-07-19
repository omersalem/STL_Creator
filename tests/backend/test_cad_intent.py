from src.agents.cad.intent import analyze_cad_intent


def test_classifies_supported_subtypes() -> None:
    examples = {
        "phone stand 120 mm height 65 degree viewing angle": "phone_stand",
        "storage box 80 mm wide": "box",
        "desk organizer with 4 compartments": "organizer",
        "name keychain for Omar": "keychain",
        "name plate that says Maya": "name_plate",
        "challenge coin with raised rim": "coin",
        "winner medal with embossed star": "medal",
        "photo frame 100 mm wide": "frame",
        "pencil holder": "holder",
        "heart cookie cutter": "cookie_cutter",
        "mug base topper": "mug_base",
        "display stand for a small figure": "display_stand",
        "parametric text saying hello": "parametric_text",
    }

    for prompt, expected in examples.items():
        intent = analyze_cad_intent(prompt)
        assert intent.object_subtype == expected


def test_specific_subtype_wins_over_generic_holder() -> None:
    intent = analyze_cad_intent("phone holder stand with a front lip")

    assert intent.object_subtype == "phone_stand"
    assert intent.confidence == "specific"


def test_generic_holder_and_fallback_confidence() -> None:
    holder = analyze_cad_intent("pencil holder")
    fallback = analyze_cad_intent("useful printable thing")

    assert holder.object_subtype == "holder"
    assert holder.confidence == "generic"
    assert fallback.object_subtype == "mechanical_part"
    assert fallback.confidence == "fallback"
    assert fallback.support_free is True
    assert fallback.assumptions


def test_extracts_dimensions_and_text_values() -> None:
    intent = analyze_cad_intent(
        "phone stand height 120 mm viewing angle 65",
        "5 mm wall thickness, 2 mm fillet, 0.5 mm chamfer, PLA FDM support free",
    )
    text_intent = analyze_cad_intent("name plate that says Maya")
    box_intent = analyze_cad_intent("box width 80 mm depth 40 mm height 30 mm")
    keychain_intent = analyze_cad_intent("keychain for Omar length 70 mm radius 3 mm")
    cutter_intent = analyze_cad_intent("cookie cutter wall thickness 1.2 mm")

    assert intent.dimensions_mm["height"] == 120.0
    assert intent.dimensions_mm["viewing_angle_degrees"] == 65.0
    assert intent.dimensions_mm["wall_thickness"] == 5.0
    assert intent.dimensions_mm["fillet"] == 2.0
    assert intent.dimensions_mm["chamfer"] == 0.5
    assert intent.support_free is True
    assert text_intent.text_value == "Maya"
    assert box_intent.dimensions_mm["width"] == 80.0
    assert box_intent.dimensions_mm["depth"] == 40.0
    assert box_intent.dimensions_mm["height"] == 30.0
    assert keychain_intent.text_value == "Omar"
    assert keychain_intent.dimensions_mm["length"] == 70.0
    assert keychain_intent.dimensions_mm["radius"] == 3.0
    assert cutter_intent.dimensions_mm["wall_thickness"] == 1.2
