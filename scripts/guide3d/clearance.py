from bake import *
from scipy.spatial import cKDTree

w = rig["w"]
vs = rig["v"]
side = lambda s: w[:, idx[s + "Hand"] : idx[s + "Finger42"] + 1].sum(1) > 0.5
face = w[:, idx["Head"] : idx["L Clavicle"]].sum(1) > 0.5
shirt = w[:, idx["Spine"] : idx["Head"]].sum(1) > 0.55
for k in anchors:
    poses = schedule(k)
    checks = []
    for pp, _, mark in poses[7:42]:
        hand = pp[side("R ")]
        left = pp[side("L ")]
        checks.append(
            [
                min(cKDTree(pp[mask]).query(hand)[0])
                for mask in (face, shirt, side("L "))
            ]
            + [np.min(hand[:, 2])]
        )
    print("mm", k, np.round(np.min(checks, 0) * 1000).astype(int), flush=True)
