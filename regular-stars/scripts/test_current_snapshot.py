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
from export_current_results import candidate_sha256, payload

REPO = Path(__file__).resolve().parents[2]


class SnapshotTests(unittest.TestCase):
    def test_result_index_matches_player_and_sources(self):
        data = payload()
        rows = json.loads((REPO/"regular-stars/current-constructions.json").read_text(encoding="utf-8"))["rows"]
        self.assertEqual([r["shape"] for r in rows], list(data))
        for row in rows:
            d = data[row["shape"]]
            source = REPO/row["candidate"]
            self.assertEqual(candidate_sha256(source), row["candidate_sha256"])
            self.assertEqual(row["area_estimate"], d["areaEstimate"])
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
        data = payload()
        selected = video.parse_player_data(REPO)
        self.assertEqual(list(selected), ["3", "4", "5", "6"])
        for key, d in selected.items():
            self.assertEqual(d, data[key])
            a, b = video.loop_motion(d, 0), video.loop_motion(d, 1)
            self.assertLess(abs(a.centre-b.centre), 1e-14)
            self.assertAlmostEqual(b.angle*int(key), 2*math.pi)

    def test_complete_illustrated_pose_is_inside_display(self):
        for d in payload().values():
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
            self.assertTrue(g.covers(body), d["label"])

    def test_main_document_links_and_math_fences(self):
        docs = ["README.md", "README.zh-CN.md", "regular-stars/README.md", "regular-stars/README.zh-CN.md",
                "star-spike-structure/THEORY.md", "star-spike-structure/LARGE_N_LIMIT.md"]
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
            for number in ["1.7673813", "2.0165604", "2.2053945", "2.3156443", "2.52749", "2.86634"]:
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
