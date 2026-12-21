import bpy, numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(
    filepath=__import__("os").path.abspath("Female_Adult_01_facial.fbx"),
    use_anim=False,
    use_image_search=False,
)
objs = list(bpy.context.scene.objects)
arm = next(o for o in objs if o.type == "ARMATURE")
meshes = [o for o in objs if o.type == "MESH"]
import os

obj = meshes[0]
m = obj.data
m.calc_loop_triangles()
m.calc_tangents()
Q = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
P = np.array([Q @ (arm.matrix_world @ b.head_local) for b in arm.data.bones])
names = np.array([b.name[6:] for b in arm.data.bones])
v = np.array([Q @ (obj.matrix_world @ v.co) for v in m.vertices])
w = np.zeros((len(v), len(P)))
boneidx = {n: i for i, n in enumerate(names)}
for i, vt in enumerate(m.vertices):
    for g in vt.groups:
        name = obj.vertex_groups[g.group].name[6:]
        if name in boneidx:
            w[i, boneidx[name]] = g.weight
w[w.sum(axis=1) == 0, 0] = 1
w /= w.sum(axis=1, keepdims=True)
L = np.array([i for f in m.loop_triangles for i in f.loops])
ids = np.array([l.vertex_index for l in m.loops])[L]
uv = np.array([l.uv for l in m.uv_layers.active.data])[L]
mt = np.repeat([f.material_index for f in m.loop_triangles], 3)
N = Q @ np.array(obj.matrix_world)[:3, :3]
N /= np.linalg.norm(N[:, 0])
norm = np.array([N @ l.normal for l in m.loops])[L]
tan = np.array([N @ l.tangent for l in m.loops])[L]
bit = np.array([l.bitangent_sign for l in m.loops])[L]
keys = m.shape_keys.key_blocks


def expr(k):
    return sum(
        (
            np.array([Q @ (obj.matrix_world @ p.co) for p in t.data]) - v
            for t in keys
            if k in t.name and t.name.startswith("AK_")
        )
    )


smile = expr("MouthSmile")
blink = expr("EyeBlink")
brow = expr("BrowInner")
print(
    "dims",
    v.min(0),
    v.max(0),
    "uv",
    uv.min(0),
    uv.max(0),
    "smile",
    np.max(abs(smile)),
    "blink",
    np.max(abs(blink)),
    np.bincount(mt),
)
np.savez(
    "rig.npz",
    P=P,
    names=names,
    v=v,
    w=w,
    ids=ids,
    uv=uv,
    mt=mt,
    norm=norm,
    tan=tan,
    bit=bit,
    smile=smile,
    blink=blink,
    brow=brow,
)
