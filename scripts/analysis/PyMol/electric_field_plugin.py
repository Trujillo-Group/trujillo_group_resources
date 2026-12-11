# electric_field_plugin.py - electric field E = -grad(V) around a molecule for PyMOL, from an ESP cube.

# Adds the `EFIELD` (arrows) and `EFIELD_lines` (field lines) commands (use `help EFIELD`, `help EFIELD_lines`).
# E comes from Ex.cub, Ey.cub and Ez.cub (cube_esp_to_field.py) when they sit next to the ESP cube,
# otherwise it is computed here from the ESP cube in the same way (central differences on the cube grid).
# Colour maps come from CMAPS in colours.py, in the same order as ESP so arrows and lines match ESP maps.
# Run Style.py first (as ~/.pymolrc does): it puts this folder, and so colours.py, on the import path.

import math
import os

from pymol import cmd
from pymol.cgo import CONE, CYLINDER
from colours import cmap_colours

BOHR = 0.529177210903       # Angstrom per bohr
AU_TO_VA = 51.4220674763    # V/Angstrom per a.u. of field
EMIN = 5e-5                 # weakest field (a.u.) drawn; below this the direction is noise

# Read a cube file as (origin, axes, shape, atoms, values) in Angstrom; values is flat, z fastest.
def _read_cube(path):
    with open(path) as f:
        f.readline(); f.readline()
        head = f.readline().split()
        natoms, origin = int(head[0]), [float(v) for v in head[1:4]]
        counts, axes = [], []
        for _ in range(3):
            p = f.readline().split()
            counts.append(int(p[0]))
            axes.append([float(v) for v in p[1:4]])
        atoms = [[float(v) for v in f.readline().split()[2:5]] for _ in range(abs(natoms))]
        if natoms < 0:
            f.readline()                    # orbital-ID line
        values = [float(v) for v in f.read().split()]
    shape = [abs(n) for n in counts]
    if len(values) != shape[0] * shape[1] * shape[2]:
        raise ValueError(f"{path}: expected {shape[0] * shape[1] * shape[2]} values, found {len(values)}")
    # Positive voxel counts mean bohr, negative mean Angstrom
    s = BOHR if counts[0] > 0 else 1.0
    scale = lambda v: [x * s for x in v]
    return scale(origin), [scale(a) for a in axes], shape, [scale(a) for a in atoms], values

