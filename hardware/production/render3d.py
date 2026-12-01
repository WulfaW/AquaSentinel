"""Small software renderer (numpy z-buffer) for the production package pictures.

matplotlib's 3D mode sorts whole faces and draws hidden ones on top; this rasterises every triangle with a
depth buffer, flat-shades it, draws visible feature and silhouette edges, and blends see-through parts
(glass, placeholders). No OpenGL needed, so it runs headless and in CI.

Orthographic camera given by elevation/azimuth in degrees (matplotlib's convention: azim -90 looks along +y,
elev 90 looks straight down). render() returns an RGB image and its extent in projected millimetres, so the
caller can draw dimensions on top with imshow(extent=...).
"""

import math

import numpy as np
from matplotlib.colors import to_rgb


def camera(elev, azim):
    el, az = math.radians(elev), math.radians(azim)
    c = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])  # towards viewer
    right = np.array([-math.sin(az), math.cos(az), 0.0])
    up = np.cross(c, right)
    return right, up, c


def _edges(tm, c, angle=30.0):
    """Feature edges (crease > angle) and silhouette edges for view direction c."""
    if len(tm.face_adjacency) == 0:
        return np.zeros((0, 2, 3))
    fa = tm.face_adjacency
    facing = tm.face_normals @ c > 0
    crease = tm.face_adjacency_angles > math.radians(angle)
    sil = facing[fa[:, 0]] != facing[fa[:, 1]]
    return tm.vertices[tm.face_adjacency_edges[crease | sil]]


def render(items, elev, azim, px_per_mm=None, width_px=1400, ss=2, edge_rgb=(0.12, 0.14, 0.18),
           bounds=None, margin=0.04):
    """items: [(trimesh, colour, alpha)] -> (rgb float image, (u0, u1, v0, v1) extent in mm, project fn)."""
    right, up, c = camera(elev, azim)
    allv = np.vstack([t.vertices for t, _, _ in items]) if bounds is None else bounds
    U, V = allv @ right, allv @ up
    u0, u1, v0, v1 = U.min(), U.max(), V.min(), V.max()
    pad = margin * max(u1 - u0, v1 - v0)
    u0, u1, v0, v1 = u0 - pad, u1 + pad, v0 - pad, v1 + pad
    if px_per_mm is None:
        px_per_mm = width_px / (u1 - u0)
    s = px_per_mm * ss
    W, H = int(math.ceil((u1 - u0) * s)), int(math.ceil((v1 - v0) * s))
    light = 0.35 * right + 0.55 * up + 0.75 * c
    light /= np.linalg.norm(light)

    def project(p):
        p = np.atleast_2d(p)
        return np.c_[(p @ right - u0) * s, (v1 - p @ up) * s, p @ c]

    layers = []  # (zbuf, rgb) for the opaque pass and each translucent item
    zbuf = np.full((H, W), -np.inf)
    img = np.ones((H, W, 3))
    trans = []
    for t, col, alpha in items:
        target_z = zbuf if alpha >= 1 else np.full((H, W), -np.inf)
        target_c = img if alpha >= 1 else np.zeros((H, W, 3))
        _raster(t, project, c, light, np.array(to_rgb(col)), target_z, target_c, cull=alpha >= 1)
        if alpha < 1:
            trans.append((target_z, target_c, alpha, t))
    # visible edges of opaque parts
    for t, col, alpha in items:
        if alpha >= 1:
            _lines(_edges(t, c), project, zbuf, img, np.array(edge_rgb), bias=0.08 * 1.0)
    for tz, tc, alpha, t in trans:
        front = tz > zbuf - 1e-6
        img[front] = img[front] * (1 - alpha) + tc[front] * alpha
        tmpz = np.where(front, tz, -np.inf)
        _lines(_edges(t, c), project, np.maximum(tmpz, zbuf), img, np.array(edge_rgb) * 0.6 + 0.4, bias=0.08)
    layers.append(img)
    # downsample (anti-aliasing)
    Hs, Ws = H // ss * ss, W // ss * ss
    out = img[:Hs, :Ws].reshape(Hs // ss, ss, Ws // ss, ss, 3).mean(axis=(1, 3))
    extent = (u0, u0 + Ws / s, v1 - Hs / s, v1)

    def to_mm(p):
        q = np.atleast_2d(p)
        return np.c_[q @ right, q @ up]

    return out, extent, to_mm


def _raster(t, project, c, light, rgb, zbuf, cbuf, cull=True):
    H, W = zbuf.shape
    P = project(t.vertices)
    F = t.faces
    n = t.face_normals
    if cull:
        keep = n @ c > -1e-9
        F, n = F[keep], n[keep]
    shade = 0.42 + 0.58 * np.clip(n @ light, 0, 1)
    tri = P[F]  # (m, 3, 3)
    x0 = np.clip(np.floor(tri[:, :, 0].min(1)).astype(int), 0, W - 1)
    x1 = np.clip(np.ceil(tri[:, :, 0].max(1)).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(tri[:, :, 1].min(1)).astype(int), 0, H - 1)
    y1 = np.clip(np.ceil(tri[:, :, 1].max(1)).astype(int), 0, H - 1)
    for k in range(len(F)):
        if x1[k] < x0[k] or y1[k] < y0[k]:
            continue
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri[k]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        xs = np.arange(x0[k], x1[k] + 1) + 0.5
        ys = np.arange(y0[k], y1[k] + 1) + 0.5
        X, Y = np.meshgrid(xs, ys)
        w0 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / den
        w1 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z = w0 * az + w1 * bz + w2 * cz
        sub = zbuf[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1]
        win = inside & (z > sub)
        sub[win] = z[win]
        cbuf[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1][win] = rgb * shade[k]


def _lines(seg, project, zbuf, img, rgb, bias):
    if len(seg) == 0:
        return
    H, W = zbuf.shape
    a, b = project(seg[:, 0]), project(seg[:, 1])
    length = np.hypot(b[:, 0] - a[:, 0], b[:, 1] - a[:, 1])
    n = np.maximum(2, np.ceil(length * 1.5).astype(int))
    idx = np.repeat(np.arange(len(seg)), n)
    tt = np.concatenate([np.linspace(0, 1, k) for k in n])
    pts = a[idx] + (b[idx] - a[idx]) * tt[:, None]
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x = np.floor(pts[:, 0]).astype(int) + dx
        y = np.floor(pts[:, 1]).astype(int) + dy
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        x, y, z = x[ok], y[ok], pts[ok, 2]
        vis = z >= zbuf[y, x] - bias
        img[y[vis], x[vis]] = rgb
