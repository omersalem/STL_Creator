from src.agents.character.intent import analyze_character_intent


def test_doctor_role_wins_over_graduation_modifier() -> None:
    intent = analyze_character_intent("Cute chibi doctor graduation mug topper")

    assert intent.role == "doctor"
    assert "graduation" in intent.role_modifiers
    assert "doctor" in intent.accessories
    assert "stethoscope" in intent.accessories


def test_character_intent_defaults_to_cute_cartoon_style() -> None:
    intent = analyze_character_intent("friendly miniature teacher")

    assert intent.role == "teacher"
    assert intent.styles == ["cute", "cartoon"]
    assert intent.use_case == "miniature"
    assert intent.pose == "stable standing pose on integrated round base"


def test_extracts_character_use_case_and_profiles() -> None:
    intent = analyze_character_intent("polymer clay anime engineer cake topper with glasses")

    assert intent.role == "engineer"
    assert intent.styles == ["polymer_clay", "anime"]
    assert intent.use_case == "cake_topper"
    assert "glasses" in intent.accessories
    assert intent.face_profile == "large friendly eyes and simplified expressive features"
    assert intent.hair_profile == "chunky merged printable hair masses"
    assert intent.clothing_profile == "simplified engineer outfit with merged tools"
