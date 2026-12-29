"""Grow brain folds: a reaction-diffusion pattern solved on the surface itself (needs numpy and scipy).

python brain_mesh.py OUT.npz
"""
import sys

import numpy as np
import scipy.sparse as sp


def icosphere(n):
    t = (1 + 5 ** .5) / 2
    v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
    f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    v /= np.linalg.norm(v, axis=1)[:, None]
    for _ in range(n):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        u, inv = np.unique(e, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        mid = v[u].mean(1)
        mid /= np.linalg.norm(mid, axis=1)[:, None]
        m = len(v) + inv.reshape(3, -1).T
        v = np.vstack([v, mid])
        f = np.vstack([np.c_[f[:, 0], m[:, 0], m[:, 2]], np.c_[f[:, 1], m[:, 1], m[:, 0]], np.c_[f[:, 2], m[:, 2], m[:, 1]], m])
    return v, f


def lap(v, f):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    w = 1 / np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) ** 2
    A = sp.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(v),) * 2).tocsr()
    d = np.asarray(A.sum(1)).ravel()
    return sp.diags(1 / d) @ A - sp.identity(len(v))


def hemisphere(side, seed):
    v, f = icosphere(6)
    p = v * [.50, 1.0, .70]                                      # x: width, y: front to back, z: height
    p[:, 2] = np.where(p[:, 2] < 0, p[:, 2] * .62, p[:, 2])
    p[:, 1] *= 1 - .10 * np.clip(-v[:, 2], 0, 1)
    p[:, 0] = np.where(p[:, 0] * side < 0, p[:, 0] * .10, p[:, 0] * 1.18)  # flat inner wall
    out = np.clip(v[:, 0] * side, 0, 1)
    lobe = np.exp(-(((v[:, 1] + .32) / .42) ** 2 + ((v[:, 2] + .55) / .26) ** 2))  # temporal lobe
    p[:, 2] -= .20 * lobe * out
    p[:, 1] -= .10 * lobe
    cut = np.exp(-(((v[:, 2] + .22 - .25 * v[:, 1]) / .07) ** 2)) * np.clip((-v[:, 1] + .45) * 2, 0, 1) * out
    p *= (1 - .10 * cut)[:, None]
    p[:, 0] += side * .045
    L = lap(p, f)
    rng = np.random.default_rng(seed)
    u, w = np.ones(len(p)), np.zeros(len(p))
    w[rng.random(len(p)) < .12] = .5
    u -= w / 2
    for _ in range(5200):                                        # Gray-Scott, labyrinth regime
        r = u * w * w
        u += .92 * (L @ u) - r + .037 * (1 - u)
        w += .46 * (L @ w) + r - (.037 + .060) * w
    g = (w - np.percentile(w, 4)) / (np.percentile(w, 96) - np.percentile(w, 4))
    g = np.clip(g, 0, 1)
    for _ in range(2):
        g += .5 * (L @ g)
    n = p / np.linalg.norm(p, axis=1)[:, None]
    return p + n * (.085 * (g ** .8 - .6))[:, None], f, g


if __name__ == "__main__":
    a, fa, ga = hemisphere(1, 3)
    b, fb, gb = hemisphere(-1, 8)
    np.savez_compressed(sys.argv[1], v=np.vstack([a, b]).astype("f4"), f=np.vstack([fa, fb + len(a)]).astype("i4"), g=np.r_[ga, gb].astype("f4"))
