from bake import *

q = {}
for k in anchors:
    rows = schedule(k)
    bounds = []
    for j, (p, mat, m) in enumerate(rows):
        xy = 0.5 + (m[:, :2] - [0, 1.397]) * [1, -1] / (0.81 * (1.0 - 0.30 * m[:, 2:]))
        bounds.append([xy.min(0).tolist(), xy.max(0).tolist()])
    q[k] = bounds
Path("bounds.json").write_text(json.dumps(q))
