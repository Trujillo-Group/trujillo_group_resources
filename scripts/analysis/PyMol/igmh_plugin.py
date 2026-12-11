# igmh_plugin.py - IGMH interaction surface for PyMOL from Multiwfn output.

# Adds the `IGMH` command (use `help IGMH`).
# Multiwfn IGMH output (main function 20 -> 11, post-process 3):
#     sl2r.cub     = sign(lambda2)*rho
#     dg_inter.cub = delta-g(inter) between the defined fragments
# Colour maps come from CMAPS in colours.py.
# Run Style.py first (as ~/.pymolrc does): it puts this folder, and so colours.py, on the import path.

from pymol import cmd
from colours import cmap_colours

def IGMH(sl2r="sl2r.cub", dg="dg_inter.cub", isovalue=0.005, vmin=-0.05, vmax=0.05, cmap="vik", reverse=1):
    """
    DESCRIPTION

        delta-g(inter) isosurface coloured by sign(lambda2)*rho, from Multiwfn cubes.

    USAGE

        IGMH sl2r, dg, isovalue, vmin, vmax, cmap, reverse

    ARGUMENTS

        sl2r       = sign(lambda2)*rho cube file (default: sl2r.cub)
        dg         = delta-g(inter) cube file (default: dg_inter.cub)
        isovalue   = delta-g isovalue, usually 0.002-0.01 (default: 0.005)
        vmin, vmax = colour ramp range (default: -0.05, 0.05)
        cmap       = colour map from CMAPS in colours.py (default: vik)
        reverse    = flip the colour map, 1 or 0 (default: 1, blue = attractive as in NCI)

        Output goes in the group "igmh" (igmh_density, igmh_dg, igmh_surface, igmh_ramp),
        which is replaced on each call.

    EXAMPLES

        IGMH
        IGMH sl2r.cub, dg_inter.cub, 0.005
        IGMH sl2r.cub, dg_inter.cub, 0.004, -0.05, 0.05, roma
    """
    colours = cmap_colours(cmap, reverse)
    n = len(colours)

    vmin, vmax = float(vmin), float(vmax)
    levels = [vmin + i * (vmax - vmin) / (n - 1) for i in range(n)]

    objects = "igmh_density igmh_dg igmh_surface igmh_ramp"
    cmd.delete(objects)

    cmd.load(sl2r, "igmh_density")
    cmd.load(dg, "igmh_dg")

    cmd.isosurface("igmh_surface", "igmh_dg", float(isovalue))
    cmd.ramp_new("igmh_ramp", "igmh_density", levels, colours)

    cmd.set("surface_color", "igmh_ramp", "igmh_surface")
    cmd.set("transparency", 0.1, "igmh_surface")
    cmd.set("two_sided_lighting", "on")
    cmd.disable("igmh_density igmh_dg")
    cmd.group("igmh", objects)

cmd.extend("IGMH", IGMH)
