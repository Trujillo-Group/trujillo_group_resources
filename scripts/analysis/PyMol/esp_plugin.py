# esp_plugin.py - ESP on the density isosurface, with labelled extrema, from Multiwfn cube files.

# Adds the `ESP` command (use `help ESP`). Needs the density and ESP cubes and, optionally, the Multiwfn surfanalysis.txt.
# Colour maps come from CMAPS in colours.py.
# Run Style.py first (as ~/.pymolrc does): it puts this folder, and so colours.py, on the import path.

import os
import re

from pymol import cmd
from colours import cmap_colours

ROW = re.compile(r"^\s*\*?\s*\d+\s+")   # a numbered row in surfanalysis.txt
ISO = 0.001                             # density isovalue of the surface
LABEL_OFFSET = 0.6                      # distance between marker and label

# Return the data values of a cube file as a flat list.
def _cube_values(path):
    with open(path) as f:
        lines = f.readlines()
    natoms = int(lines[2].split()[0])
    # A negative atom count means one extra line (orbital IDs) before the data
    return [float(v) for line in lines[6 + abs(natoms) + (natoms < 0):] for v in line.split()]

# Return (min, max) of the ESP on the density = ISO surface, from grid points within 30 % of ISO.
# The whole-cube range would be set by the huge values at the nuclei.
def _surface_range(dens, esp):
    rho, pot = _cube_values(dens), _cube_values(esp)
    if len(rho) != len(pot):
        raise ValueError("density and ESP cubes are on different grids; give vmin and vmax")
    values = [v for r, v in zip(rho, pot) if 0.7 * ISO <= r <= 1.3 * ISO]
    return min(values), max(values)

# Read the extrema of one block of surfanalysis.txt as (number, value, x, y, z).
def _rows(lines):
    rows = []
    for line in lines:
        if not ROW.match(line):
            continue
        parts = line.replace("*", " ").split()
        if len(parts) < 5:
            continue
        try:
            rows.append((int(parts[0]), float(parts[1]), *map(float, parts[-3:])))
        except ValueError:
            pass
    return rows

# Return (minima, maxima) of surfanalysis.txt.
def _read_extrema(path):
    with open(path) as f:
        lines = f.readlines()
    split = next((i for i, line in enumerate(lines)
                  if "Number of surface maxima:" in line), None)
    if split is None:
        return [], []
    return _rows(lines[:split]), _rows(lines[split:])

# Turn the user's argument into a number of extrema; "all" or empty means every one.
def _count(arg):
    arg = str(arg).strip().lower()
    return None if arg in ("all", "") else int(arg)

# Put each extremum in its own object (a sphere and a signed label), grouped in esp_min / esp_max,
# so single extrema can be hidden.
def _mark(extrema, kind, colour):
    names = []
    for num, value, x, y, z in extrema:
        obj = f"esp_{kind}{num}"
        cmd.pseudoatom(obj, name="pt", pos=[x, y, z])
        cmd.pseudoatom(obj, name="lb", label=f"{value:+.4f}",
                       pos=[x + LABEL_OFFSET, y + LABEL_OFFSET, z + LABEL_OFFSET])
        cmd.hide("everything", obj)
        cmd.show("spheres", f"{obj} and name pt")
        cmd.show("labels", f"{obj} and name lb")
        cmd.set("sphere_scale", 0.2, obj)
        cmd.color(colour, obj)
        cmd.set("label_color", "black", obj)
        names.append(obj)
    if names:
        cmd.group(f"esp_{kind}", " ".join(names))

def ESP(dens="density.cub", esp="totesp.cub", surfanalysis="surfanalysis.txt",
        num_highest="all", num_lowest="all", cmap="roma", vmin="", vmax="", reverse=0):
    """
    DESCRIPTION

        ESP mapped on the density = 0.001 isosurface, with labelled surface extrema, from Multiwfn files.

    USAGE

        ESP dens, esp, surfanalysis, num_highest, num_lowest, cmap, vmin, vmax, reverse

    ARGUMENTS

        dens         = density cube file (default: density.cub)
        esp          = ESP cube file (default: totesp.cub)
        surfanalysis = Multiwfn surface extrema file, or none (default: surfanalysis.txt)
        num_highest  = number of highest maxima to label, or all (default: all)
        num_lowest   = number of lowest minima to label, or all (default: all)
        cmap         = colour map from CMAPS in colours.py (default: roma, red = negative)
        vmin, vmax   = fixed ramp range in a.u., so several maps share one scale
                       (default: the extrema, else the ESP range on the surface)
        reverse      = flip the colour map, 1 or 0 (default: 0)

        Minima and maxima are ranked separately, because a minimum can have a positive ESP.
        Output goes in the group "esp" (esp_density, esp_map, esp_ramp, esp_surface and the
        subgroups esp_min, esp_max), which is replaced on each call. Each extremum is its own
        object, e.g. esp_min3 (number as in surfanalysis.txt), so single ones can be hidden.

    EXAMPLES

        ESP
        ESP density.cub, totesp.cub, surfanalysis.txt
        ESP density.cub, totesp.cub, surfanalysis.txt, 3, 3, vik
        ESP density.cub, totesp.cub, none, cmap=roma, vmin=-0.08, vmax=0.08
    """
    colours = cmap_colours(cmap, reverse)

    # Surface extrema (optional)
    minima, maxima = [], []
    if str(surfanalysis).lower() in ("none", ""):
        pass
    elif os.path.isfile(surfanalysis):
        minima, maxima = _read_extrema(surfanalysis)
    else:
        print(f"[ESP] '{surfanalysis}' not found, extrema skipped")

    # Ramp range: given, else from the extrema, else from the ESP on the surface
    values = [e[1] for e in minima + maxima]
    if vmin and vmax:
        lo, hi = float(vmin), float(vmax)
    elif values:
        lo, hi = min(values), max(values)
    else:
        lo, hi = _surface_range(dens, esp)
    step = ((hi - lo) or 1e-12) / (len(colours) - 1)
    levels = [lo + i * step for i in range(len(colours))]

    objects = "esp_density esp_map esp_ramp esp_surface esp_min esp_max"
    cmd.delete("esp " + objects + " esp_min* esp_max*")

    cmd.load(dens, "esp_density")
    cmd.load(esp, "esp_map")

    cmd.ramp_new("esp_ramp", "esp_map", levels, colours)
    cmd.isosurface("esp_surface", "esp_density", ISO)
    cmd.set("transparency", 0.4, "esp_surface")
    cmd.set("surface_color", "esp_ramp", "esp_surface")
    cmd.set("surface_ramp_above_mode", 0, "esp_surface")

    lowest = sorted(minima, key=lambda e: e[1])[:_count(num_lowest)]
    highest = sorted(maxima, key=lambda e: -e[1])[:_count(num_highest)]
    _mark(lowest, "min", "blue")
    _mark(highest, "max", "black")

    cmd.disable("esp_density esp_map")
    cmd.group("esp", objects)
    print(f"[ESP] ramp {lo:.5g} -> {hi:.5g}, {len(minima)} minima, {len(maxima)} maxima")

cmd.extend("ESP", ESP)
