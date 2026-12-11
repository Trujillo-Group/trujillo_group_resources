load pyridine_ICF3.xyz, mol
bns mol, grey85
run ~/bin/PyMol/igmh_plugin.py
IGMH sl2r.cub, dg_inter.cub, 0.005, -0.05, 0.05, vik
orient mol
turn x, -60
turn y, 55
zoom mol, 0.5
ray 1400, 1000
png IGMH_pyridine_ICF3.png, dpi=300
