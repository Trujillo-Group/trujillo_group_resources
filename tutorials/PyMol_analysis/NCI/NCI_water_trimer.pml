load water_trimer.xyz, mol
bns mol, grey85
run ~/bin/PyMol/nci_plugin.py
NCI func1.cub, func2.cub
orient mol
zoom mol, 1.5
ray 1200, 1000
png NCI_water_trimer.png, dpi=300
