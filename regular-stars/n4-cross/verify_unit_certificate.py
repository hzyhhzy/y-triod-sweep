"""Exact verifier for the unit-ray rotating-cross certificate.

The verifier deliberately does not use GEOS, floating-point trigonometry, or
floating-point area computations.  All geometry that matters is evaluated
with GMP rational numbers or Python integers.  Rtree is used only as a
conservative candidate index; every reported geometric decision is redone
exactly.

The stored mother certificate uses four rays of length 1/2.  This verifier
checks that certificate exactly and then applies the similarity map x -> 2x.
Consequently the published construction has four rays of length one and every
area is exactly four times the mother-certificate area.

The certificate describes a quarter-turn loop for a centred cross.  A
dense rational configuration path is obtained by subdividing rational base
knots.  At every dense knot the unit direction is given by the rational
half-angle parametrisation

    u(r) = ((1-r^2)/(1+r^2), 2r/(1+r^2)).

Between consecutive knots the centre is linear and the direction follows the
minor circular arc at constant angular speed.  The continuous swept cell is
contained in the convex hull of the two endpoint segments, enlarged by a
rational axis-aligned square.  The certificate polygon is then checked to
contain the connected union of every such cell.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable, Iterator, Sequence

import gmpy2
from gmpy2 import mpq
from rtree import index as rtree_index


Point = tuple[mpq, mpq]
IntPoint = tuple[int, int]


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def convex_hull(points: Iterable[Point]) -> list[Point]:
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts
    lower: list[Point] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[Point] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def unit_from_half_tangent(numerator: int, denominator: int) -> Point:
    den2 = denominator * denominator
    num2 = numerator * numerator
    common = den2 + num2
    return mpq(den2 - num2, common), mpq(2 * numerator * denominator, common)


def add(a: Point, b: Point) -> Point:
    return a[0] + b[0], a[1] + b[1]


def scale(a: Point, s: mpq) -> Point:
    return a[0] * s, a[1] * s


def endpoint_cell(c0: Point, c1: Point, u0: Point, u1: Point, radius: mpq) -> list[Point]:
    half = mpq(1, 2)
    endpoints = [
        add(c0, scale(u0, half)),
        add(c0, scale(u0, -half)),
        add(c1, scale(u1, half)),
        add(c1, scale(u1, -half)),
    ]
    square = [
        (radius, radius),
        (radius, -radius),
        (-radius, radius),
        (-radius, -radius),
    ]
    return convex_hull(add(p, d) for p in endpoints for d in square)


def dense_intervals(cert: dict) -> Iterator[tuple[Point, Point, Point, Point]]:
    path = cert["rational_quarter_path"]
    centres = path["centres_xy_int"]
    tangents = path["half_tangent_int"]
    centre_den = int(path["centre_denominator"])
    tangent_den = int(path["half_tangent_denominator"])
    q = int(path["subdivisions_per_base_interval"])

    for i in range(len(centres) - 1):
        x0, y0 = map(int, centres[i])
        x1, y1 = map(int, centres[i + 1])
        p0 = int(tangents[i])
        p1 = int(tangents[i + 1])
        for j in range(q):
            c0_num_x = (q - j) * x0 + j * x1
            c0_num_y = (q - j) * y0 + j * y1
            c1_num_x = (q - j - 1) * x0 + (j + 1) * x1
            c1_num_y = (q - j - 1) * y0 + (j + 1) * y1
            common_c = centre_den * q
            c0 = mpq(c0_num_x, common_c), mpq(c0_num_y, common_c)
            c1 = mpq(c1_num_x, common_c), mpq(c1_num_y, common_c)

            r0_num = (q - j) * p0 + j * p1
            r1_num = (q - j - 1) * p0 + (j + 1) * p1
            common_r = tangent_den * q
            u0 = unit_from_half_tangent(r0_num, common_r)
            u1 = unit_from_half_tangent(r1_num, common_r)
            yield c0, c1, u0, u1


def all_outer_cells(cert: dict) -> Iterator[list[Point]]:
    enclosure = cert["continuous_cell_enclosure"]
    radius = mpq(int(enclosure["square_radius_numerator"]), int(enclosure["square_radius_denominator"]))
    for c0, c1, u0, u1 in dense_intervals(cert):
        yield endpoint_cell(c0, c1, u0, u1, radius)
        v0 = -u0[1], u0[0]
        v1 = -u1[1], u1[0]
        yield endpoint_cell(c0, c1, v0, v1, radius)


def on_segment(a, b, p) -> bool:
    return (
        cross(a, b, p) == 0
        and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    )


def segments_intersect(a, b, c, d) -> bool:
    o1 = cross(a, b, c)
    o2 = cross(a, b, d)
    o3 = cross(c, d, a)
    o4 = cross(c, d, b)
    if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and (
        (o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)
    ):
        return True
    return (
        (o1 == 0 and on_segment(a, b, c))
        or (o2 == 0 and on_segment(a, b, d))
        or (o3 == 0 and on_segment(c, d, a))
        or (o4 == 0 and on_segment(c, d, b))
    )


def remove_redundant_vertices(poly: Sequence[IntPoint]) -> list[IntPoint]:
    out: list[IntPoint] = []
    for p in poly:
        if not out or p != out[-1]:
            out.append(p)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    changed = True
    while changed and len(out) >= 3:
        changed = False
        new: list[IntPoint] = []
        n = len(out)
        for i, p in enumerate(out):
            if cross(out[(i - 1) % n], p, out[(i + 1) % n]) == 0:
                changed = True
            else:
                new.append(p)
        out = new
    return out


def edge_index(poly: Sequence[IntPoint]):
    props = rtree_index.Property()
    props.dimension = 2
    idx = rtree_index.Index(properties=props)
    pad = 1024
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        box = (
            float(min(a[0], b[0]) - pad),
            float(min(a[1], b[1]) - pad),
            float(max(a[0], b[0]) + pad),
            float(max(a[1], b[1]) + pad),
        )
        idx.insert(i, box)
    return idx


def verify_simple_polygon(poly: Sequence[IntPoint]) -> None:
    if len(poly) < 3:
        raise ValueError("certificate polygon has fewer than three vertices")
    if len(set(poly)) != len(poly):
        raise ValueError("certificate polygon repeats a vertex")
    idx = edge_index(poly)
    pad = 1024
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if a == b:
            raise ValueError("certificate polygon has a zero-length edge")
        box = (
            float(min(a[0], b[0]) - pad),
            float(min(a[1], b[1]) - pad),
            float(max(a[0], b[0]) + pad),
            float(max(a[1], b[1]) + pad),
        )
        for j in idx.intersection(box):
            if j <= i:
                continue
            if j in ((i - 1) % n, i, (i + 1) % n):
                continue
            c, d = poly[j], poly[(j + 1) % n]
            if segments_intersect(a, b, c, d):
                raise ValueError(f"certificate polygon self-intersection between edges {i} and {j}")


def origin_strictly_inside(poly: Sequence[IntPoint]) -> bool:
    inside = False
    zero = (0, 0)
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if on_segment(a, b, zero):
            return False
        if (a[1] > 0) != (b[1] > 0):
            numerator = a[0] * b[1] - b[0] * a[1]
            denominator = b[1] - a[1]
            if (numerator > 0) == (denominator > 0):
                inside = not inside
    return inside


def floor_scaled(x: mpq, scale_int: int) -> int:
    return int(gmpy2.floor(x * scale_int))


def ceil_scaled(x: mpq, scale_int: int) -> int:
    return int(gmpy2.ceil(x * scale_int))


def exact_twice_area(poly: Sequence[IntPoint]) -> int:
    return abs(sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    ))


def verify_path_and_error_bound(cert: dict) -> tuple[int, mpq]:
    path = cert["rational_quarter_path"]
    centres = path["centres_xy_int"]
    tangents = list(map(int, path["half_tangent_int"]))
    centre_den = int(path["centre_denominator"])
    tangent_den = int(path["half_tangent_denominator"])
    q = int(path["subdivisions_per_base_interval"])
    if len(centres) != len(tangents) or len(centres) < 2:
        raise ValueError("inconsistent rational path arrays")
    if list(map(int, centres[0])) != list(map(int, centres[-1])):
        raise ValueError("quarter-turn centre path is not exactly closed")
    if tangents[0] != 0 or tangents[-1] != tangent_den:
        raise ValueError("half-angle path does not run exactly from r=0 to r=1")
    if centre_den <= 0 or tangent_den <= 0 or q <= 0:
        raise ValueError("non-positive denominator or subdivision count")

    # The origin lies on the initial horizontal unit segment.  This supplies
    # the exact inside witness used in the Jordan-curve containment argument.
    x0, y0 = map(int, centres[0])
    if y0 != 0 or abs(x0) * 2 > centre_den:
        raise ValueError("origin is not on the initial horizontal unit segment")

    radius = mpq(
        int(cert["continuous_cell_enclosure"]["square_radius_numerator"]),
        int(cert["continuous_cell_enclosure"]["square_radius_denominator"]),
    )
    if radius <= 0:
        raise ValueError("non-positive square enclosure radius")

    max_required = mpq(0)
    interval_count = 0
    for _c0, _c1, u0, u1 in dense_intervals(cert):
        # Exact unit-circle identities.
        if u0[0] * u0[0] + u0[1] * u0[1] != 1:
            raise ValueError("non-unit rational direction")
        if u1[0] * u1[0] + u1[1] * u1[1] != 1:
            raise ValueError("non-unit rational direction")
        dx, dy = u1[0] - u0[0], u1[1] - u0[1]
        chord2 = dx * dx + dy * dy
        if chord2 >= 4:
            raise ValueError("direction step is not a minor circular arc")
        required = chord2 / (16 * (1 - chord2 / 4))
        if required > radius:
            raise ValueError(f"square radius fails the analytic arc bound at interval {interval_count}")
        max_required = max(max_required, required)
        interval_count += 1

    # Consecutive base half-angle parameters, and therefore every subdivided
    # pair, stay within a minor arc.  This fixes the continuous lift from
    # angle 0 to angle pi/2 rather than merely identifying endpoint vectors.
    for p0, p1 in zip(tangents, tangents[1:]):
        if tangent_den * tangent_den + p0 * p1 <= 0:
            raise ValueError("a base direction jump can cross the half-angle pole")

    return interval_count, max_required


def verify_cell_containment(cert: dict, poly: Sequence[IntPoint]) -> int:
    scale_int = int(cert["enclosing_polygon"]["coordinate_scale"])
    qpoly: list[Point] = [(mpq(x, scale_int), mpq(y, scale_int)) for x, y in poly]
    idx = edge_index(poly)
    pad = 1024
    qminx = mpq(min(x for x, _ in poly), scale_int)
    qmaxx = mpq(max(x for x, _ in poly), scale_int)
    qminy = mpq(min(y for _, y in poly), scale_int)
    qmaxy = mpq(max(y for _, y in poly), scale_int)

    cell_count = 0
    for cell in all_outer_cells(cert):
        cminx = min(p[0] for p in cell)
        cmaxx = max(p[0] for p in cell)
        cminy = min(p[1] for p in cell)
        cmaxy = max(p[1] for p in cell)
        # If the whole Jordan curve were inside a cell, its bounding box would
        # be inside too.  Excluding this case, edge-disjointness implies that
        # the curve is wholly outside the connected cell.
        if cminx <= qminx and cmaxx >= qmaxx and cminy <= qminy and cmaxy >= qmaxy:
            raise ValueError(f"cell {cell_count} could contain the entire certificate boundary")

        for i, a in enumerate(cell):
            b = cell[(i + 1) % len(cell)]
            minx = floor_scaled(min(a[0], b[0]), scale_int) - pad
            maxx = ceil_scaled(max(a[0], b[0]), scale_int) + pad
            miny = floor_scaled(min(a[1], b[1]), scale_int) - pad
            maxy = ceil_scaled(max(a[1], b[1]), scale_int) + pad
            query = (float(minx), float(miny), float(maxx), float(maxy))
            for j in idx.intersection(query):
                c, d = qpoly[j], qpoly[(j + 1) % len(qpoly)]
                if segments_intersect(a, b, c, d):
                    raise ValueError(f"outer cell {cell_count} meets certificate boundary edge {j}")
        cell_count += 1
    return cell_count


def verify(cert_path: Path) -> dict:
    raw = cert_path.read_bytes()
    cert = json.loads(raw)
    poly = remove_redundant_vertices([
        (int(x), int(y)) for x, y in cert["enclosing_polygon"]["vertices_xy_int"]
    ])
    if len(poly) != len(cert["enclosing_polygon"]["vertices_xy_int"]):
        raise ValueError("certificate polygon was not stored in irredundant form")

    verify_simple_polygon(poly)
    if not origin_strictly_inside(poly):
        raise ValueError("origin is not strictly inside the certificate polygon")

    interval_count, max_required = verify_path_and_error_bound(cert)
    cell_count = verify_cell_containment(cert, poly)

    scale_int = int(cert["enclosing_polygon"]["coordinate_scale"])
    twice_area = exact_twice_area(poly)
    area = mpq(twice_area, 2 * scale_int * scale_int)
    base_target = mpq(101, 200)
    if not area < base_target:
        raise ValueError(f"exact enclosing area {area} is not below 101/200")

    spatial_scale = mpq(2)
    area_scale = spatial_scale * spatial_scale
    unit_area = area_scale * area
    unit_target = mpq(101, 50)
    if not unit_area < unit_target:
        raise ValueError(f"scaled enclosing area {unit_area} is not below 101/50")

    unit_required = spatial_scale * max_required

    return {
        "certificate_sha256": hashlib.sha256(raw).hexdigest(),
        "normalization": "four rays of length 1; exact spatial scale 2 from the mother certificate",
        "spatial_scale_from_certificate": 2,
        "area_scale_from_certificate": 4,
        "base_intervals": len(cert["rational_quarter_path"]["centres_xy_int"]) - 1,
        "dense_intervals": interval_count,
        "outer_cells_checked": cell_count,
        "polygon_vertices": len(poly),
        "max_required_square_radius_exact": f"{unit_required.numerator}/{unit_required.denominator}",
        "max_required_square_radius_decimal": f"{float(unit_required):.18g}",
        "mother_certificate_area_fraction": f"{area.numerator}/{area.denominator}",
        "exact_area_fraction": f"{unit_area.numerator}/{unit_area.denominator}",
        "exact_area_decimal": f"{float(unit_area):.15f}",
        "target_fraction": "101/50",
        "strict_gap_fraction": f"{(unit_target - unit_area).numerator}/{(unit_target - unit_area).denominator}",
        "strict_gap_decimal": f"{float(unit_target - unit_area):.15f}",
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--result", type=Path)
    args = parser.parse_args()
    result = verify(args.certificate)
    text = json.dumps(result, indent=2, ensure_ascii=False)
    print(text)
    if args.result:
        args.result.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
