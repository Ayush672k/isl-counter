from pose import *
import moderngl as gl, io, struct, time
from PIL import Image, ImageDraw, ImageFilter


def remove_accessory():
    # Detached 12-vertex accessory on the little finger samples a black UV patch.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    f = rig["ids"].reshape(-1, 3)
    v = len(rig["v"])
    i = f.flatten()
    j = np.roll(f, 1, 1).flatten()
    _, labels = connected_components(
        coo_matrix((np.ones(len(i)), (i, j)), shape=(v, v)), directed=False
    )
    group = np.bincount(labels)[labels]
    mask = (group == 12) & (
        rig["w"][:, idx["R Finger4"]] + rig["w"][:, idx["L Finger4"]] > 0.1
    )
    pieces = np.unique(labels[mask])
    keep = ~np.isin(labels[i], pieces)
    assert len(pieces) and keep.sum() % 3 == 0
    for name in ("ids", "norm", "uv", "tan", "bit", "mt"):
        rig[name] = rig[name][keep]


remove_accessory()


class Stage:
    def __init__(self, size=1024):
        self.size = size
        ctx = self.ctx = gl.create_standalone_context(backend="egl")
        self.fb = ctx.simple_framebuffer((size, size), components=4)
        self.fb.use()
        ctx.enable(gl.DEPTH_TEST)
        vs = """#version 330
  in vec3 position, normal, tangent;in float signB, mt;in vec2 uv;
  out vec3 n,t,b;out vec2 tex;flat out int material;out vec3 pos;
  void main(){vec3 p=position-vec3(0.,1.397,0.);float w=1.-p.z*.30;
   gl_Position=vec4(p.xy/.405,-p.z,w);n=normal;t=tangent;b=cross(n,t)*signB;tex=uv;material=int(mt+.5);pos=position;}
  """
        fs = """#version 330
  in vec3 n,t,b;in vec3 pos;in vec2 tex;flat in int material;out vec4 color;
  uniform sampler2D body,head,hair,headN,bodyN;
  uniform vec3 palmA,palmB;
  float shade(vec3 c){vec3 v=c-pos;vec2 o=v.xy-vec2(-.32,.42)*v.z;return smoothstep(.01,.11,v.z)*exp(-dot(o,o)*118.);}
  
  void main(){
   vec4 pix=material==2?texture(hair,tex):material==1?texture(head,tex):texture(body,tex);
   if(pix.a<.42)discard;
   vec3 m=material==2?vec3(0,0,1):2.*(material==1?texture(headN,tex):texture(bodyN,tex)).xyz-1.;
   vec3 normal=normalize(n+t*m.x*.68-b*m.y*.68);
   vec3 key=normalize(vec3(-.50,.73,.85));vec3 edge=normalize(vec3(.95,.45,-.70));
   float diff=max(0.,(dot(normal,key)+.35)/1.35);
   float spec=pow(max(0.,dot(normal,normalize(key+vec3(0,0,1)))),42.);
   float rim=pow(max(0.,dot(normal,edge)),2.);float side=pow(1.-abs(normal.z),3.);
   vec3 c=pix.rgb; c*=vec3(.70,.71,.75)+vec3(.55,.52,.495)*diff;
   c+=vec3(.065,.053,.041)*spec+vec3(.10,.22,.235)*rim+vec3(.028,.062,.07)*side;
   c*=1.-.29*min(1.,shade(palmA)+shade(palmB));
   if(material==1){float eye=length(vec2(abs(pos.x)-.030,pos.y-1.612));c+=.15*exp(-eye*eye*22200.)*spec;}
   c=clamp((c-.45)*1.035+.45,0.,1.);
   color=vec4(c,1.);}
  """
        self.pr = ctx.program(vertex_shader=vs, fragment_shader=fs)
        self.images = []
        for i, (uniform, name) in enumerate(
            zip(
                ["body", "head", "hair", "headN", "bodyN"],
                [
                    "body_color",
                    "head_color",
                    "opacity_color",
                    "head_normal",
                    "body_normal",
                ],
            )
        ):
            a = (
                Image.open("f018_" + name + ".tga")
                .convert("RGBA")
                .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            )
            tex = ctx.texture(a.size, 4, a.tobytes())
            tex.build_mipmaps()
            tex.use(i)
            self.pr[uniform] = i
            self.images.append(tex)
        self.vbo = ctx.buffer(reserve=len(rig["ids"]) * 13 * 4)
        self.arr = ctx.vertex_array(
            self.pr,
            [
                (
                    self.vbo,
                    "3f 3f 3f 1f 1f 2f",
                    "position",
                    "normal",
                    "tangent",
                    "signB",
                    "mt",
                    "uv",
                )
            ],
        )
        y, x = np.mgrid[0:size, 0:size] / size
        f = np.exp(-((x - 0.55) ** 2 / 0.22 + (y - 0.47) ** 2 / 0.40))
        bg = np.array([16, 41, 52]) + f[:, :, None] * np.array([51, 83, 86])
        bg += np.random.default_rng(12).standard_normal((size, size, 1)) * 0.68
        self.bg = Image.fromarray(bg.astype("uint8"))

    def draw(self, k, rows, t, alpha=False):
        p, mat, marks = pose(k, rows, t) if isinstance(k, str) else k
        for nm, side in [("palmA", "R "), ("palmB", "L ")]:
            self.pr[nm].value = tuple(
                np.average(p, axis=0, weights=rig["w"][:, idx[side + "Hand"]])
            )
        i = rig["ids"]
        m = mat[i]
        data = np.column_stack(
            [
                p[i],
                np.einsum("ijk,ik->ij", m, rig["norm"]),
                np.einsum("ijk,ik->ij", m, rig["tan"]),
                rig["bit"],
                rig["mt"],
                rig["uv"],
            ]
        )
        self.vbo.write(data.astype("f4").tobytes())
        self.fb.clear(0, 0, 0, 0)
        self.arr.render()
        s = self.size
        im = Image.frombytes("RGBA", (s, s), self.fb.read(components=4)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )
        if alpha:
            return im
        a = self.bg.copy()
        a.paste(im, (0, 0), im)
        return a


if __name__ == "__main__":
    keys = sys.argv[1:] or list(anchors)
    stage = Stage(900)
    w = 340
    out = Image.new("RGB", (w * 4, w * ((len(keys) + 3) // 4)))
    d = ImageDraw.Draw(out)
    for i, k in enumerate(keys):
        a = stage.draw(k, make(k), 0.5)
        a.save(k + ".png")
        x = i % 4 * w
        y = i // 4 * w
        out.paste(a.resize((w, w), Image.Resampling.LANCZOS), (x, y))
        d.text((x + 8, y + 12), k, fill="white")
    out.save("proof.jpg", quality=95)
