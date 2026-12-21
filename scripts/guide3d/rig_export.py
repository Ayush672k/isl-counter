"""Portable mesh + 80-bone animation library, no pixel frames, no raw tracks."""

import gzip, struct
from bake import *
from stabilize import smooth_rig


def write(name, data):
    (OUT / name).write_bytes(data)
    (OUT / (name + ".gz")).write_bytes(gzip.compress(data, compresslevel=7, mtime=0))
    print(name, len(data), flush=True)


def mesh():
    i = rig["ids"]
    weights = rig["w"][i]
    joints = np.argsort(-weights, axis=1)[:, :4]
    w = np.take_along_axis(weights, joints, axis=1)
    assert np.allclose(w.sum(1), 1)
    a = np.column_stack(
        [
            rig["v"][i],
            rig["norm"],
            rig["tan"],
            rig["uv"],
            rig["bit"],
            rig["mt"],
            joints,
            w,
            rig["smile"][i],
            rig["blink"][i],
            rig["brow"][i],
        ]
    ).astype("<f4")
    assert a.shape[1] == 30
    unique, order = np.unique(a.round(6), axis=0, return_inverse=True)
    assert len(unique) < 65535
    write(
        "guide-v2.mesh",
        struct.pack("<II", len(unique), len(order))
        + unique.tobytes()
        + order.astype("<u2").tobytes(),
    )
    for name in (
        "body_color",
        "head_color",
        "opacity_color",
        "head_normal",
        "body_normal",
    ):
        im = Image.open("f001_" + name + ".tga")
        size = 1536 if "color" in name else 1024
        im.resize((size, size), Image.Resampling.LANCZOS).save(
            OUT / ("studio-" + name + ".webp"), quality=94, method=5
        )


def motion(k):
    r = make(k)
    ticks = np.linspace(0, 1, 105)
    pp = np.stack([pose(k, r, t)[0] for t in ticks])
    dv = norm(np.diff(pp, axis=0), axis=-1)
    cost = 0.008 + blur(np.clip(np.percentile(dv, 99.8, axis=1), 0.002, 0.06), 1.65)
    cs = np.r_[0, np.cumsum(cost)]
    ts = np.interp(np.linspace(0, cs[-1], 49), cs, ticks)
    dq = np.stack([pose(k, r, t, bones=True) for t in ts])
    for j in range(1, len(dq)):
        neg = (dq[j, :, :4] * dq[j - 1, :, :4]).sum(1) < 0
        dq[j, neg] *= -1
    q = blur(dq, 0.68, axis=0, mode="nearest")
    q[[0, -1]] = dq[[0, -1]]
    q /= norm(q[:, :, :4], axis=2)[:, :, None]
    q[:, :, 4:] -= (q[:, :, :4] * q[:, :, 4:]).sum(2)[:, :, None] * q[:, :, :4]
    assert np.isfinite(q).all() and q.shape == (49, 80, 8)
    assert np.allclose(abs(q[0]), abs(q[-1]), atol=1e-5)
    q = smooth_rig(k, q.astype("<f4"), P)
    return q.astype("<f4").tobytes()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    mesh()
    data = b""
    for k in anchors:
        print(k, flush=True)
        data += k.encode().ljust(16, b" ") + motion(k)
    write("signs-v2.rig", data)
