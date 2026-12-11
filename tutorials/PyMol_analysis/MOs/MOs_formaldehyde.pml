load formaldehyde.xyz, mol
bns mol, grey85
load formaldehyde_mo_6.cub, mo_6
load formaldehyde_mo_7.cub, mo_7
load formaldehyde_mo_8.cub, mo_8
MOs mo_6
MOs mo_7
MOs mo_8
orient mol
turn x, -55
turn y, 25
zoom mol, 2.5
disable *MO_mo_7 or *MO_mo_8
ray 1000, 900
png mo_6.png, dpi=300
disable *MO_mo_6
enable *MO_mo_7
ray 1000, 900
png mo_7.png, dpi=300
disable *MO_mo_7
enable *MO_mo_8
ray 1000, 900
png mo_8.png, dpi=300
