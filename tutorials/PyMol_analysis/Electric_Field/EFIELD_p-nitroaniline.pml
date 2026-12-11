load p-nitroaniline.xyz, mol
bns mol, grey85
run ~/bin/PyMol/electric_field_plugin.py
orient mol
zoom mol, 3.5

EFIELD totesp.cub
ray 1400, 1000
png EFIELD_arrows.png, dpi=300

delete efield
EFIELD_lines totesp.cub
ray 1400, 1000
png EFIELD_lines.png, dpi=300
