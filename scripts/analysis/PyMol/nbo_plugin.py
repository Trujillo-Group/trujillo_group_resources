# nbo_plugin.py - NBO second-order perturbation (E2) donor -> acceptor arrows for PyMOL.

# Adds the `NBO_E2` command (use `help NBO_E2`). Reads the E2PERT table of an ORCA or Gaussian NBO output.
# NBO/NLMO orbital lobes: convert the PLOT files (nbo.31 + nbo.37) to cubes in Multiwfn and draw them with MOs (Style.py).

import os
import re

from pymol import cmd
from pymol.cgo import CONE, CYLINDER

# A row of the E2 table (names differ from the other plugins, which share PyMOL's namespace)
E2_ROW = re.compile(r"^\s*(\d+)\.\s+(.+?)\s+(\d+)\.\s+(.+?)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$")
ATOM = re.compile(r"[A-Z][a-z]?\s*(\d+)")     # an atom such as "O 3" in an NBO label
LP_RGB = [0x2A / 255, 0x78 / 255, 0xD6 / 255]  # blue arrows: lone-pair donors
BD_RGB = [0xEB / 255, 0x68 / 255, 0x34 / 255]  # orange arrows: bond and other donors

# Atom numbers in an NBO label, e.g. "BD ( 1) P 8 - O 9" -> [8, 9].
def _atoms(label):
    return [int(a) for a in ATOM.findall(label.split(")", 1)[-1])]

# Read one E2 table of the output (default the last) as dicts: donor, acceptor, datoms, aatoms, lp, e2.
def _read_e2(path, table=-1):
    tables, inside = [], False
    with open(os.path.expanduser(path)) as f:
        for line in f:
            if "SECOND ORDER PERTURBATION THEORY ANALYSIS" in line:
                tables.append([])
                inside = True
            elif "NATURAL BOND ORBITALS" in line or "NBO analysis completed" in line:
                inside = False
            elif inside and (m := E2_ROW.match(line)):
                donor, acceptor = m[2].strip(), m[4].strip()
                tables[-1].append({"donor": f"{m[1]}. {donor}", "acceptor": f"{m[3]}. {acceptor}",
                                   "datoms": _atoms(donor), "aatoms": _atoms(acceptor),
                                   "lp": donor.startswith("LP"), "e2": float(m[5])})
    return tables[table] if tables else []

# Sum lone pairs on the same atom that donate into the same acceptor (n(O) = LP1 + LP2 + LP3).
def _sum_lone_pairs(rows):
    summed = {}
    for r in rows:
        key = (tuple(r["datoms"]) if r["lp"] else r["donor"], r["acceptor"])
        if key in summed:
            summed[key]["e2"] += r["e2"]
            summed[key]["donor"] = f"LP (sum) atom {r['datoms'][0]}"
        else:
            summed[key] = dict(r)
    return list(summed.values())

# Mean position of some atoms (by index) of an object.
def _centroid(mol, atoms):
    xyz = cmd.get_coords(f"{mol} and index {'+'.join(map(str, atoms))}")
    return list(xyz.mean(axis=0))

# CGO cylinder and cone from p to q, the cone taking the last 30 % (at most 0.35 A).
def _e2_arrow(p, q, radius, rgb):
    d = [b - a for a, b in zip(p, q)]
    length = sum(v * v for v in d) ** 0.5
    head = min(0.35, 0.3 * length)
    base = [b - v * head / length for b, v in zip(q, d)]
    return ([CYLINDER, *p, *base, radius, *rgb, *rgb]
            + [CONE, *base, *q, 2.2 * radius, 0.0, *rgb, *rgb, 1.0, 0.0])


