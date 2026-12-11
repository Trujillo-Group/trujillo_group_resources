load CF3I.xyz, mol
bns mol, grey85
run ~/bin/PyMol/esp_plugin.py
ESP density.cub, totesp.cub, surfanalysis.txt, 1, 1, roma, -0.02, 0.05
orient mol
turn y, -50
zoom mol, 3
ray 1400, 1100
png ESP_CF3I.png, dpi=300
