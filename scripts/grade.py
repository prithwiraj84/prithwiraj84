"""Turn linear EXR renders into graded RGBA: bloom, filmic curve, clean alpha."""
import numpy as np
import OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter


def load(path):
    with OpenEXR.File(str(path)) as f:
        ch = f.channels()
        a = ch["RGBA"].pixels if "RGBA" in ch else np.dstack([ch[c].pixels for c in "RGBA"])
    return np.nan_to_num(np.asarray(a, np.float32), posinf=100, neginf=0)


def film(x):
    """Soft shoulder that lets very hot colour drift towards white, as a lens would."""
    x = np.maximum(x, 0)
    hot = np.maximum(x.max(-1, keepdims=True) - 1.0, 0)
    x = x + hot * 0.10
    y = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    y = np.clip(y, 0, 1)
    return np.where(y <= 0.0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - 0.055)


def blur(x, sigma):
    """Gaussian blur; wide ones run at quarter size, where the result looks the same."""
    if sigma < 6:
        return gaussian_filter(x, (sigma, sigma, 0), truncate=3)
    h, w, c = x.shape
    ph, pw = -h % 4, -w % 4
    y = np.pad(x, ((0, ph), (0, pw), (0, 0)), mode="edge")
    y = y.reshape((h + ph) // 4, 4, (w + pw) // 4, 4, c).mean((1, 3))
    y = gaussian_filter(y, (sigma / 4, sigma / 4, 0), truncate=3)
    im = [np.asarray(Image.fromarray(y[..., i].astype(np.float32)).resize((w + pw, h + ph), Image.BICUBIC)) for i in range(c)]
    return np.maximum(np.dstack(im)[:h, :w], 0)


def grade(rgba, exposure=1.0, bloom=0.9, scale=1.0, threshold=0.75):
    """Return sRGB float RGBA, premultiplied, glow included in colour and alpha.

    The glow is built after the film curve, so an orange lamp keeps an orange halo."""
    rgb, a = rgba[..., :3] * exposure, np.clip(rgba[..., 3:], 0, 1)
    lum = rgb.max(-1, keepdims=True)
    hue = film(rgb / np.maximum(lum, 1e-4) * 0.85)      # lamp colour at a sane level
    hot = hue * np.clip((lum - threshold) / 3.0, 0, 1)
    glow = sum(w * blur(hot, s * scale) for s, w in ((1.5, .30), (5, .30), (14, .26), (34, .18)))
    glow = np.clip(glow * bloom, 0, 1)
    lit = film(rgb)
    out = 1 - (1 - np.clip(lit, 0, 1)) * (1 - glow)
    # light with nothing behind it still has to cover what it is laid over
    return np.dstack([out, np.maximum(a, out.max(-1, keepdims=True))])


def over(top, bottom):
    """Premultiplied top over opaque bottom (both sRGB float)."""
    return top[..., :3] + bottom[..., :3] * (1 - top[..., 3:])
