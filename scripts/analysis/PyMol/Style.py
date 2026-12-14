# Originally created by: Rob Paton
# https://gist.github.com/bobbypaton/1cdc4784f3fc8374467bae5eb410edef
# Modified by: Kate Fieseler
# Features added by: Jonathan Di Pietro (BallnStickThickH, MOs, MOs2)

# BallnStick: creates a ball and stick representation of an object
# Add_VDW: creates a copy of an object with full-sized, transparent spheres
# Bondi VDW radii are set on each object styled with these commands

import os
import sys

from pymol import cmd
from pymol import util

# Let the plugins in this folder import colours.py. PyMOL's `run` sets __script__.
sys.path.insert(0, os.path.dirname(os.path.abspath(__script__)))

import colours  # registers the named colours

# Bondi VDW values
BONDI_VDW = {
    "Ac": 2.00, "Al": 2.00, "Am": 2.00, "Sb": 2.00, "Ar": 1.88, "As": 1.85,
    "At": 2.00, "Ba": 2.00, "Bk": 2.00, "Be": 2.00, "Bi": 2.00, "Bh": 2.00,
    "B": 2.00, "Br": 1.85, "Cd": 1.58, "Cs": 2.00, "Ca": 2.00, "Cf": 2.00,
    "C": 1.70, "Ce": 2.00, "Cl": 1.75, "Cr": 2.00, "Co": 2.00, "Cu": 1.40,
    "Cm": 2.00, "Ds": 2.00, "Db": 2.00, "Dy": 2.00, "Es": 2.00, "Er": 2.00,
    "Eu": 2.00, "Fm": 2.00, "F": 1.47, "Fr": 2.00, "Gd": 2.00, "Ga": 1.87,
    "Ge": 2.00, "Au": 1.66, "Hf": 2.00, "Hs": 2.00, "He": 1.40, "Ho": 2.00,
    "In": 1.93, "I": 1.98, "Ir": 2.00, "Fe": 2.00, "Kr": 2.02, "La": 2.00,
    "Lr": 2.00, "Pb": 2.02, "Li": 1.82, "Lu": 2.00, "Mg": 1.73, "Mn": 2.00,
    "Mt": 2.00, "Md": 2.00, "Hg": 1.55, "Mo": 2.00, "Nd": 2.00, "Ne": 1.54,
    "Np": 2.00, "Ni": 1.63, "Nb": 2.00, "N": 1.55, "No": 2.00, "Os": 2.00,
    "O": 1.52, "Pd": 1.63, "P": 1.80, "Pt": 1.72, "Pu": 2.00, "Po": 2.00,
    "K": 2.75, "Pr": 2.00, "Pm": 2.00, "Pa": 2.00, "Ra": 2.00, "Rn": 2.00,
    "Re": 2.00, "Rh": 2.00, "Rb": 2.00, "Ru": 2.00, "Rf": 2.00, "Sm": 2.00,
    "Sc": 2.00, "Sg": 2.00, "Se": 1.90, "Si": 2.10, "Ag": 1.72, "Na": 2.27,
    "Sr": 2.00, "S": 1.80, "Ta": 2.00, "Tc": 2.00, "Te": 2.06, "Tb": 2.00,
    "Tl": 1.96, "Th": 2.00, "Tm": 2.00, "Sn": 2.17, "Ti": 2.00, "W": 2.00,
    "U": 1.86, "V": 2.00, "Xe": 2.16, "Yb": 2.00, "Y": 2.00, "Zn": 1.39,
    "Zr": 2.00
}

# Set Bondi radii on a selection. Done per object, because this file loads before any molecule.
def _bondi(selection):
    cmd.alter(selection, "vdw = BONDI_VDW.get(elem.capitalize(), vdw)",
              space={"BONDI_VDW": BONDI_VDW})
    cmd.rebuild(selection)

# Thin ball-and-stick: grey C, white H, black sticks
def BallnStick(arg1):
    _bondi(arg1)
    cmd.show("sticks", arg1)
    cmd.show("spheres", arg1)
    cmd.color("gray85", f"elem C and ({arg1})")
    cmd.color("gray98", f"elem H and ({arg1})")
    cmd.color("slate", f"elem N and ({arg1})")
    cmd.set("stick_radius", 0.07, arg1)
    cmd.set("sphere_scale", 0.18, arg1)
    cmd.set("sphere_scale", 0.13, f"({arg1}) and elem H")
    cmd.set("dash_gap", 0.01, arg1)
    cmd.set("dash_radius", 0.07, arg1)
    cmd.set("stick_color", "black", arg1)
    cmd.set("dash_gap", 0.01)
    cmd.set("dash_radius", 0.035)
    cmd.hide("nonbonded", arg1)
    cmd.hide("lines", arg1)
    cmd.zoom(arg1)
    cmd.hide("labels", arg1)

# House ball-and-stick with H shown, carbons in `color` (the bns command)
def BallnStickThickH(arg1, color):
    _bondi(arg1)
    cmd.show("licorice", arg1)
    cmd.show("spheres", arg1)
    cmd.unset("stick_color", arg1)
    util.cnc(arg1)
    cmd.color(color, f"elem C and ({arg1})")
    cmd.color("slate", f"elem N and ({arg1})")
    cmd.set("stick_radius", 0.17, arg1)
    cmd.set("sphere_scale", 0.18, arg1)
    cmd.set("dash_radius", 0.07, arg1)
    cmd.set("dash_gap", 0.05)
    cmd.set("dash_radius", 0.035)
    cmd.hide("nonbonded", arg1)
    cmd.hide("everything", f"({arg1}) and elem H")
    cmd.show("spheres", f"({arg1}) and elem H")
    cmd.show("sticks", f"({arg1}) and elem H")
    cmd.set("stick_h_scale", 1)
    cmd.zoom(arg1)

