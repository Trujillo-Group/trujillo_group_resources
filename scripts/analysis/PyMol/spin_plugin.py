# spin_plugin.py - spin density (alpha - beta) isosurfaces for PyMOL from a cube file.

# Adds the `SPIN` command (use `help SPIN`). Make the cube on CSF3 with m_rungen -i job.gbw --spin -s
# The default colours, okabe_orange and okabe_blue, are defined in colours.py.
# Run Style.py first (as ~/.pymolrc does): it puts this folder, and so colours.py, on the import path.

from pymol import cmd
import colours  # registers okabe_orange and okabe_blue

def SPIN(cube="spindensity.cub", level=0.005, pos="okabe_orange", neg="okabe_blue"):
    """
    DESCRIPTION

        Spin density as a pair of isosurfaces. Orange (positive) is where the unpaired
        electron sits; blue (negative) is the small beta excess that spin polarisation
        leaves on the neighbouring atoms.

    USAGE

        SPIN cube, level, pos, neg

    ARGUMENTS

        cube     = spin density cube, alpha - beta (default: spindensity.cub)
        level    = isovalue in a.u. (default: 0.005)
        pos, neg = colours of the alpha-excess and beta-excess lobes
                   (default: okabe_orange, okabe_blue)

        Load the structure yourself (load mol.xyz, mol; bns mol, grey85).
        Output goes in the group "spin" (spin_map, spin_pos, spin_neg), which is
        replaced on each call.

    EXAMPLES

        SPIN
        SPIN 001/spindensity.cub, 0.004
        SPIN spindensity.cub, 0.005, orange, blue
    """
    level = float(level)

    objects = "spin_map spin_pos spin_neg"
    cmd.delete(objects)

    cmd.load(cube, "spin_map")
    cmd.isosurface("spin_pos", "spin_map", level)
    cmd.isosurface("spin_neg", "spin_map", -level)

    cmd.color(pos, "spin_pos")
    cmd.color(neg, "spin_neg")
    cmd.set("transparency", 0.15, "spin_pos")
    cmd.set("transparency", 0.15, "spin_neg")
    cmd.set("two_sided_lighting", "on")
    cmd.disable("spin_map")
    cmd.group("spin", objects)

cmd.extend("SPIN", SPIN)
