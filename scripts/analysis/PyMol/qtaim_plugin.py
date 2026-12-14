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
                cps.append({"num": int(m[1]), "kind": TYPES[m[2]][0], "atoms": (), "tag": ""})
            elif not cps:
                continue
            elif line.startswith(" Position (Angstrom):"):
                cps[-1]["pos"] = [float(v) for v in line.split(":")[1].split()]
            elif line.startswith(" Connected atoms:"):
                pairs = re.findall(r"(\d+)\(\s*(\w+)", line)   # "17(H )" -> ("17", "H")
                cps[-1]["atoms"] = tuple(int(n) for n, _ in pairs)
                cps[-1]["tag"] = "_".join(f"{el}{n}" for n, el in pairs)
            else:
                for key, tag in PROPS.items():
                    if line.startswith(" " + tag):
                        cps[-1][key] = float(line.split(":")[1].split()[0])
    return cps

# Dashed atom-BCP-atom lines for BCPs between atoms that are not covalently bonded.
# These are straight segments through the BCP, not the true curved bond path.
def _noncovalent_paths(cps, mol):
    for cp in cps:
        if not cp["nc"]:
            continue
        for i in cp["atoms"]:
            cmd.distance(cp["path"], f"({mol} and index {i})", f"({cp['obj']} and name B{cp['num']})")
        cmd.hide("labels", cp["path"])
        cmd.color("grey50", cp["path"])
        cmd.set("dash_gap", 0.15, cp["path"])
        cmd.set("dash_radius", 0.04, cp["path"])


