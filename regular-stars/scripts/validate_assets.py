"""Fast consistency checks for the stored unit-ray candidates and summaries."""

from __future__ import annotations

import json
import math
import sys
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np

from search_equal_rays import shapely, swept_geometry


ROOT = Path(__file__).resolve().parent.parent


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check_candidate(n: int, directory: Path) -> tuple[dict, dict]:
    candidate = load(directory / "candidate_unit_rays.json")
    result = load(directory / "result.json")
    if int(candidate["n_arms"]) != n or int(result["n_arms"]) != n:
        raise ValueError(f"n mismatch in {directory}")
    if float(candidate["arm_length"]) != 1.0 or float(result["arm_length"]) != 1.0:
        raise ValueError(f"non-unit ray in {directory}")
    knots = candidate["sector_knots_re_im"]
    fractions = candidate["sector_orientation_fractions"]
    if len(fractions) != len(knots) + 1:
        raise ValueError(f"timing/centre length mismatch in {directory}")
    if fractions[0] != 0.0 or fractions[-1] != 1.0:
        raise ValueError(f"sector timing does not span [0,1] in {directory}")
    full_turn = result["full_turn_check"]
    total = (
        int(full_turn["centre_loops_per_full_turn"])
        * float(full_turn["orientation_advance_per_closed_centre_loop_radians"])
    )
    if abs(total - 2.0 * math.pi) > 1e-14:
        raise ValueError(f"full-turn lift mismatch in {directory}")
    return candidate, result


def load_player_data(filename="rotation-player-2026-09.html") -> dict:
    html = (ROOT / filename).read_text(encoding="utf-8")
    prefix = "const DATA = "
    start = html.index(prefix) + len(prefix)
    finish = html.index(";\nconst canvas", start)
    return json.loads(html[start:finish])


def player_outline(dataset: dict):
    polygons = [
        shapely.Polygon(item["outer"], item["holes"])
        for item in dataset["polygons"]
    ]
    return shapely.union_all(polygons)


def main() -> None:
    candidate3, result3 = check_candidate(3, ROOT / "n3")
    cross, result4 = check_candidate(4, ROOT / "n4-cross")
    candidate5, result5 = check_candidate(5, ROOT / "n5")
    candidate6, result6 = check_candidate(6, ROOT / "n6")

    if bool(candidate3["allows_backtracking"]) or not result3["orientation_timing"]["monotonic"]:
        raise ValueError("three-ray timing should be strictly increasing")
    if abs(float(result3["reported_numerical_area"]) - 1.767514234295329) > 1e-15:
        raise ValueError("three-ray reported area mismatch")
    if abs(float(cross["raw_checks"]["64"]) - float(result4["direct_union_areas"]["64"])) > 1e-12:
        raise ValueError("four-ray q=64 area mismatch")
    for candidate, result, label in ((candidate5, result5, "five"), (candidate6, result6, "six")):
        for q in ("2", "4", "8", "16", "32"):
            if abs(float(candidate["checks"][q]) - float(result["raw_swept_areas"][q])) > 1e-12:
                raise ValueError(f"{label}-ray q={q} area mismatch")

    verification = load(ROOT / "n4-cross" / "strict_verification.json")
    exact_area = Fraction(verification["exact_area_fraction"])
    mother_area = Fraction(verification["mother_certificate_area_fraction"])
    if exact_area != 4 * mother_area:
        raise ValueError("strict four-ray area was not scaled exactly by four")
    if not exact_area < Fraction(101, 50) or not verification["verified"]:
        raise ValueError("strict four-ray unit-ray target was not verified")

    # The old normalized candidates and certificate are retained unchanged.
    player_cross = load_player_data("legacy-rotation-player.html")["4"]
    outline = player_outline(player_cross)
    base = np.asarray([complex(*point) for point in cross["sector_knots_re_im"]])
    fractions = np.asarray(cross["sector_orientation_fractions"], dtype=float)
    sampled_sweep = swept_geometry(
        base,
        fractions,
        4,
        int(player_cross["outlineQ"]),
        arm_length=1.0,
    )
    if not outline.covers(sampled_sweep):
        raise ValueError("four-ray player outline does not contain its sampled sweep")
    centre = base[0]
    initial_left_arm = shapely.LineString(
        [(centre.real, centre.imag), (centre.real - 1.0, centre.imag)]
    )
    if not outline.covers(initial_left_arm):
        missing = initial_left_arm.difference(outline)
        raise ValueError(
            "four-ray player outline clips the initial left arm "
            f"by length {missing.length:.17g}"
        )

    # Check the September fold-aware player against its own source motion too.
    sys.path.insert(0, str(ROOT.parent / "multi-shape-envelope-search"))
    import geometry as current_geometry
    from build_player import inclusion_test
    latest = load_player_data()
    for key, dataset in latest.items():
        raw, z, f = current_geometry.load(ROOT.parent / dataset["candidate"])
        if not np.array_equal(dataset["base"], np.column_stack((z.real, z.imag))):
            raise ValueError(f"{key}: current player centre data differ from source")
        if not np.array_equal(dataset["fractions"], f):
            raise ValueError(f"{key}: current player angle data differ from source")
        check = inclusion_test(player_outline(dataset), raw, z, f)
        print(f"{key}: {check['tested']} {check['unit']}, uncovered = {check['uncovered']}")
    subprocess.run([sys.executable, str(ROOT / "research/check_rays.py")], check=True)
    print("historical certificates, archived player and new player assets are consistent")


if __name__ == "__main__":
    main()
