# Electrostatic potential (ESP / MEP)

![ESP of CF3I on the 0.001 a.u. density surface](ESP_CF3I.png)

*ESP of CF<sub>3</sub>I on its molecular surface (red negative, blue positive). The blue cap on iodine is the σ-hole.*

## Theory

The molecular electrostatic potential is the energy felt by a unit positive charge at point **r**, from the nuclei (charges *Z<sub>A</sub>* at **R**<sub>A</sub>) and the electron density ρ:

```math
V(\mathbf{r}) = \sum_A \frac{Z_A}{|\mathbf{R}_A - \mathbf{r}|} - \int \frac{\rho(\mathbf{r}')}{|\mathbf{r}' - \mathbf{r}|}\, d\mathbf{r}'
```

It is usually shown on the ρ = 0.001 a.u. isodensity surface, which is roughly the molecule's van der Waals surface. Negative regions (lone pairs, π clouds, anions) attract electrophiles and H-bond donors. Positive regions (acidic H, σ-holes, cations) attract nucleophiles and Lewis bases. The local surface extrema **V<sub>S,max</sub>** and **V<sub>S,min</sub>** are a quick, quantitative measure of how strongly a site will interact.

In CF<sub>3</sub>I, the electron-withdrawing CF<sub>3</sub> group pulls density out of the iodine p orbital along the C–I bond. This leaves a positive cap (the σ-hole) on the outer end of iodine and a negative belt around its equator. This is why iodine acts as a **halogen-bond** donor along the C–I axis (see [IGMH](../IGMH/README.md) for CF<sub>3</sub>I bound to pyridine).

## 1. Calculations on CSF3

**Optimise** ([`CF3I.inp`](CF3I.inp), structure [`CF3I_init.xyz`](CF3I_init.xyz)):

```
! r2SCAN-3c Opt Freq

* xyzfile 0 1 CF3I_init.xyz
```

```bash
orca_rungen -i CF3I.inp -c 1 -p serial -s
```

**Make the ESP files:**

```bash
m_rungen -i CF3I.gbw --esp -p serial -c 1 -s
```

This writes three files:
- `density.cub`: the electron density, used to build the 0.001 a.u. surface.
- `totesp.cub`: the ESP on the same grid.
- `surfanalysis.txt`: the surface minima and maxima from Multiwfn's quantitative molecular surface analysis.

Iodine uses an effective core potential (def2-ECP). Multiwfn recognises ORCA's Molden file and adds the missing core density back, so the ESP is correct (`CF3I_multiwfn.out` reports `Core electrons: 28` for I).

## 2. Figure in PyMOL

```
load CF3I.xyz, mol
bns mol, grey85
run ~/bin/PyMol/esp_plugin.py
ESP density.cub, totesp.cub, surfanalysis.txt, 1, 1, roma, -0.02, 0.05
```

Arguments (`help ESP`):
- `1, 1`: label the single most positive maximum and the single most negative minimum. Leave them blank to show all extrema.
- `roma`: the palette (red = negative, blue = positive).
- `-0.02, 0.05`: a fixed colour range in a.u.
- Each extremum is its own object, numbered as in `surfanalysis.txt` (`esp_min5`, `esp_max7`), inside the groups `esp_min` and `esp_max`, so you can hide single ones.

Without a range, the colours span the surface extrema, which for CF<sub>3</sub>I squeezes almost everything into red. Fix the range whenever you compare molecules, so they share one scale. Hide the colour bar with `disable esp_ramp`. [`ESP_CF3I.pml`](ESP_CF3I.pml) renders the figure above.
