# Molecular orbitals (MOs)

![HOMO-1, HOMO and LUMO of formaldehyde](MOs_formaldehyde.png)

*Frontier orbitals of formaldehyde: π<sub>C=O</sub>, n<sub>O</sub> (HOMO) and π\*<sub>C=O</sub> (LUMO).*

## Theory

Canonical MOs are the eigenfunctions of the Fock (Kohn–Sham) operator: each is spread over the whole molecule and has an orbital energy. The frontier orbitals are the most useful to look at. The **HOMO** is where a molecule gives electrons from (nucleophile, base), and the **LUMO** is where it accepts them (electrophile). In formaldehyde the HOMO is the oxygen lone pair (protonation and Lewis acids bind there), and the LUMO is π\*<sub>C=O</sub>, with its larger lobe on carbon (nucleophiles attack carbon).

Orbital signs (red/blue) are arbitrary. Only the relative phase within one orbital matters. Canonical MOs are delocalised. For a "one bond, one lone pair" picture, use [IBOs](../IBO/README.md) or [NBOs](../NBO/README.md).

## 1. Calculations on CSF3

**Optimise** ([`formaldehyde.inp`](formaldehyde.inp), structure [`formaldehyde_init.xyz`](formaldehyde_init.xyz)):

```
! r2SCAN-3c Opt Freq

* xyzfile 0 1 formaldehyde_init.xyz
```

```bash
orca_rungen -i formaldehyde.inp -c 1 -p serial -s
```

Check that the job ended with `ORCA TERMINATED NORMALLY` and has no imaginary frequencies.

**Find the orbital numbers** in `formaldehyde.out` (last `ORBITAL ENERGIES` block). The HOMO is the last orbital with `OCC` 2.0000:

```
  NO   OCC          E(Eh)            E(eV)
   6   2.0000      -0.379172       -10.3178     <- HOMO-1
   7   2.0000      -0.238079        -6.4785     <- HOMO
   8   0.0000      -0.082996        -2.2584     <- LUMO
```

**Make the cubes**, using the numbers exactly as ORCA prints them:

```bash
m_rungen -i formaldehyde.gbw --mo 6,7,8 -p serial -c 1 -s
```

This writes `formaldehyde_mo_6.cub`, `formaldehyde_mo_7.cub` and `formaldehyde_mo_8.cub`. For open-shell molecules, `b7` is β orbital 7 (`--mo 7,b7`).

## 2. Figure in PyMOL

Copy the cubes and `formaldehyde.xyz` (the optimised structure ORCA writes) to your machine, then:

```
load formaldehyde.xyz, mol
bns mol, grey85
load formaldehyde_mo_7.cub, mo_7
MOs mo_7
```

`MOs` (from `Style.py`) draws the ±0.03 isosurfaces as `pMO_mo_7` (red) and `nMO_mo_7` (blue). `MOs2` draws them as mesh. For another isovalue, draw the isosurfaces yourself: `isosurface pMO_mo_7, mo_7, 0.05`. [`MOs_formaldehyde.pml`](MOs_formaldehyde.pml) renders the three panels above.