def NBO_E2(out, mol="", atoms="", cutoff=5.0, top=10, spin=""):
    """
    DESCRIPTION

        Each donor -> acceptor interaction as an arrow from the donor NBO's atom centroid
        to the acceptor NBO's atom centroid, its radius scaled by E(2) and labelled with
        E(2) in kcal/mol. Lone pairs on the same atom donating into the same acceptor are
        summed (n(O) = LP1 + LP2 + LP3).

    USAGE

        NBO_E2 out, mol, atoms, cutoff, top, spin

    ARGUMENTS

        out    = ORCA or Gaussian output containing the NBO E2PERT table
        mol    = object holding the structure (default: the first molecule loaded)
        atoms  = keep interactions whose donor and acceptor together involve all of these
                 atom numbers, joined by "+" (default: all)
        cutoff = smallest E(2) to draw, kcal/mol (default: 5.0)
        top    = maximum number of interactions to draw (default: 10)
        spin   = alpha or beta for open shell (default: the last table, i.e. beta)

        Arrows are blue for lone-pair donors and orange for bond and other donors.
        Atom numbers match PyMOL "index" for xyz files.
        Output goes in the group "nbo_e2" (nbo_e2_arrows, nbo_e2_labels), which is
        replaced on each call.

    EXAMPLES

        NBO_E2 job.out
        NBO_E2 job.out, ts2, 8+9, 5.0, 10
        NBO_E2 radical.out, mol, , 5.0, 10, alpha
    """
    mol = mol or cmd.get_object_list("(polymer or organic or inorganic or solvent) and not resn PSD")[0]
    keep = {int(a) for a in (atoms or "").split("+") if a.strip()}
    # Open-shell outputs print the alpha table first, then beta
    table = 0 if (spin or "").strip().lower() == "alpha" else -1

    rows = [r for r in _sum_lone_pairs(_read_e2(out, table))
            if r["e2"] >= float(cutoff) and r["datoms"] and r["aatoms"]
            and keep <= set(r["datoms"] + r["aatoms"])]
    rows = sorted(rows, key=lambda r: -r["e2"])[:int(top)]

    # A centroid over the wrong atoms would draw a plausible but wrong arrow
    missing = {a for r in rows for a in r["datoms"] + r["aatoms"]} - {a.index for a in cmd.get_model(mol).atom}
    if missing:
        print(f"[NBO] atoms {sorted(missing)} not in '{mol}'; is it the structure from '{out}'?")
        return

    objects = "nbo_e2_arrows nbo_e2_labels"
    cmd.delete(objects)

    acceptors = [r["acceptor"] for r in rows]
    cgo = []
    for n, r in enumerate(rows):
        p, q = _centroid(mol, r["datoms"]), _centroid(mol, r["aatoms"])
        if sum((a - b) ** 2 for a, b in zip(p, q)) < 0.01:
            print(f"[NBO] skipped (same centre)  {r['donor']} -> {r['acceptor']}")
            continue
        radius = min(0.03 + 0.0015 * r["e2"], 0.18)
        cgo += _e2_arrow(p, q, radius, LP_RGB if r["lp"] else BD_RGB)
        # Label near whichever end is unique to this arrow, so shared ends stay readable
        f = 0.7 if acceptors.count(r["acceptor"]) == 1 else 0.3
        cmd.pseudoatom("nbo_e2_labels", name=f"E{n}", label=f"{r['e2']:.1f}",
                       pos=[a + f * (b - a) for a, b in zip(p, q)])
        print(f"[NBO] {r['donor']:<28} -> {r['acceptor']:<28} {r['e2']:7.2f} kcal/mol")

    if cgo:
        cmd.load_cgo(cgo, "nbo_e2_arrows")
        cmd.hide("everything", "nbo_e2_labels")
        cmd.show("labels", "nbo_e2_labels")
        cmd.set("label_color", "black", "nbo_e2_labels")
        cmd.group("nbo_e2", objects)
    print(f"[NBO] {len(rows)} interactions with E(2) >= {cutoff} kcal/mol")

cmd.extend("NBO_E2", NBO_E2)
