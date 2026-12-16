# Non-covalent interactions (NCI)

![NCI surfaces of the water trimer](NCI_water_trimer.png)

*NCI surfaces of the water trimer. The three blue discs are the hydrogen bonds.*

## Theory

NCI analysis (Johnson *et al.*, *J. Am. Chem. Soc.* 2010, **132**, 6498) finds non-covalent interactions from the electron density ρ alone, using the **reduced density gradient**

```math
s = \frac{|\nabla\rho|}{2(3\pi^2)^{1/3}\rho^{4/3}}
```

Far from a molecule, *s* is large. Where two fragments interact, the density flattens between them and *s* drops towards zero at low ρ. An isosurface of *s* (typically 0.5) therefore wraps around every interaction region.

The surface is coloured by **sign(λ<sub>2</sub>)ρ**, where λ<sub>2</sub> is the second eigenvalue of the density Hessian:

| sign(λ<sub>2</sub>)ρ | Colour (default `roma`) | Meaning |
| --- | --- | --- |
| strongly negative (≈ −0.02 to −0.04) | blue | attractive, strong (H-bonds, halogen bonds) |
| ≈ 0 | pale green | weak, dispersion-like (van der Waals) |
| positive | brown/red | repulsive, steric (ring centres, crowding) |

The size of ρ tells you how strong the interaction is, and the sign tells you attractive or repulsive. NCI is qualitative: it shows *where* the interactions are, not their energy. To separate the interactions between chosen fragments, use [IGMH](../IGMH/README.md).

## 1. Calculations on CSF3

**Optimise** ([`water_trimer.inp`](water_trimer.inp), structure [`water_trimer_init.xyz`](water_trimer_init.xyz)):

```
! r2SCAN-3c Opt Freq

* xyzfile 0 1 water_trimer_init.xyz
```

```bash
orca_rungen -i water_trimer.inp -c 1 -p serial -s
```

Weakly bound complexes have flat energy surfaces. Check that the optimisation converged and that there are no imaginary frequencies.

**Make the NCI cubes:**

```bash
m_rungen -i water_trimer.gbw --nci -p serial -c 1 -s
```

This writes `func1.cub` (sign(λ<sub>2</sub>)ρ) and `func2.cub` (RDG). Run each structure in its own folder, because the file names are always the same.

## 2. Figure in PyMOL

```
load water_trimer.xyz, mol
bns mol, grey85
run ~/bin/PyMol/nci_plugin.py
NCI func1.cub, func2.cub
```

Options (`help NCI`): `NCI func1.cub, func2.cub, 0.5, -0.04, 0.04, roma` sets the RDG isovalue, the colour range and the palette. `double=1` halves the grid spacing for a smoother surface from a coarse cube. `bgr` gives the classic blue/green/red. `roma` keeps the same order but is colour-blind friendly. Hide the colour bar with `disable nci_ramp`. [`NCI_water_trimer.pml`](NCI_water_trimer.pml) renders the figure above.
