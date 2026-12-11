load menshutkin_TS_path.xyz, mol
bns mol, grey85
unbond mol and index 1, mol and index 2
unbond mol and index 2, mol and index 3
distance ts_nc, mol and index 1, mol and index 2
distance ts_ccl, mol and index 2, mol and index 3
hide labels
set dash_color, grey40
run ~/bin/PyMol/electric_field_plugin.py
orient mol
zoom mol, 4
EFIELD_lines totesp.cub
ray 1400, 1000
png EFIELD_menshutkin_TS.png, dpi=300
