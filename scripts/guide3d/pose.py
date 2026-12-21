import numpy as np, sys, json
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.interpolate import CubicSpline
from pathlib import Path
from numpy.linalg import norm

base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base))
from scripts.build_conversation import CUES, track, DATA

entries = {
    e["take_id"]: e
    for e in json.loads((DATA / "manifest.json").read_text())["entries"]
    if e["split"] == "dev"
}
rig = dict(np.load("rig.npz"))
P = rig["P"]
idx = {n: i for i, n in enumerate(rig["names"])}
I = np.eye(3)


def unit(a):
    return a / max(norm(a), 1e-9)


def orient(y, x):
    y = unit(y)
    z = unit(np.cross(x, y))
    return np.stack([np.cross(y, z), y, z], 1)


def spin(a, b):
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    return Rot.from_rotvec(unit(c) * np.arctan2(norm(c), np.dot(a, b))).as_matrix()


def blend(a, b, t):
    return Rot.from_rotvec(t * Rot.from_matrix(b @ a.T).as_rotvec()).as_matrix() @ a


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# Anchor a torso-relative signing space. Raw XY and local depth have different origins.
anchors = {
    "YES": (-0.115, 1.32, 0.245),
    "NO": (-0.13, 1.32, 0.255),
    "TOMORROW": (-0.138, 1.32, 0.24),
    "PLEASE": (-0.073, 1.325, 0.185),
    "THANK_YOU": (-0.06, 1.28, 0.215),
    "WAIT": (-0.145, 1.31, 0.245),
    "HELP": (0.00, 1.29, 0.238),
    "TODAY": (-0.132, 1.33, 0.235),
    "TEACHER": (-0.015, 1.29, 0.235),
    "WHERE": (0.00, 1.28, 0.24),
    "WHICH": (-0.115, 1.31, 0.245),
    "WHY": (-0.09, 1.31, 0.255),
}


def make(k):
    e = entries[CUES[k]]
    a, b = e["crop_span"]
    H = track(e)[a : b + 1] * [1.55, -1, -1.55]
    good = H.any((2, 3))
    slots = np.flatnonzero(good.sum(0) > 4)
    Q = np.flatnonzero(good[:, slots].all(1))
    h = H[Q[0] : Q[-1] + 1].copy()
    rows = {}
    for i in slots:
        ok = np.flatnonzero(h[:, i].any((1, 2)))
        x = h[ok, i]
        vec = x[:, 9] - x[:, 0]
        cross = x[:, 5] - x[:, 17]
        N = np.cross(cross, vec)
        N /= norm(N, axis=1)[:, None]
        bad = (
            np.flatnonzero(
                ((N[:-2] * N[2:]).sum(1) > 0.65)
                & ((N[:-2] * N[1:-1]).sum(1) < 0.1)
                & ((N[2:] * N[1:-1]).sum(1) < 0.1)
            )
            + 1
        )
        ok = np.delete(ok, bad)
        assert max(np.diff(ok)) <= 6, (k, ok)
        x = np.stack(
            [
                np.interp(np.arange(len(h)), ok, z)
                for z in h[ok, i].reshape(len(ok), -1).T
            ],
            1,
        ).reshape(-1, 21, 3)
        s = np.median(norm(x[:, 9] - x[:, 0], axis=1))
        m = median_filter(x, (3, 1, 1), mode="nearest")
        x = gaussian_filter1d(
            m + np.clip(x - m, -s * 0.09, s * 0.09), 1.28, axis=0, mode="nearest"
        )
        rows[i] = x
    wrist = np.vstack([x[:, 0] for x in rows.values()])
    centre = np.median(wrist, axis=0)
    scale = 0.102 / np.median(
        [norm(v) for x in rows.values() for v in x[:, 9] - x[:, 0]]
    )
    for i, x in rows.items():
        target = (x[:, 0] - centre) * scale + anchors[k]
        if k == "HELP":
            target[:, 1] += -0.025 if i == 0 else 0.004
            target[:, 2] += 0.012 if i == 0 else -0.012
        if k == "TEACHER":
            target[:, 2] += 0.12 if i == 0 else -0.025
        if k == "PLEASE":
            target[:, 2] += 0.025
        if k == "THANK_YOU":
            target[:, 2] += (
                0.12 * smooth((np.linspace(0, 1, len(x)) - 0.21) * 2.25) - 0.045
            )
        if k == "PLEASE":
            target[:, 2] -= 0.035
        if k == "TOMORROW":
            target[:, 1] += 0.02
        # tips and palm travel together; no per-finger coordinate clipping
        rows[i] = CubicSpline(
            np.linspace(0, 1, len(x)),
            np.concatenate([target[:, None], (x - x[:, :1])], axis=1),
        )
    return rows