# As BallnStickThickH, with H hidden
def BallnStickThick(arg1, color):
    _bondi(arg1)
    cmd.show("licorice", arg1)
    cmd.show("spheres", arg1)
    cmd.unset("stick_color", arg1)
    util.cnc(arg1)
    cmd.color(color, f"elem C and ({arg1})")
    cmd.color("slate", f"elem N and ({arg1})")
    cmd.set("stick_radius", 0.17, arg1)
    cmd.set("sphere_scale", 0.18, arg1)
    cmd.set("dash_radius", 0.07, arg1)
    cmd.set("dash_gap", 0.05)
    cmd.set("dash_radius", 0.035)
    cmd.hide("nonbonded", arg1)
    cmd.hide("everything", f"({arg1}) and elem H")
    cmd.zoom(arg1)

# bns selection [, color]: house ball-and-stick, carbons grey85 by default
def bns(selection="all", color="grey85"):
    BallnStickThickH(selection, color)

# bnsg selection: bns with gray75 carbons
def bnsg(selection="all"):
    BallnStickThickH(selection, "gray75")

# wray file [, width [, height]]: ray-trace on an opaque white background, save the PNG, then restore the background settings
def wray(filename, width=2000, height=0):
    old_bg = cmd.get("bg_rgb")
    old_opaque = cmd.get("ray_opaque_background")
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    try:
        cmd.png(filename, int(width), int(height), ray=1)
    finally:
        cmd.set("bg_rgb", old_bg)
        cmd.set("ray_opaque_background", old_opaque)

# Orbital isosurfaces at +/-0.03 (red +, blue -), half transparent so the molecule shows through
def MOs(arg1):
    namep = "pMO_" + arg1
    namen = "nMO_" + arg1
    cmd.isosurface(namep, arg1, 0.03)
    cmd.isosurface(namen, arg1, -0.03)
    cmd.color("red", namep)
    cmd.color("blue", namen)
    cmd.set("transparency", 0.5, f"{namep} {namen}")

# As MOs, drawn as mesh
def MOs2(arg1):
    namep = "pMO_" + arg1
    namen = "nMO_" + arg1
    cmd.isomesh(namep, arg1, 0.03)
    cmd.isomesh(namen, arg1, -0.03)
    cmd.color("red", namep)
    cmd.color("blue", namen)

# Copy arg1 to arg1_vdw, shown as transparent full-size VDW spheres
def Add_VDW(arg1):
    vdw_object = f"{arg1}_vdw"
    cmd.copy(vdw_object, arg1)
    _bondi(vdw_object)
    cmd.set("sphere_scale", 1, vdw_object)
    cmd.set("sphere_scale", 1, f"{vdw_object} and elem H")   # clears a smaller H scale copied from arg1
    cmd.hide("nonbonded", vdw_object)
    cmd.hide("lines", vdw_object)
    cmd.hide("sticks", vdw_object)
    cmd.show("spheres", vdw_object)
    cmd.set("sphere_transparency", 0.7, vdw_object)

# Protein cartoon with binding-site residues as sticks
def prettyProteinBindingSite(chain, binding_residues=None, ligand_resn=None):
    """
    Example:
        PyMOL> prettyProteinBindingSite chainB, binding, LIG
    """
    cmd.show("cartoon", chain)
    cmd.color("gray80", chain)

    if binding_residues:
        cmd.show("sticks", binding_residues)
        # hide nonpolar hydrogens on residues
        cmd.hide("everything", f"(hydro and ({binding_residues}) and (elem H and not (neighbor elem N+O)))")

    # Colour binding-site carbons grey, leaving the ligand's carbons alone
    if ligand_resn:
        cmd.color("gray80", f"elem C and ({chain}) and not resn {ligand_resn}")
    else:
        cmd.color("gray80", f"elem C and ({chain})")

    cmd.hide("sticks", f"({chain}) and backbone")

# House render settings: white workspace, transparent PNG background, thin black outline, low shine, CMYK
def setPretty():
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", "off")
    cmd.set("orthoscopic", 0)
    cmd.set("transparency", 0.1)
    cmd.set("dash_gap", 0)
    cmd.set("ray_trace_mode", 1)
    cmd.set("ray_trace_color", "black")
    cmd.set("ray_trace_gain", 0.1)
    cmd.set("antialias", 3)
    cmd.set("ambient", 0.5)
    cmd.set("spec_count", 5)
    cmd.set("shininess", 50)
    cmd.set("specular", 0.1)
    cmd.set("reflect", 0.1)
    cmd.space("cmyk")

cmd.extend("setPretty", setPretty)
cmd.extend("prettyProteinBindingSite", prettyProteinBindingSite)
cmd.extend("BallnStick", BallnStick)
cmd.extend("BallnStickThick", BallnStickThick)
cmd.extend("bns", bns)
cmd.extend("bnsg", bnsg)
cmd.extend("wray", wray)
cmd.extend("Add_VDW", Add_VDW)
cmd.extend("MOs", MOs)
cmd.extend("MOs2", MOs2)