# Inverse of a 3x3 matrix (rows = cube axes).
def _inverse(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return [[(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det],
            [(f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det],
            [(d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det]]

# E = -grad(V) in a.u. at grid point (i, j, k), by central differences (one-sided at the cube edge).
def _field_from_esp(values, shape, inv, i, j, k):
    nx, ny, nz = shape
    at = lambda a, b, c: values[(a * ny + b) * nz + c]
    grad = []
    for n, size in enumerate(shape):
        lo, hi = [i, j, k], [i, j, k]
        lo[n], hi[n] = max(lo[n] - 1, 0), min(hi[n] + 1, size - 1)
        grad.append((at(*hi) - at(*lo)) / (hi[n] - lo[n]))       # dV per grid step
    # dV/dr per Angstrom = inv(axes) @ grad; a.u. of field is per bohr
    return [-BOHR * sum(inv[r][c] * grad[c] for c in range(3)) for r in range(3)]

# Colour for a value between vmin and vmax, interpolated along the map.
def _colour(value, vmin, vmax, colours):
    t = min(max((value - vmin) / (vmax - vmin), 0.0), 1.0) * (len(colours) - 1)
    i = min(int(t), len(colours) - 2)
    return [a + (t - i) * (b - a) for a, b in zip(colours[i], colours[i + 1])]

# Read the ESP cube and the field (see `field` in help EFIELD). Returns (cube, efield(i, j, k), source).
def _setup(esp, field):
    esp = os.path.expanduser(esp)
    origin, axes, shape, atoms, values = _read_cube(esp)
    inv = _inverse(axes)
    cube = (origin, axes, shape, atoms, values, inv)

    if field.lower() == "auto":
        paths = [os.path.join(os.path.dirname(esp), f"E{c}.cub") for c in "xyz"]
        if not all(os.path.isfile(p) for p in paths):
            field = "esp"
    else:
        paths = [os.path.expanduser(p.strip()) for p in field.split("+")]
    if field.lower() == "esp":
        efield = lambda i, j, k: _field_from_esp(values, shape, inv, i, j, k)
        return cube, efield, f"computed from {os.path.basename(esp)}"

    components = []
    for p in paths:
        o, a, sh, _, v = _read_cube(p)
        if sh != shape or max(abs(x - y) for x, y in zip(o + sum(a, []), origin + sum(axes, []))) > 1e-4:
            raise ValueError(f"'{os.path.basename(p)}' is not on the same grid as '{os.path.basename(esp)}'")
        components.append(v)
    ex, ey, ez = components
    ny, nz = shape[1], shape[2]

    def efield(i, j, k):
        n = (i * ny + j) * nz + k
        return [ex[n], ey[n], ez[n]]
    return cube, efield, "from " + " ".join(os.path.basename(p) for p in paths)

# fun(i, j, k) at any point p (Angstrom) by trilinear interpolation; None outside the cube.
def _interpolate(p, cube, fun, cache):
    origin, axes, shape, _, _, inv = cube
    d = [p[n] - origin[n] for n in range(3)]
    f = [sum(d[r] * inv[r][c] for r in range(3)) for c in range(3)]   # grid index
    if not all(0 <= f[n] <= shape[n] - 1 for n in range(3)):
        return None
    base = [min(int(f[n]), shape[n] - 2) for n in range(3)]
    t = [f[n] - base[n] for n in range(3)]
    total = None
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                w = ((t[0] if di else 1 - t[0]) * (t[1] if dj else 1 - t[1])
                     * (t[2] if dk else 1 - t[2]))
                if w == 0.0:
                    continue
                key = (base[0] + di, base[1] + dj, base[2] + dk)
                if key not in cache:
                    cache[key] = fun(*key)
                v = [w * x for x in cache[key]]
                total = v if total is None else [a + b for a, b in zip(total, v)]
    return total

# Grid points (i, j, k, position) every spacing Angstrom, between dmin and dmax from the nearest atom.
def _shell_points(cube, spacing, dmin, dmax):
    origin, axes, shape, atoms, _, _ = cube
    step = min(math.sqrt(sum(x * x for x in a)) for a in axes)
    skip = max(round(spacing / step), 1)
    for i in range(0, shape[0], skip):
        for j in range(0, shape[1], skip):
            for k in range(0, shape[2], skip):
                p = [origin[n] + i * axes[0][n] + j * axes[1][n] + k * axes[2][n] for n in range(3)]
                d = math.sqrt(min(sum((p[n] - a[n]) ** 2 for n in range(3)) for a in atoms))
                if dmin <= d <= dmax:
                    yield i, j, k, p

# CGO cylinder and cone from p along unit vector d, the head a quarter of the length.
def _arrow(p, d, length, rgb):
    head = min(max(0.25 * length, 0.10), 0.45)
    tip = [p[n] + d[n] * length for n in range(3)]
    neck = [tip[n] - d[n] * head for n in range(3)]
    return ([CYLINDER, *p, *neck, 0.035, *rgb, *rgb]
            + [CONE, *neck, *tip, 0.10, 0.0, *rgb, *rgb, 1.0, 0.0])

# Follow the field line from seed along sign*E with midpoint (RK2) steps.
# Returns [(point, |E| in a.u.), ...] starting at seed.
def _trace(seed, sign, cube, efield, cache, step, length, rstop):
    atoms = cube[3]
    line, p, u_old = [], seed, None
    for _ in range(int(length / step)):
        e1 = _interpolate(p, cube, efield, cache)
        m1 = e1 and math.sqrt(sum(x * x for x in e1))
        if not m1 or m1 < EMIN:
            break
        line.append((p, m1))
        mid = [p[n] + 0.5 * step * sign * e1[n] / m1 for n in range(3)]
        e2 = _interpolate(mid, cube, efield, cache)
        m2 = e2 and math.sqrt(sum(x * x for x in e2))
        if not m2:
            break
        u = [sign * e2[n] / m2 for n in range(3)]
        if u_old and sum(a * b for a, b in zip(u, u_old)) < 0.7:
            break                                   # sharp turn: near a field null
        u_old = u
        p = [p[n] + step * u[n] for n in range(3)]
        if min(sum((p[n] - a[n]) ** 2 for n in range(3)) for a in atoms) < rstop * rstop:
            break                                   # ends on a nucleus
    return line


def EFIELD(esp="totesp.cub", spacing=1.2, dmin=2.0, dmax=3.0, vmin=-0.02, vmax=0.02,
           cmap="roma", scale=20, labels=0, field="auto", reverse=0):
    """
    DESCRIPTION

        The electric field E = -grad(V) as arrows on a coarse grid around the molecule.
        Each arrow points along E, its length grows with |E|, and it is coloured by the
        ESP at its origin.

    USAGE

        EFIELD esp, spacing, dmin, dmax, vmin, vmax, cmap, scale, labels, field, reverse

    ARGUMENTS

        esp        = Multiwfn ESP cube, e.g. totesp.cub from  m_rungen --esp (default: totesp.cub)
        spacing    = distance between arrows in Angstrom, rounded to whole cube grid steps (default: 1.2)
        dmin       = drop points closer than this to any atom, Angstrom (default: 2.0)
        dmax       = drop points further than this from every atom, Angstrom (default: 3.0)
        vmin, vmax = ESP (a.u.) at the two ends of the colour ramp (default: -0.02, 0.02)
        cmap       = colour map from CMAPS in colours.py (default: roma, as ESP)
        scale      = arrow length per field strength, Angstrom per a.u.; lengths are kept
                     between 0.5 and 2.5 Angstrom (default: 20)
        labels     = label every Nth arrow with |E| in V/Angstrom; 0 = no labels (default: 0)
        field      = where E comes from (default: auto):
                         auto  Ex.cub, Ey.cub, Ez.cub next to the ESP cube if all three exist,
                               else computed from the ESP cube
                         esp   always computed from the ESP cube
                         Ex.cub+Ey.cub+Ez.cub   these three field cubes
                     Both routes agree to within cube rounding, except at the outermost grid points.
        reverse    = flip the colour map, 1 or 0 (default: 0)

        Load the structure yourself, from the same single point as the cube, so the arrows
        line up (load job.xyz, mol; bns mol, grey85).
        Output goes in the group "efield" (efield_arrows, efield_labels), which is replaced
        on each call.

    EXAMPLES

        EFIELD
        EFIELD totesp.cub, 1.0
        EFIELD totesp.cub, 1.5, 1.7, 4.5, -0.03, 0.03, vik
        EFIELD totesp.cub, labels=10
        EFIELD totesp.cub, field=run1/Ex.cub+run1/Ey.cub+run1/Ez.cub
    """
    spacing, dmin, dmax = float(spacing), float(dmin), float(dmax)
    vmin, vmax, scale, labels = float(vmin), float(vmax), float(scale), int(labels)
    colours = cmap_colours(cmap, reverse)
    cube, efield, source = _setup(esp, field)

    values, (_, ny, nz) = cube[4], cube[2]
    arrows = []                                     # (origin, E, |E|, ESP)
    for i, j, k, p in _shell_points(cube, spacing, dmin, dmax):
        e = efield(i, j, k)
        m = math.sqrt(sum(x * x for x in e))
        if m > EMIN:
            arrows.append((p, e, m, values[(i * ny + j) * nz + k]))
    if not arrows:
        print("[EFIELD] no arrows kept; try a smaller dmin, larger dmax or smaller spacing")
        return

    objects = "efield_arrows efield_labels"
    cmd.delete(objects)

    cgo = []
    for n, (p, e, m, v) in enumerate(arrows):
        length = min(max(scale * m, 0.5), 2.5)
        u = [x / m for x in e]
        cgo += _arrow(p, u, length, _colour(v, vmin, vmax, colours))
        if labels and n % labels == 0:
            cmd.pseudoatom("efield_labels", name=f"E{n}", label=f"{m * AU_TO_VA:.2f}",
                           pos=[p[c] + u[c] * (length + 0.15) for c in range(3)])
    cmd.load_cgo(cgo, "efield_arrows")
    if labels:
        cmd.hide("everything", "efield_labels")
        cmd.show("labels", "efield_labels")
        cmd.set("label_color", "black", "efield_labels")
    cmd.group("efield", objects)

    strengths = [a[2] * AU_TO_VA for a in arrows]
    print(f"[EFIELD] {len(arrows)} arrows, |E| = {min(strengths):.2f}-{max(strengths):.2f} V/A, field {source}")


def EFIELD_lines(esp="totesp.cub", spacing=1.55, dmin=2.0, dmax=3.0, length=4.0,
                 emin="", emax="", cmap="", field="auto", colour="esp",
                 vmin=-0.02, vmax=0.02, reverse=0):
    """
    DESCRIPTION

        Electric field lines: curves that follow E = -grad(V), started from seed points in
        a shell around the molecule and traced both ways. Lines run from positive towards
        negative ESP, with a small cone halfway along pointing along E. Colour shows the
        ESP along the line (matching EFIELD and ESP), or |E| on a log scale (colour=field).

    USAGE

        EFIELD_lines esp, spacing, dmin, dmax, length, emin, emax, cmap, field, colour, vmin, vmax, reverse

    ARGUMENTS

        esp        = Multiwfn ESP cube (default: totesp.cub)
        spacing    = distance between seed points in Angstrom; smaller gives more lines (default: 1.55)
        dmin       = seeds no closer than this to any atom, Angstrom (default: 2.0)
        dmax       = seeds no further than this from every atom, Angstrom (default: 3.0)
        length     = longest distance traced each way from a seed, Angstrom; lines also stop
                     at a nucleus or the cube edge (default: 4.0)
        emin, emax = for colour=field: |E| (V/Angstrom) at the two ends of the colour scale
                     (default: 5th-95th percentile along the lines)
        cmap       = colour map from CMAPS in colours.py
                     (default: roma for colour=esp; batlow for colour=field, light = weak)
        field      = where E comes from: auto, esp or Ex.cub+Ey.cub+Ez.cub (see help EFIELD)
        colour     = esp = colour by the ESP; field = colour by |E| (default: esp)
        vmin, vmax = ESP (a.u.) at the two ends of the colour ramp for colour=esp (default: -0.02, 0.02)
        reverse    = flip the colour map, 1 or 0 (default: 0)

        Load the structure yourself, from the same single point as the cube.
        Output goes in the group "efield" (efield_lines), which is replaced on each call;
        EFIELD arrows in the same group are kept.

    EXAMPLES

        EFIELD_lines
        EFIELD_lines totesp.cub, 1.5
        EFIELD_lines totesp.cub, 2.0, 2.0, 3.0, 6.0
        EFIELD_lines totesp.cub, colour=field, emin=0.05, emax=5
        EFIELD_lines totesp.cub, vmin=-0.03, vmax=0.03
    """
    spacing, dmin, dmax, length = float(spacing), float(dmin), float(dmax), float(length)
    vmin, vmax = float(vmin), float(vmax)
    colour = colour.lower()
    if colour not in ("esp", "field"):
        raise ValueError(f"colour must be esp or field, not '{colour}'")
    colours = cmap_colours(cmap or ("batlow" if colour == "field" else "roma"), reverse)
    cube, efield, source = _setup(esp, field)

    # Trace from each seed both ways. A seed is skipped when an earlier line already
    # passed through its neighbourhood, so lines do not pile up.
    step, cell, cache = 0.1, spacing / 2, {}
    visited, lines = set(), []
    for _, _, _, seed in _shell_points(cube, spacing, dmin, dmax):
        if tuple(int(x // cell) for x in seed) in visited:
            continue
        back = _trace(seed, -1, cube, efield, cache, step, length, 0.8)
        fwd = _trace(seed, 1, cube, efield, cache, step, length, 0.8)
        line = back[::-1] + fwd[1:]
        if len(line) < 5:
            continue
        lines.append(line)
        visited.update(tuple(int(x // cell) for x in q) for q, _ in line)
    if not lines:
        print("[EFIELD] no field lines; try a smaller dmin, larger dmax or smaller spacing")
        return

    if colour == "esp":
        values, ny, nz = cube[4], cube[2][1], cube[2][2]
        esp_at = lambda i, j, k: [values[(i * ny + j) * nz + k]]
        esp_cache = {}

        def paint(p, m):
            v = _interpolate(p, cube, esp_at, esp_cache)
            return _colour(v[0] if v else 0.0, vmin, vmax, colours)
    else:
        # Default range: 5th to 95th percentile of |E| along the lines, so the steep rise
        # next to the nuclei does not take up the whole scale
        strengths = sorted(m * AU_TO_VA for line in lines for _, m in line)
        lo = float(emin) if emin else strengths[len(strengths) // 20]
        hi = float(emax) if emax else strengths[-1 - len(strengths) // 20]
        log_lo, log_hi = math.log10(lo), math.log10(max(hi, lo * 1.0001))
        paint = lambda p, m: _colour(math.log10(max(m * AU_TO_VA, 1e-12)), log_lo, log_hi, colours)

    cgo = []
    for line in lines:
        rgb = [paint(p, m) for p, m in line]
        for (p, _), (q, _), c1, c2 in zip(line, line[1:], rgb, rgb[1:]):
            cgo += [CYLINDER, *p, *q, 0.035, *c1, *c2]
        # Direction marker halfway along, pointing along E
        h = len(line) // 2
        (p, _), (q, _) = line[h - 1], line[h + 1]
        d = [q[n] - p[n] for n in range(3)]
        dl = math.sqrt(sum(x * x for x in d)) or 1.0
        tip = [line[h][0][n] + 0.15 * d[n] / dl for n in range(3)]
        tail = [line[h][0][n] - 0.15 * d[n] / dl for n in range(3)]
        cgo += [CONE, *tail, *tip, 0.09, 0.0, *rgb[h], *rgb[h], 1.0, 0.0]

    cmd.delete("efield_lines")
    cmd.load_cgo(cgo, "efield_lines")
    cmd.group("efield", "efield_lines")
    print(f"[EFIELD] {len(lines)} field lines, field {source}")

cmd.extend("EFIELD", EFIELD)
cmd.extend("EFIELD_lines", EFIELD_lines)
