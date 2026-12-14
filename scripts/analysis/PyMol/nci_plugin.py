# nci_plugin.py - NCI isosurface for PyMOL from Multiwfn cube files.

# Adds the `NCI` command: the RDG isosurface coloured by sign(lambda2)*rho. Use `help NCI` for arguments.
# Needs two cubes on the same grid (defaults func1.cub, func2.cub) and a colour map named in CMAPS (colours.py).
# Run Style.py first (as ~/.pymolrc does): it puts this folder, and so colours.py, on the import path.

from pymol import cmd
from colours import cmap_colours

def NCI(func1="func1.cub", func2="func2.cub", isovalue=0.5, vmin=-0.04, vmax=0.04, cmap="roma", reverse=1, double=0):
    """
    DESCRIPTION

        NCI isosurface (RDG) coloured by sign(lambda2)*rho, from Multiwfn cubes.

    USAGE

        NCI func1, func2, isovalue, vmin, vmax, cmap, reverse, double

    ARGUMENTS

        func1      = sign(lambda2)*rho cube file (default: func1.cub)
        func2      = RDG cube file (default: func2.cub)
        isovalue   = RDG isovalue (default: 0.5)
        vmin, vmax = colour ramp range (default: -0.04, 0.04)
        cmap       = colour map from CMAPS in colours.py (default: roma)
        reverse    = flip the colour map, 1 or 0 (default: 1)
        double     = times to halve the RDG grid spacing (map_double) for a smoother
                     surface from a coarse cube; each time is 8x the memory (default: 0)

        The usual NCI colours are blue at vmin (strong attraction, H-bonds), green near 0
        (weak vdW) and red at vmax (steric repulsion). roma runs red to blue, so the
        default reverse = 1 gives that order, perceptually uniform and colour-blind safe.

        Output goes in the group "nci" (nci_density, nci_rdg, nci_surface, nci_ramp),
        which is replaced on each call.

    EXAMPLES

        NCI
        NCI func1.cub, func2.cub, 0.5, -0.04, 0.04, roma
        NCI func1.cub, func2.cub, cmap=vik
        NCI func1.cub, func2.cub, double=1
    """
    colours = cmap_colours(cmap, reverse)
    n = len(colours)

    vmin, vmax = float(vmin), float(vmax)
    levels = [vmin + i * (vmax - vmin) / (n - 1) for i in range(n)]

    objects = "nci_density nci_rdg nci_surface nci_ramp"
    cmd.delete(objects)

    cmd.load(func1, "nci_density")
    cmd.load(func2, "nci_rdg")
    for _ in range(int(double)):
        cmd.map_double("nci_rdg")

    cmd.isosurface("nci_surface", "nci_rdg", float(isovalue))
    cmd.ramp_new("nci_ramp", "nci_density", levels, colours)

    cmd.set("surface_color", "nci_ramp", "nci_surface")
    cmd.set("transparency", 0.1, "nci_surface")
    cmd.set("two_sided_lighting", "on")
    cmd.disable("nci_density nci_rdg")
    cmd.group("nci", objects)

cmd.extend("NCI", NCI)
