load salicylaldehyde.xyz, mol
bns mol, grey85
run ~/bin/PyMol/qtaim_plugin.py
QTAIM CPprop.txt, mol, bcp+rcp, rho
orient mol
zoom mol, 1.5
ray 1400, 1100
png QTAIM_salicylaldehyde.png, dpi=300
