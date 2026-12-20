"""Small PETG test pieces: a slice of grid and of skin, to check bridging, stringing and how the skin diffuses
before printing the full parts. Usage: python3 test_coupons.py PARTS_NPZ OUT_DIR"""
import sys, os, subprocess, tempfile, numpy as np, manifold3d as m
P = np.load(sys.argv[1]); OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
WRITER = os.path.join(HERE, "..", "common", "write_plain_3mf.py")
def man(k): return m.Manifold(m.Mesh(vert_properties=P[k + "_v"].astype(np.float32), tri_verts=P[k + "_t"].astype(np.uint32)))
def box(x0, x1, y0, y1, z0, z1): return m.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def wedge(p1, p2):
    a = box(-500, 500, 0, 500, -50, 400).rotate([0, 0, p1]); b = box(-500, 500, -500, 0, -50, 400).rotate([0, 0, p2]); return a ^ b
CUT = wedge(57, 83) ^ box(-500, 500, -500, 500, -1, 62)       # about 6 pixel columns, the bottom ledge and 5 pixel rows
O = {}
for k, new in (("grid_sector", "grid"), ("skin_third", "skin"), ("skin_third_084", "skin084")):
    c = (man(k) ^ CUT).rotate([0, 0, 20])
    mm = c.to_mesh(); O[new + "_v"] = np.asarray(mm.vert_properties)[:, :3]; O[new + "_t"] = np.asarray(mm.tri_verts)
    print(new, round(c.volume() / 1000, 1), "cm3")
tmp = os.path.join(tempfile.mkdtemp(), "c.npz"); np.savez(tmp, **O)
subprocess.run([sys.executable, WRITER, tmp, os.path.join(OUT, "TEST - Grid slice (black PETG).3mf"), "330,320", "grid@165,160"], check=True)
subprocess.run([sys.executable, WRITER, tmp, os.path.join(OUT, "TEST - Skin slices 0.6 and 0.84 mm (white PETG).3mf"), "330,320",
                "skin@165,140", "skin084@165,180"], check=True)
