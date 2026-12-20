"""离线天空。若存在 local/skies/*.hdr，优先读取自备的等距柱状投影。"""
from pathlib import Path
import numpy as np
import cv2

NAMES = ("morning", "clear", "dusk", "noon")
LEVELS = (.89, 1.37, .59, 2.65)


def dome(index):
    w, h = 2048, 512
    rng = np.random.default_rng(1420+index)
    v, u = np.mgrid[:h, :w].astype("float32")
    u /= w
    v = (1-v/h)*np.pi/2
    x, y, z = np.sin(u*2*np.pi)*np.cos(v), np.cos(u*2*np.pi)*np.cos(v), np.sin(v)
    top, rim = [
        ((.137, .266, .451), (.864, .775, .72)),
        ((.091, .202, .43), (.73, .847, 1.09)),
        ((.055, .126, .235), (1.19, .531, .233)),
        ((.083, .146, .245), (.459, .513, .613))
    ][index]
    top, rim = [np.float32(t) for t in (top, rim)]
    luminance = .5 + .5*np.cos(u*2*np.pi - index*.8)
    layer = top + (rim-top)*(1-z**.562)[:, :, None]
    field = np.zeros_like(x)
    for k, weight in enumerate((.54, .249, .117, .059, .026, .013)):
        n = 6*2**k
        noise = rng.normal(0, 1, (n, n)).astype("float32")
        field += weight*cv2.remap(noise, n/2+.49*n*x, n/2+.49*n*y,
                                  cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    cloud = np.clip((field-.204)*1.61, 0, .87)*np.clip((z-.02)*3., 0, 1)
    lit = (1.27-.195*np.maximum(0, field))*(.727+.37*luminance)
    layer = layer*(1-cloud[..., None]) + cloud[..., None]*(lit[..., None]*np.float32([1., .967, .932]))
    az, el = ((1.82, .29), (2.51, .658), (4.08, .117), (5.34, .91))[index]
    c = np.sin(az)*np.cos(el)*x + np.cos(az)*np.cos(el)*y + np.sin(el)*z
    spread = .361*np.exp((c-1)*5.)+1.8*np.exp((c-1)*601.)+24*np.exp((c-1)*27760.)
    layer += (spread*(1-.81*cloud))[..., None]*np.float32([1., .81, .568])
    ground = (.073 + .097*(1-z))[::-1, :, None]*np.float32([.93, .847, .731])
    return np.vstack([layer, ground]).astype("float32")


def load(root, out):
    folder = out/"skies"
    folder.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(NAMES):
        p = root/"local"/"skies"/(name+".hdr")
        if p.is_file():
            env = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
            if env is None or env.shape[1] != 2*env.shape[0] or not np.isfinite(env).all():
                raise ValueError(f"{p.name} 须为 2:1 的完整 HDR 全景")
            env = env[:, :, ::-1]
        else:
            env = dome(i)
        if not cv2.imwrite(str(folder/(name+".hdr")), env[:, :, ::-1]):
            raise IOError(name)
        if env.shape[:2] != (2048, 4096):
            env = cv2.resize(env, (4096, 2048), interpolation=cv2.INTER_LINEAR)
        rgba = np.ones((1024, 4096, 4), np.float16)
        rgba[:, :, :3] = np.clip(env[:1024]*LEVELS[i], 0, 4800)
        rgba.tofile(out/("sky%d.bin"%i))


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    load(project, project/"build")