def pose(k, rows, t, *, bones=False):
    R = np.broadcast_to(I, (len(P), 3, 3)).copy()
    T = np.zeros_like(P)

    def place(b, r, p):
        R[b] = r
        T[b] = p - r @ P[b]

    frac = smooth(min(t, 1 - t) / 0.17)
    time = np.clip((t - 0.135) / 0.73, 0, 1)
    # breathing, slight eye and head movement; neutral, not grammatical facial cues
    a = np.sin(t * np.pi) ** 2
    nod = Rot.from_euler(
        "xyz", [0.033 * np.sin(t * 2 * np.pi), 0.025 * a, -0.018 * a]
    ).as_matrix()
    for j in range(idx["Head"], idx["L Clavicle"]):
        place(j, nod, P[idx["Head"]] + nod @ (P[j] - P[idx["Head"]]))
    marks = []
    for i, side, sg in [(1, "R ", -1), (0, "L ", 1)]:
        upper, lower, hand = [idx[side + n] for n in ("UpperArm", "Forearm", "Hand")]
        finger = hand + 1
        S, E, W = P[[upper, lower, hand]]
        l1 = norm(E - S)
        l2 = norm(W - E)
        ready = np.array([sg * 0.15, 0.962, 0.145])
        if i in rows:
            block = rows[i](time)
            goal = block[0]
            h = block[1:]
            goal = ready + (goal - ready) * frac
        else:
            goal = ready
        d = unit(goal - S)
        dist = min(l1 + l2 - 0.004, norm(goal - S))
        goal = S + dist * d
        along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        pole = np.array([sg * 0.62, -1.0, -0.37])
        bend = unit(pole - (pole @ d) * d)
        elbow = S + d * along + bend * np.sqrt(max(0, l1 * l1 - along**2))
        ru = spin(E - S, elbow - S)
        rf = spin(ru @ (W - E), goal - elbow) @ ru
        place(upper, ru, S)
        place(lower, rf, elbow)
        rest = orient(P[finger + 6] - W, P[finger + 3] - P[finger + 12])
        neutral = orient([-0.6 * sg, -0.70, 0.22], [0.17 * sg, 0, 1]) @ rest.T
        if i not in rows or frac == 0:
            rh = neutral
        else:
            live = orient(h[9], h[5] - h[17]) @ rest.T
            rh = blend(neutral, live, frac)
        place(hand, rh, goal)
        target_palm = rh @ rest
        if i in rows:
            marks.append(goal)
        # Use planar hinge limits rather than the detector's noisy side-to-side DIP estimates.
        # The palm frame has opposite normal polarity on the two hands.
        if i in rows and frac > 0:
            local_hand = h @ (live @ rest)
            sgn = -sg
        for digit in range(5):
            j = finger + 3 * digit
            pt = goal + rh @ (P[j] - W)
            rot = rh
            if digit and i in rows and frac > 0:
                rays = np.diff(local_hand[digit * 4 + 1 : digit * 4 + 5], axis=0)
                rays /= np.maximum(norm(rays, axis=1)[:, None], 1e-8)
                angles = np.unwrap(np.arctan2(sgn * rays[:, 2], rays[:, 1]))
                mcp = np.clip(angles[0], -0.30, 1.52)
                pip = np.clip(angles[1] - mcp, 0, 1.78)
                dip = np.clip(
                    0.58 * (angles[2] - angles[1]) + 0.42 * pip * 0.62, 0, 1.18
                )
                arc = [mcp, mcp + pip, mcp + pip + dip]
                spread = np.clip(rays[0, 0], -0.38, 0.38)
                spread *= 1.0 - 0.8 * smooth(pip / 1.25)
            for u in range(3):
                bone = j + u
                vec = P[bone + 1] - P[bone] if u < 2 else (P[bone] - P[bone - 1]) * 0.9
                if i in rows and frac > 0:
                    pos = digit * 4 + 1 + u
                    dst = h[pos + 1] - h[pos]
                    local = live.T @ unit(dst)
                    aim = rh @ local
                    if digit:
                        c = np.cos(arc[u])
                        aim = target_palm @ unit([spread * c, c, sgn * np.sin(arc[u])])
                    adjust = Rot.from_matrix(spin(rot @ vec, aim)).as_rotvec()
                    maxrot = 1.65 if u < 2 else 1.28
                    rot = (
                        Rot.from_rotvec(
                            adjust * min(frac, maxrot * frac / max(1e-6, norm(adjust)))
                        ).as_matrix()
                        @ rot
                    )
                place(bone, rot, pt)
                pt = pt + rot @ vec
            if i in rows:
                marks.append(pt)
    # dual-quaternion blend: keep wrist and finger volume while rotating
    quat = Rot.from_matrix(R).as_quat()
    v = rig["v"] + rig["smile"] * (0.50 + 0.15 * a) + rig["brow"] * 0.19 * a
    if k in ("PLEASE", "YES", "WAIT", "WHY"):
        v = v + rig["blink"] * (np.exp(-(((t - 0.871) / 0.033) ** 2)) * 0.96)
    dual = (
        0.5
        * np.c_[quat[:, 3:] * T + np.cross(T, quat[:, :3]), -(T * quat[:, :3]).sum(1)]
    )
    if bones:
        return np.column_stack([quat, dual])
    weights = rig["w"]
    qq = quat[weights.argmax(1)]
    adj = np.where(qq @ quat.T < 0, -weights, weights)
    qr = adj @ quat
    nn = norm(qr, axis=1)[:, None]
    qr /= nn
    qd = adj @ dual / nn
    mat = Rot.from_quat(qr).as_matrix()
    p = np.einsum("ijk,ik->ij", mat, v) + 2 * (
        qr[:, 3:] * qd[:, :3] - qd[:, 3:] * qr[:, :3] + np.cross(qr[:, :3], qd[:, :3])
    )
    return p, mat, np.array(marks)
