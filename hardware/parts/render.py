"""Small software renderer (numpy z-buffer, orthographic) for clean part and assembly pictures without a GPU.

matplotlib's 3D sorts whole polygons and draws long thin triangles in the wrong order; this rasterizes
every triangle into a depth buffer, shades it (two-sided Lambert) and draws silhouette and crease lines.

    from render import render
    img = render([(trimesh_mesh, "#e59866"), ...], elev=25, azim=-60, size=(1200, 800))
"""

import numpy as np


def _rgb(c):
    import matplotlib.colors as mc
    return np.array(mc.to_rgb(c))


def view_basis(elev, azim):
    """Camera looking at the scene from (elev, azim) degrees, matplotlib's convention."""
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])  # towards the viewer
    up0 = np.array([0.0, 0.0, 1.0])
    right = np.cross(up0, d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    return right, up, d


def render(meshes, elev=25, azim=-60, size=(1200, 800), margin=0.06, light=(0.35, -0.55, 0.85), bg=(1, 1, 1),
           lines=True, fit=None):
    W, H = size
    right, up, d = view_basis(elev, azim)
    L = np.asarray(light, float)
    L /= np.linalg.norm(L)
    allv = np.vstack([m.vertices for m, _ in meshes])
    if fit is not None:
        allv = np.asarray(fit)
    P = np.stack([allv @ right, allv @ up], 1)
    lo, hi = P.min(0), P.max(0)
    span = hi - lo
    scale = min(W * (1 - 2 * margin) / max(span[0], 1e-9), H * (1 - 2 * margin) / max(span[1], 1e-9))
    off = np.array([W / 2, H / 2]) - (lo + hi) / 2 * scale

    zbuf = np.full((H, W), -np.inf)
    img = np.ones((H, W, 3)) * np.asarray(bg)
    nbuf = np.zeros((H, W, 3))
    ids = np.full((H, W), -1, dtype=np.int32)
    for k, (mesh, col) in enumerate(meshes):
        base = _rgb(col)
        V = mesh.vertices
        sx = V @ right * scale + off[0]
        sy = H - (V @ up * scale + off[1])
        sz = V @ d
        F = mesh.faces
        N = mesh.face_normals
        shade = 0.30 + 0.70 * np.abs(N @ L)
        for fi in range(len(F)):
            i0, i1, i2 = F[fi]
            x0, x1, x2 = sx[i0], sx[i1], sx[i2]
            y0, y1, y2 = sy[i0], sy[i1], sy[i2]
            xmin = max(int(np.floor(min(x0, x1, x2))), 0)
            xmax = min(int(np.ceil(max(x0, x1, x2))), W - 1)
            ymin = max(int(np.floor(min(y0, y1, y2))), 0)
            ymax = min(int(np.ceil(max(y0, y1, y2))), H - 1)
            if xmin > xmax or ymin > ymax:
                continue
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            xs = np.arange(xmin, xmax + 1) + 0.5
            ys = np.arange(ymin, ymax + 1) + 0.5
            X, Y = np.meshgrid(xs, ys)
            w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
            w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            z = w0 * sz[i0] + w1 * sz[i1] + w2 * sz[i2]
            sub = zbuf[ymin:ymax + 1, xmin:xmax + 1]
            upd = inside & (z > sub)
            if not upd.any():
                continue
            sub[upd] = z[upd]
            img[ymin:ymax + 1, xmin:xmax + 1][upd] = base * shade[fi]
            nbuf[ymin:ymax + 1, xmin:xmax + 1][upd] = N[fi]
            ids[ymin:ymax + 1, xmin:xmax + 1][upd] = k
    if lines:
        edge = np.zeros((H, W), bool)
        fin = np.isfinite(zbuf)
        zf = np.where(fin, zbuf, -1e9)
        thr = 1.5 / scale * 3  # depth jump in mm equivalent to a few pixels
        for ax in (0, 1):
            dz = np.abs(np.diff(zf, axis=ax)) > max(thr, 0.8)
            dn = (nbuf * np.roll(nbuf, -1, axis=ax)).sum(-1)
            dn = np.delete(dn, -1, axis=ax) < 0.80
            di = np.diff(ids, axis=ax) != 0
            e = dz | (dn & np.delete(fin, -1, axis=ax)) | di
            if ax == 0:
                edge[:-1] |= e
            else:
                edge[:, :-1] |= e
        img[edge] = img[edge] * 0.35
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def save(img, path, title=None, subtitle=None):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    h, w = img.shape[:2]
    fig = plt.figure(figsize=(w / 100, h / 100 + (0.6 if title else 0)), dpi=100)
    ax = fig.add_axes([0, 0, 1, h / (h + (60 if title else 0))])
    ax.imshow(img)
    ax.set_axis_off()
    if title:
        fig.text(0.5, 1 - 0.25 / (h / 100 + 0.6), title, ha="center", va="center", fontsize=12)
    if subtitle:
        fig.text(0.5, 0.012, subtitle, ha="center", va="bottom", fontsize=9, color="0.3")
    fig.savefig(path, dpi=100)
    plt.close(fig)
