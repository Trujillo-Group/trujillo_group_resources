load water_dimer.xyz, mol
bns mol, grey85
run ~/bin/PyMol/nbo_plugin.py
NBO_E2 water_dimer_NBO.out, mol, , 5.0, 5
# NBO lobes: 6 = n(O4) lone pair (donor), 11 = sigma*(O1-H2) (acceptor)
load water_dimer_nbo_6.cub, nbo_6
load water_dimer_nbo_11.cub, nbo_11
isosurface n_pos, nbo_6, 0.06
isosurface n_neg, nbo_6, -0.06
isosurface s_pos, nbo_11, 0.06
isosurface s_neg, nbo_11, -0.06
color red, n_pos
color red, s_pos
color blue, n_neg
color blue, s_neg
set transparency, 0.5, n_*
set transparency, 0.5, s_*
orient mol and index 1+2+3+4
zoom mol, 2.5
ray 1400, 1000
png NBO_water_dimer.png, dpi=300
