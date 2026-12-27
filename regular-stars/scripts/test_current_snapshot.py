"""Portable consistency checks for current metadata, docs, figures and video input."""
import hashlib
import json
import math
from pathlib import Path
import re
import tempfile
import unittest

import shapely
import generate_rotation_videos as video
from export_current_results import candidate_sha256, payload, index_row

REPO = Path(__file__).resolve().parents[2]


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = payload()

    def test_result_index_matches_player_and_sources(self):
        data = self.data
        rows = json.loads((REPO/"regular-stars/current-constructions.json").read_text(encoding="utf-8"))["rows"]
        self.assertEqual([r["shape"] for r in rows], list(data))
        for row in rows:
            d = data[row["shape"]]
            source = REPO/row["candidate"]
            self.assertEqual(candidate_sha256(source), row["candidate_sha256"])
            self.assertEqual(row, index_row(row["shape"], d))
            if d["kind"] == "rays":
                from decimal import Decimal
                self.assertLess(Decimal(d["full"]), Decimal(d["bound"]))
                self.assertTrue((REPO/"regular-stars/figures"/("n4-cross.png" if d["n"]==4 else f'n{d["n"]}.png')).is_file())
            else:
                raw = json.loads(source.read_text(encoding="utf-8"))
                self.assertEqual(d["base"], raw["sector_knots_re_im"])
                self.assertEqual(d["fractions"], raw["sector_orientation_fractions"])
            self.assertAlmostEqual(row["net_degrees_one_cycle"]*row["cycles_for_literal_360"], 360)
            self.assertEqual(row["backtracking"], d["backtracking"])

    def test_candidate_checksums_ignore_platform_newlines(self):
        lf = b'{\n  "value": 1\n}\n'
        expected = hashlib.sha256(lf).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/"candidate.json"
            for contents in [lf, lf.replace(b"\n", b"\r\n")]:
                source.write_bytes(contents)
                self.assertEqual(candidate_sha256(source), expected)

    def test_video_filters_latest_rays_and_closes(self):
        data = self.data
        selected = video.parse_player_data(REPO)
        self.assertEqual(list(selected), list("345678"))
        for key, d in selected.items():
            self.assertEqual(d["sha256"], data[key]["sha256"])
            a, b = video.loop_motion(d, 0), video.loop_motion(d, 1)
            self.assertLess(abs(a.centre-b.centre), 1e-14)
            self.assertAlmostEqual(b.angle*int(key), 2*math.pi)

    def test_complete_illustrated_pose_is_inside_display(self):
        for d in self.data.values():
            g = shapely.union_all([shapely.Polygon(p["outer"], p["holes"]) for p in d["polygons"]])
            pose = video.loop_motion(d, .37)
            c = pose.centre
            endpoints = [c+complex(math.cos(pose.angle+d.get("vertexPhase", 0)+2*math.pi*k/d["n"]),
                                   math.sin(pose.angle+d.get("vertexPhase", 0)+2*math.pi*k/d["n"]))
                         for k in range(d["n"])]
            if d["kind"] == "solid":
                body = shapely.Polygon([(z.real,z.imag) for z in endpoints])
            else:
                body = shapely.union_all([shapely.LineString([(c.real,c.imag),(z.real,z.imag)]) for z in endpoints])
            if d["id"] == "wfold2":
                start = video.loop_motion(d, 0).centre
                bar = shapely.LineString([(start.real-1, 0), (start.real+1, 0)])
                self.assertAlmostEqual(bar.difference(g).length, .1398622169, places=7)
                self.assertGreater(len(d["hairs"]), 100)
            else:
                # The viewer mesh rounds the certificate to 1e-9.
                self.assertTrue(g.buffer(2e-9).covers(body), d["id"])

    def test_main_document_links_and_math_fences(self):
        docs = ["README.md", "README.zh-CN.md", "regular-stars/README.md", "regular-stars/README.zh-CN.md",
                "star-spike-structure/THEORY.md", "star-spike-structure/LARGE_N_LIMIT.md"]
        docs.extend(path.relative_to(REPO).as_posix() for path in (REPO/"regular-stars/research").glob("*.md"))
        for name in docs:
            path = REPO/name
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count("$$")%2, 0, name)
            urls = re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text)
            for url in urls:
                if re.match(r"(?:https?:|mailto:|#)", url):
                    continue
                target = url.split("#")[0]
                self.assertTrue((path.parent/target).exists(), f"{name}: {target}")
        for lang in ["README.md", "README.zh-CN.md"]:
            text = (REPO/lang).read_text(encoding="utf-8")
            for number in [d["bound"] for d in self.data.values() if d["kind"] == "rays"] + ["2.52749", "2.86634"]:
                self.assertIn(number, text)

    def test_historical_certificate_checksums(self):
        for line in (REPO/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
            digest, path = line.split(maxsplit=1)
            source = REPO/path
            actual = (hashlib.sha256(source.read_bytes()).hexdigest()
                      if source.suffix == ".png" else candidate_sha256(source))
            self.assertEqual(actual, digest, path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
