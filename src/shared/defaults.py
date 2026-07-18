"""Conservative shared defaults for pipeline plans."""

from __future__ import annotations

from src.shared.models import QualityLoop, ValidationPolicy


def default_quality_loop() -> QualityLoop:
    return QualityLoop(
        max_iterations=3,
        score_threshold=80,
        evaluation_categories=[
            "geometry",
            "topology",
            "printability",
            "visual_quality",
            "output_completeness",
        ],
    )


def default_validation_policy() -> ValidationPolicy:
    return ValidationPolicy(
        watertight_mesh=True,
        no_non_manifold=True,
        minimum_wall_thickness_mm=0.8,
        minimum_feature_size_mm=0.6,
        support_free_if_possible=True,
        round_sharp_edges=True,
        automatic_fillets=True,
        automatic_chamfers=True,
        repair_intersecting_meshes=True,
        repair_holes=True,
        merge_loose_parts=True,
    )
