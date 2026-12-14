# ibo_plugin.py - intrinsic bond orbital (IBO) isosurfaces for PyMOL from cube files.

# Adds the `IBO` command (use `help IBO`). Make the cubes on CSF3 with m_rungen -i job.loc --ibo 52,54 -s
# Several jobs (e.g. IRC frames) load as states of one object.

import glob
import os

from pymol import cmd

# +1 if the positive lobe holds more |psi|^2 than the negative one, else -1.
def _dominant_sign(cube):
    with open(cube) as f:
        f.readline(); f.readline()
        natoms = int(f.readline().split()[0])
        # 3 axis lines and the atoms, plus the orbital-ID line when natoms < 0
        for _ in range(3 + abs(natoms) + (natoms < 0)):
            f.readline()
        total = sum(x * abs(x) for line in f for x in map(float, line.split()))
    return 1 if total >= 0 else -1


def IBO(ibo, folder="", level=0.05, pos="red", neg="blue"):
    """
    DESCRIPTION

        An IBO as a pair of isosurfaces. Orbital phase is arbitrary, so the lobe holding
        more of the orbital is always drawn in the pos colour.

    USAGE

        IBO ibo, folder, level, pos, neg

    ARGUMENTS

        ibo      = the ORCA MO number given to m_rungen --ibo (b27 for beta 27); for several
                   frames, one number per frame joined by + (e.g. 16+16+18+26)
        folder   = folder with the <job>_ibo_<MO>.cub cubes (default: current folder)
        level    = isovalue in a.u. (default: 0.05)
        pos, neg = colours of the larger and smaller lobe (default: red, blue as in MOs)

        Each job in folder (in name order) is one frame and loads as one state. One MO
        number is used for every job that has it. The same orbital can have a different
        number in each frame, so give one number per job to follow it along a path.
        Keep <job>.xyz next to each cube and it is loaded as ibo_mol, else load the
        structure yourself. Output goes in the group "ibo" (ibo_mol, ibo_map, ibo_pos,
        ibo_neg), which is replaced on each call.

    EXAMPLES

        IBO 54
        IBO 54, ibo, 0.04, orange, blue
        IBO 16+16+18+26+27+27+27, frames
    """
    level, folder = float(level), os.path.expanduser(folder or "")
    mos = str(ibo).split("+")
    jobs = sorted({f.rsplit("_ibo_", 1)[0] for f in glob.glob(os.path.join(folder, "*_ibo_*.cub"))})
    if len(mos) == 1:
        files = sorted(glob.glob(os.path.join(folder, f"*_ibo_{mos[0]}.cub")))
    elif len(mos) == len(jobs):
        files = [f"{job}_ibo_{mo}.cub" for job, mo in zip(jobs, mos)]
    else:
        print(f"[IBO] {len(mos)} MO numbers for {len(jobs)} jobs in '{folder or '.'}'")
        return
    if not files:
        print(f"[IBO] no cubes for '{ibo}' in '{folder or '.'}'")
        return

    objects = "ibo_mol ibo_map ibo_pos ibo_neg"
    cmd.delete(objects)

    for state, path in enumerate(files, 1):
        xyz = path.rsplit("_ibo_", 1)[0] + ".xyz"
        if os.path.isfile(xyz):
            cmd.load(xyz, "ibo_mol", state=state)
        sign = _dominant_sign(path)
        cmd.load(path, "ibo_map", state=state)
        cmd.isosurface("ibo_pos", "ibo_map", sign * level, state=state, source_state=state)
        cmd.isosurface("ibo_neg", "ibo_map", -sign * level, state=state, source_state=state)

    cmd.color(pos, "ibo_pos")
    cmd.color(neg, "ibo_neg")
    cmd.set("transparency", 0.5, "ibo_pos ibo_neg")
    cmd.disable("ibo_map")
    cmd.group("ibo", objects)

cmd.extend("IBO", IBO)