def QTAIM(cpfile="CPprop.txt", mol="", types="bcp+rcp+ccp", label="rho", size=0.25, split=""):
    """
    DESCRIPTION

        QTAIM critical points (CPs) as spheres, with BCPs labelled.

    USAGE

        QTAIM cpfile, mol, types, label, size, split

    ARGUMENTS

        cpfile = Multiwfn CP property file (default: CPprop.txt)
        mol    = object holding the structure (default: the first molecule loaded)
        types  = CP types to show, joined by "+": ncp, bcp, rcp, ccp, or ncbcp for
                 only the BCPs of non-covalent contacts (default: bcp+rcp+ccp)
        label  = BCP value to label: rho, lap, H, V, G, ellip or none (default: rho)
        size   = CP sphere radius in Angstrom (default: 0.25, above the bns stick radius)
        split  = 1 puts each BCP in its own subgroup (e.g. qtaim_B25_H17_C4 with
                 _sphere and _path), so single BCPs can be hidden
                 (default: 1 when showing ncbcp without bcp, otherwise 0)

        CP colours: (3,-3) NCP purple, (3,-1) BCP orange, (3,+1) RCP yellow, (3,+3) CCP green.
        Each CP's labelled value is also stored in its b-factor, so CPs can be coloured
        by it afterwards, e.g.  spectrum b, blue_white_red, qtaim_bcp
        BCPs between atoms that are not covalently bonded (H-bonds, other contacts)
        get a dashed atom-BCP-atom line.
        Output goes in the group "qtaim" (qtaim_ncp, qtaim_bcp, qtaim_rcp, qtaim_ccp,
        qtaim_nc_paths); it and every object named qtaim_* are replaced on each call.

    EXAMPLES

        Arguments can be given by name; the ones left out keep their defaults,
        so only what changes needs writing.

        QTAIM                                   # CPprop.txt, first molecule, bcp+rcp+ccp, rho
        QTAIM types=ncbcp                       # only non-covalent contacts, one subgroup each
        QTAIM types=ncbcp, split=0              # same, all in one object
        QTAIM types=bcp, label=lap              # every BCP, labelled with the Laplacian
        QTAIM types=ncp+bcp+rcp+ccp, label=none # all CPs, no labels
        QTAIM size=0.3                          # bigger spheres
        QTAIM cpfile=dimer/CPprop.txt, mol=dimer, types=ncbcp
        QTAIM CPprop.txt, test, bcp, rho, 0.3   # positional form, same order as USAGE

        Fine-tuning afterwards with plain PyMOL settings:

        spectrum b, blue_white_red, qtaim_bcp   # colour BCPs by the labelled value
        set sphere_scale, 0.15, qtaim_ncp       # size of one CP type
        set label_size, -0.4, qtaim_bcp         # label size in Angstrom (positive = pixels)
        set label_font_id, 7, qtaim_bcp         # built-in fonts only, no external TTF
        set label_position, (0, 1.2, 2), qtaim_bcp   # move labels: x right, y up, z to viewer (Angstrom)
        set label_placement_offset, (0.5, 0, 0), qtaim_bcp and name B25   # move one label only
        disable qtaim_B25_H17_C4                # hide one BCP (split mode)
    """
    if not mol:
        objs = cmd.get_object_list("(polymer or organic or inorganic or solvent) and not resn PSD")
        if not objs:
            print("[QTAIM] no molecule loaded; load the structure first or pass mol")
            return
        mol = objs[0]
    shown = {t.strip().lower() for t in types.split("+")}
    unknown = shown - {kind for kind, _ in TYPES.values()} - {"ncbcp"}
    if unknown:
        print(f"[QTAIM] unknown CP types {sorted(unknown)}; use ncp, bcp, rcp, ccp, ncbcp joined by +")
        return
    keys = {k.lower(): k for k in PROPS}   # so "h" works for "H"
    label = str(label).strip().lower()
    if label in ("none", ""):
        label = None
    elif label in keys:
        label = keys[label]
    else:
        print(f"[QTAIM] unknown label '{label}'; use {', '.join(PROPS)} or none")
        return
    size = float(size)
    cps = _read_cps(cpfile)

    # BCP paths on the wrong structure would look plausible but be wrong
    missing = {a for cp in cps for a in cp["atoms"]} - {a.index for a in cmd.get_model(mol).atom}
    if missing:
        print(f"[QTAIM] atoms {sorted(missing)} not in '{mol}'; is it the structure from '{cpfile}'?")
        return

    # non-covalent BCP = its two atoms are not bonded in the structure
    for cp in cps:
        cp["nc"] = cp["kind"] == "bcp" and len(cp["atoms"]) == 2 and not cmd.count_atoms(
            "({0} and index {1}) and neighbor ({0} and index {2})".format(mol, *cp["atoms"]))

    # where each CP goes: one object per CP type, or with split one group per BCP
    if str(split) == "":
        split = "ncbcp" in shown and "bcp" not in shown   # few BCPs: worth toggling one by one
    split = str(split).lower() in ("1", "true", "yes", "on")
    for cp in cps:
        cp["drawn"] = cp["kind"] in shown or (cp["nc"] and "ncbcp" in shown)
        own = split and cp["kind"] == "bcp"
        cp["group"] = f"qtaim_B{cp['num']}_{cp['tag']}" if own else None
        cp["obj"] = f"{cp['group']}_sphere" if own else f"qtaim_{cp['kind']}"
        cp["path"] = f"{cp['group']}_path" if own else "qtaim_nc_paths"
    drawn = [cp for cp in cps if cp["drawn"]]

    cmd.delete("qtaim")
    cmd.delete("qtaim_*")

    colours = dict(TYPES.values())
    for cp in drawn:
        value = cp[label] if label else 0.0
        text = f"{value:.4f}" if label and cp["kind"] == "bcp" else ""
        cmd.pseudoatom(cp["obj"], name=f"{cp['kind'][0].upper()}{cp['num']}",
                       resi=cp["num"], b=value, vdw=1.0, pos=cp["pos"], label=text)
    for obj, kind in {cp["obj"]: cp["kind"] for cp in drawn}.items():
        cmd.show_as("spheres", obj)
        cmd.show("labels", obj)
        cmd.set("sphere_scale", size, obj)
        cmd.color(colours[kind], obj)
        cmd.set("label_color", "black", obj)
        cmd.set("label_position", (0, size + 0.6, 2), obj)

    _noncovalent_paths(drawn, mol)
    for cp in drawn:
        if cp["group"]:
            cmd.group(cp["group"], f"{cp['obj']} {cp['path']}")
    tops = [cp["group"] or cp["obj"] for cp in drawn] + ["qtaim_nc_paths"]
    cmd.group("qtaim", " ".join(dict.fromkeys(tops)))

    counts = {kind: sum(cp["kind"] == kind for cp in cps) for kind in ("ncp", "bcp", "rcp", "ccp")}
    print("[QTAIM] " + "  ".join(f"{k}={v}" for k, v in counts.items()) + f"  non-covalent BCPs={sum(cp['nc'] for cp in cps)}")
    if counts["ncp"] - counts["bcp"] + counts["rcp"] - counts["ccp"] != 1:
        print("[QTAIM] warning: Poincare-Hopf (n - b + r - c = 1) not satisfied; some CPs may be missing")

cmd.extend("QTAIM", QTAIM)
