# Electric field around a molecule

![Electric field of p-nitroaniline as arrows and as field lines](EFIELD_p-nitroaniline.png)

*Electric field around <i>p</i>-nitroaniline as arrows (left) and field lines (right), coloured by the ESP.*

## Theory

The electric field is the negative gradient of the electrostatic potential:

$$\mathbf{E}(\mathbf{r}) = -\nabla V(\mathbf{r})$$

**E** is the force on a unit positive charge, so it points "downhill" in *V*: away from positive regions and into negative ones. An [ESP](../ESP/README.md) map shows *where* a molecule is positive or negative. The field adds *which way* and *how strongly* it pushes on charges and dipoles nearby, for example a bound substrate, a transition state or a solvent molecule. This is the picture behind electrostatic catalysis and oriented electric fields: a TS whose dipole lines up with the local field is stabilised.

![Menshutkin reaction with and without an electric field](menshutkin/menshutkin_pes.png)

*NH<sub>3</sub> + CH<sub>3</sub>Cl → CH<sub>3</sub>NH<sub>3</sub><sup>+</sup> Cl<sup>−</sup> with and without a field along the reaction axis.*

In the Menshutkin reaction, charge separates as the reaction goes. The TS is already partly H<sub>3</sub>N<sup>δ+</sup>···CH<sub>3</sub>···Cl<sup>δ−</sup>, so it has a large dipole and its own field runs from the N end round to the Cl end:

![Field lines around the Menshutkin TS](menshutkin/EFIELD_menshutkin_TS.png)

*Field lines around the Menshutkin TS, coloured by the ESP (N left, Cl right).*

A field of 0.2 V/Å pointing from Cl to N lines up with the TS dipole. In water, it lowers the barrier from 19.2 to 14.4 kcal/mol and makes the ion pair more stable (−14.6 to −28.7 kcal/mol).

How the example was made ([`menshutkin/`](menshutkin/), all run locally in minutes):
1. Relaxed scans of the N–C distance with g-xTB, starting from [`menshutkin_scan_start.xyz`](menshutkin/menshutkin_scan_start.xyz) and scanning both ways (`scan_in.inp` and `scan_out.inp`):
   ```bash
   xtb menshutkin_scan_start.xyz --gxtb --opt --input scan_in.inp
   ```
2. r<sup>2</sup>SCAN-3c CPCM(water) single points on every scan point, with and without the field. The structures are the highest point ([`menshutkin_TS.inp`](menshutkin/menshutkin_TS.inp), [`menshutkin_TS_EField.inp`](menshutkin/menshutkin_TS_EField.inp)) and the lowest points either side of it. ORCA takes the field in a.u. (0.2 V/Å = 0.0039 a.u.):
   ```
   %scf
     EField 0.0, 0.0, -0.003889   # along Cl→N, here the −z axis
   end
   ```
   Check the sign by comparing the energies at +F and −F.
3. The field lines come from the `totesp.cub` of the field-free TS ([`EFIELD_menshutkin_TS.pml`](menshutkin/EFIELD_menshutkin_TS.pml)), made as in section 1 below.

g-xTB has no implicit solvent, so the geometries are gas-phase and only the energies include water.

*p*-Nitroaniline is a push–pull molecule: the NH<sub>2</sub> donor pushes density through the ring into the NO<sub>2</sub> acceptor. This gives a large dipole and a strongly polarised ESP (V<sub>S,max</sub> = +0.081 a.u. on the NH<sub>2</sub> hydrogens, V<sub>S,min</sub> = −0.063 a.u. on the nitro oxygens). Outside the molecule the field looks like that of a dipole: it leaves the NH<sub>2</sub> end, wraps around the ring, and enters at the NO<sub>2</sub> end. Units: 1 a.u. of field = 51.4 V/Å; fields of ~0.1–1 V/Å are typical a few Å from a polar molecule or inside an enzyme active site.

![Electric field of p-nitroaniline as arrows and as field lines](EFIELD_p-nitroaniline.png)

*Electric field around <i>p</i>-nitroaniline as arrows (left) and field lines (right), coloured by the ESP.*

## 1. Calculations on CSF3

**Optimise** ([`p-nitroaniline.inp`](p-nitroaniline.inp), structure [`p-nitroaniline_init.xyz`](p-nitroaniline_init.xyz)):

```
! r2SCAN-3c Opt Freq

* xyzfile 0 1 p-nitroaniline_init.xyz
```

```bash
orca_rungen -i p-nitroaniline.inp -c 1 -p serial -s
```

**Make the ESP cube**, the same job as for an ESP map:

```bash
m_rungen -i p-nitroaniline.gbw --esp -p serial -c 1 -s
```

The field only needs `totesp.cub`. The plugin takes its gradient by central differences on the cube grid. If `Ex.cub`, `Ey.cub` and `Ez.cub` field cubes sit next to `totesp.cub`, it uses those instead (see `help EFIELD`, argument `field`).

## 2. Figure in PyMOL

Load the structure from the same calculation as the cube, so the arrows line up:

```
load p-nitroaniline.xyz, mol
bns mol, grey85
run ~/bin/PyMol/electric_field_plugin.py
EFIELD totesp.cub
```

`EFIELD esp, spacing, dmin, dmax, vmin, vmax, palette, scale, labels`:
- `spacing`: distance between arrows (default 1.2 Å).
- `dmin`, `dmax`: keep only points 2–3 Å from the atoms (defaults), i.e. just outside the molecule, where a neighbour would sit.
- `vmin`, `vmax`: ESP colour range (default ±0.02 a.u.).
- `labels=10`: label every 10th arrow with |**E**| in V/Å.

For field lines instead of arrows:

```
EFIELD_lines totesp.cub
```

Lines start from seed points in the same shell and are traced both ways along **E**, with a cone halfway along showing the direction. `EFIELD_lines totesp.cub, colour=field` colours them by |**E**| instead of the ESP. Both commands write into the group `efield`; `EFIELD_lines` replaces earlier lines but keeps the arrows, so `delete efield` clears both.

[`EFIELD_p-nitroaniline.pml`](EFIELD_p-nitroaniline.pml) renders the two panels above as `EFIELD_arrows.png` and `EFIELD_lines.png`.
