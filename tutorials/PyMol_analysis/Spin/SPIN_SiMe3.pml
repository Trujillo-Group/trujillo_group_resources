load SiMe3.xyz, mol
bns mol, grey85
run ~/bin/PyMol/spin_plugin.py
SPIN spindensity.cub, 0.005
orient mol
turn x, -70
zoom mol, 2
ray 1200, 1000
png SPIN_SiMe3.png, dpi=300
