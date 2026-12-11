# qtaim_plugin.py - QTAIM critical points for PyMOL from a Multiwfn CP property file.

# Adds the `QTAIM` command (use `help QTAIM`). Needs CPprop.txt from Multiwfn (main function 2 -> option 7, "output all").

import os
import re

from pymol import cmd

HEADER = re.compile(r"CP\s+(\d+),\s+Type\s+(\(3,[+-]\d\))")   # first line of each CP

# CP type -> (short name, colour), Multiwfn colours
TYPES = {
    "(3,-3)": ("ncp", "purple"),
    "(3,-1)": ("bcp", "orange"),
    "(3,+1)": ("rcp", "yellow"),
    "(3,+3)": ("ccp", "green"),
}

# Property that can label a BCP -> its line in CPprop.txt
PROPS = {
    "rho":   "Density of all electrons:",
    "lap":   "Laplacian of electron density:",
    "H":     "Energy density E(r) or H(r):",
    "V":     "Potential energy density V(r):",
    "G":     "Lagrangian kinetic energy G(r):",
    "ellip": "Ellipticity of electron density:",
}

# Read CPprop.txt as dicts: num, kind, pos (Angstrom), atoms and the PROPS keys.
def _read_cps(path):
    cps = []
    with open(os.path.expanduser(path)) as f:
        for line in f:
            if m := HEADER.search(line):
                cps.append({"num": int(m[1]), "kind": TYPES[m[2]][0], "atoms": ()})
            elif not cps:
                continue
            elif line.startswith(" Position (Angstrom):"):
                cps[-1]["pos"] = [float(v) for v in line.split(":")[1].split()]
            elif line.startswith(" Connected atoms:"):
                cps[-1]["atoms"] = tuple(int(n) for n in re.findall(r"(\d+)\(", line))
            else:
                for key, tag in PROPS.items():
                    if line.startswith(" " + tag):
                        cps[-1][key] = float(line.split(":")[1].split()[0])
    return cps

# Dashed atom-BCP-atom lines for BCPs between atoms that are not covalently bonded.
# These are straight segments through the BCP, not the true curved bond path.
def _noncovalent_paths(cps, mol):
    count = 0
    for cp in cps:
        if cp["kind"] != "bcp" or len(cp["atoms"]) != 2:
            continue
        a, b = (f"({mol} and index {i})" for i in cp["atoms"])
        if cmd.count_atoms(f"{a} and neighbor {b}"):
            continue
        count += 1
        for atom in (a, b):
            cmd.distance("qtaim_nc_paths", atom, f"(qtaim_bcp and name B{cp['num']})")
    if count:
        cmd.hide("labels", "qtaim_nc_paths")
        cmd.color("grey50", "qtaim_nc_paths")
        cmd.set("dash_gap", 0.15, "qtaim_nc_paths")
        cmd.set("dash_radius", 0.04, "qtaim_nc_paths")
    return count


def QTAIM(cpfile="CPprop.txt", mol="", types="bcp+rcp+ccp", label="rho", size=0.25):
    """
    DESCRIPTION

        QTAIM critical points (CPs) as spheres, with BCPs labelled.

    USAGE

        QTAIM cpfile, mol, types, label, size

    ARGUMENTS

        cpfile = Multiwfn CP property file (default: CPprop.txt)
        mol    = object holding the structure (default: the first molecule loaded)
        types  = CP types to show, joined by "+": ncp, bcp, rcp, ccp (default: bcp+rcp+ccp)
        label  = BCP value to label: rho, lap, H, V, G, ellip or none (default: rho)
        size   = CP sphere radius in Angstrom (default: 0.25, above the bns stick radius)

        CP colours: (3,-3) NCP purple, (3,-1) BCP orange, (3,+1) RCP yellow, (3,+3) CCP green.
        Each CP's labelled value is also stored in its b-factor, so CPs can be coloured
        by it afterwards, e.g.  spectrum b, blue_white_red, qtaim_bcp
        BCPs between atoms that are not covalently bonded (H-bonds, other contacts)
        get a dashed atom-BCP-atom line.
        Output goes in the group "qtaim" (qtaim_ncp, qtaim_bcp, qtaim_rcp, qtaim_ccp,
        qtaim_nc_paths), which is replaced on each call.

    EXAMPLES

        QTAIM
        QTAIM CPprop.txt, test, bcp, lap
        QTAIM CPprop.txt, , ncp+bcp+rcp+ccp, none
        QTAIM CPprop.txt, test, bcp, rho, 0.3
    """
    mol = mol or cmd.get_object_list("(polymer or organic or inorganic or solvent) and not resn PSD")[0]
    shown = {t.strip().lower() for t in types.split("+")}
    label = None if str(label).lower() in ("none", "") else label
    size = float(size)
    cps = _read_cps(cpfile)

    # BCP paths on the wrong structure would look plausible but be wrong
    missing = {a for cp in cps for a in cp["atoms"]} - {a.index for a in cmd.get_model(mol).atom}
    if missing:
        print(f"[QTAIM] atoms {sorted(missing)} not in '{mol}'; is it the structure from '{cpfile}'?")
        return

    objects = "qtaim_ncp qtaim_bcp qtaim_rcp qtaim_ccp qtaim_nc_paths"
    cmd.delete(objects)

    for cp in cps:
        if cp["kind"] in shown:
            value = cp[label] if label else 0.0
            text = f"{value:.4f}" if label and cp["kind"] == "bcp" else ""
            cmd.pseudoatom(f"qtaim_{cp['kind']}", name=f"{cp['kind'][0].upper()}{cp['num']}",
                           resi=cp["num"], b=value, vdw=1.0, pos=cp["pos"], label=text)

    for kind, colour in TYPES.values():
        name = f"qtaim_{kind}"
        if name in cmd.get_names("objects"):
            cmd.show_as("spheres", name)
            cmd.show("labels", name)
            cmd.set("sphere_scale", size, name)
            cmd.color(colour, name)
            cmd.set("label_color", "black", name)
            cmd.set("label_position", (0, size + 0.6, 2), name)

    paths = _noncovalent_paths(cps, mol) if "bcp" in shown else 0
    cmd.group("qtaim", objects)

    counts = {kind: sum(cp["kind"] == kind for cp in cps) for kind in ("ncp", "bcp", "rcp", "ccp")}
    print("[QTAIM] " + "  ".join(f"{k}={v}" for k, v in counts.items()) + f"  non-covalent BCPs={paths}")
    if counts["ncp"] - counts["bcp"] + counts["rcp"] - counts["ccp"] != 1:
        print("[QTAIM] warning: Poincare-Hopf (n - b + r - c = 1) not satisfied; some CPs may be missing")

cmd.extend("QTAIM", QTAIM)
