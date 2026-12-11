run ~/bin/PyMol/ibo_plugin.py
# Cl lone pair -> new C-Cl bond (all 7 IRC frames load as states)
IBO 16+16+18+26+27+27+27, frames, 0.05, red, blue
set_name ibo_pos, CCl_pos
set_name ibo_neg, CCl_neg
set_name ibo_map, CCl_map
# old C-Br bond -> Br lone pair
IBO 27+27+27+27+24+24+24, frames, 0.05, orange, marine
bns ibo_mol, grey85
# bonds come from the first frame only, so show the forming/breaking bonds as per-frame dashes
unbond ibo_mol and elem C, ibo_mol and elem Cl+Br
distance dCl, ibo_mol and elem C, ibo_mol and elem Cl, state=0
distance dBr, ibo_mol and elem C, ibo_mol and elem Br, state=0
hide labels, dCl
hide labels, dBr
color black, dCl
color black, dBr
set dash_gap, 0.2, dCl
set dash_gap, 0.2, dBr
orient ibo_mol and elem Cl+C+Br
zoom ibo_mol, 2.5
set ray_opaque_background, 0
python
for s in range(1, 8):
    cmd.frame(s)
    cmd.ray(900, 900)
    cmd.png(f"IBO_SN2_f{s-1:02d}.png", dpi=300)
python end
