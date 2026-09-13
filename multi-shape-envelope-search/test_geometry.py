import sys,unittest,math,json,hashlib
from pathlib import Path
import numpy as np
import shapely
from threadpoolctl import threadpool_limits
import geometry as geo


class Tests(unittest.TestCase):
    def test_inplace_full_orientation_disk(self):
        q=32
        for n in (3,4,5,6):
            for kind in ("rays","solid"):
                raw={"n_sides":n,"kind":kind}
                g=geo.geometry(raw,np.array([0j]),np.array([0.,1.]),q)
                count=n*(n+1)*q
                expected=count/2*math.sin(2*math.pi/count)
                self.assertAlmostEqual(g.area,expected,places=8)

    def test_translated_square(self):
        verts=np.exp(1j*(np.pi/4+np.pi/2*np.arange(4)))
        rings=[np.column_stack((verts.real,verts.imag))]
        for p,b in geo.edges(4,"solid",np.pi/4):
            rings.extend(geo.sheets(0j,.2+0j,0,0,p,b,4))
        ps=shapely.make_valid(np.array([shapely.Polygon(r) for r in rings],object))
        g=shapely.union_all(ps)
        self.assertAlmostEqual(g.area,2+.2*math.sqrt(2),places=10)

    def test_analytic_triod_baseline(self):
        raw,z,f=geo.load(Path(__file__).parent/"rays3_seed.json")
        self.assertLess(abs(geo.area(raw,z,f,16)-1.767514234295329),3e-8)

    def test_previous_cross_engine(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"n4-envelope-search"))
        import envelope
        _,z,f=envelope.load(Path(__file__).resolve().parents[1]/"n4-envelope-search"/"joint40_from20.json")
        actual=geo.area({"kind":"rays","n_arms":4},z,f,8)
        self.assertAlmostEqual(actual,envelope.area(z,f,8),places=9)

    def test_retained_files_and_reports(self):
        root=Path(__file__).resolve().parent
        summary=json.loads((root/"summary.json").read_text(encoding="utf-8"))
        for row in summary["rows"]:
            path=root/row["retained_candidate"]
            raw,z,f=geo.load(path)
            _,source_z,source_f=geo.load(root/row["original_candidate"])
            np.testing.assert_array_equal(z,source_z)
            np.testing.assert_array_equal(f,source_f)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),row["retained_file_sha256"])
            report=json.loads((root/row["validation_report"]).read_text(encoding="utf-8"))
            self.assertAlmostEqual(geo.area(raw,z,f,16),report["fold"][1]["area"],places=10)
            self.assertEqual(int(np.sum(np.diff(f)<0)),row["motion_audit"]["negative_intervals_per_sector"])

    def test_retained_closure_and_lifted_turn(self):
        from validate import explicit_motion
        root=Path(__file__).resolve().parent
        for name in ("rays3","rays5","rays6","triangle","square"):
            raw,z,f=geo.load(root/"retained"/(name+".json"))
            n=int(raw.get("n_arms",raw.get("n_sides")))
            sym=raw["symmetry_order"];delta=2*np.pi/(n*sym)
            omega=np.exp(-2j*np.pi/sym)
            self.assertEqual(f[0],0);self.assertEqual(f[-1],1)
            self.assertLess(abs(np.exp(1j*delta)/omega-np.exp(2j*np.pi/n)),1e-14)
            c,a=explicit_motion(raw,z,f,2)
            self.assertEqual(c[-1],c[0])
            self.assertAlmostEqual(n*(a[-1]-a[0]),2*np.pi,places=14)
            for k in range(sym):
                self.assertLess(abs(c[k*len(z)*2]-z[0]*omega**k),1e-14)
                self.assertAlmostEqual(a[k*len(z)*2],k*delta,places=14)


if __name__=="__main__":
    threadpool_limits(1)
    unittest.main()
